"""Check the packaged architecture and exercise an installed command on a native ARM64 host."""
import argparse
import functools
import http.server
import json
import os
from pathlib import Path
import platform
import re
import struct
import sys
import subprocess
import tempfile
import threading
import zlib


def check_arch(exe):
    if sys.platform == "darwin" and platform.machine() == "arm64":
        subprocess.run(["lipo", exe, "-verify_arch", "arm64"], check=True)
        return
    if os.name != "nt" or platform.machine().lower() not in {"arm64", "aarch64"}:
        raise RuntimeError("Run the acceptance check on native Windows ARM64 or Apple Silicon")
    with exe.open("rb") as f:
        assert f.read(2) == b"MZ"
        f.seek(60)
        offset, = struct.unpack("<I", f.read(4))
        f.seek(offset)
        assert f.read(6) == b"PE\0\0\x64\xaa", "Expected a native ARM64 PE"


def png(pixel):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))
    header = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress((b"\x00" + pixel * 2) * 2)) + chunk(b"IEND", b""))


def check(name, directory):
    exe = (directory / (name + (".exe" if os.name == "nt" else ""))).resolve()
    check_arch(exe)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "作業 folder"
        root.mkdir()

        def run(*args, data=b""):
            return subprocess.check_output([exe, *args], input=data, cwd=root, timeout=60)

        def write(path, content):
            dest = root / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

        if name == "choose":
            assert run("2", "0", data=b"one two three\na b c\n").splitlines() == [b"three one", b"c a"]
        elif name == "hexyl":
            (root / "試料.bin").write_bytes(bytes.fromhex("00 11 7f 80 fe ff"))
            assert bytes.fromhex(run("--plain", "試料.bin").decode().strip()) == bytes.fromhex("00117f80feff")
        elif name == "pastel":
            assert run("format", "hex", "rgb(255,128,0)").strip().lower() == b"#ff8000"
        elif name == "sd":
            write("文書.txt", "apples:12 oranges:34")
            run(r"([a-z]+):([0-9]+)", "$2 $1", "文書.txt")
            assert (root / "文書.txt").read_text(encoding="utf-8") == "12 apples 34 oranges"
        elif name == "mdbook":
            write("book.toml", '[book]\ntitle = "Handbook"\n')
            write("src/SUMMARY.md", "# Summary\n\n- [手順](guide.md)\n")
            write("src/guide.md", "# 手順\n\nArm catalog chapter.\n")
            run("build")
            html = (root / "book/guide.html").read_text(encoding="utf-8")
            assert "Arm catalog chapter." in html and "手順" in html
        elif name == "zola":
            write("zola.toml", 'base_url = "https://example.org"\n')
            write("content/_index.md", "+++\ntitle = '手順'\n+++\n\nA **native** page.\n")
            write("templates/index.html", "<h1>{{ section.title }}</h1>{{ section.content | safe }}")
            run("build")
            html = (root / "public/index.html").read_text(encoding="utf-8")
            assert "<strong>native</strong>" in html and "<h1>手順</h1>" in html
        elif name == "xh":
            write("sample.json", '{"message":"応答","arm":64}')
            handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
            with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    data = run("--ignore-stdin", "--body", "GET", f"http://127.0.0.1:{server.server_port}/sample.json")
                    assert json.loads(data) == {"message": "応答", "arm": 64}
                finally:
                    server.shutdown()
                    thread.join()
        elif name == "procs":
            with subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"],
                                  stdin=subprocess.PIPE) as child:
                try:
                    rows = json.loads(run("--json", str(child.pid)))
                    assert any(str(row["PID"]) == str(child.pid) for row in rows), rows
                finally:
                    child.communicate(input=b"", timeout=10)
        elif name == "viu":
            outputs = []
            for label, color in (("red", b"\xff\0\0"), ("blue", b"\0\0\xff")):
                (root / (label + ".png")).write_bytes(png(color))
                outputs.append(run("--blocks", "--width", "2", "--height", "2", label + ".png"))
            assert all(b"\x1b[" in o for o in outputs) and outputs[0] != outputs[1], outputs
        elif name == "agg":
            write("demo.cast", '{"version":2,"width":12,"height":3}\n[0.1,"o","One"]\n[0.6,"o"," two"]\n')
            run("--font-family", "Consolas" if os.name == "nt" else "Menlo", "demo.cast", "動画.gif")
            data = (root / "動画.gif").read_bytes()
            width, height = struct.unpack_from("<HH", data, 6)
            assert data.startswith(b"GIF89a") and width >= 12 and height >= 3
            assert len(re.findall(b"\x21\xf9\x04", data)) >= 2 and data.endswith(b";")
        else:
            raise ValueError(name)
    print(f"PASS {name}: native ARM64 executable and functional check")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    check(args.name, args.directory)
