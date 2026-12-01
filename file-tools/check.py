"""Run a package's functional check on an ARM64 host with Python 3.11+."""
import argparse
import json
import os
from pathlib import Path
import platform
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request


def check_server(exe, root):
    body = b"catalog\x00\xff\n"
    (root / "sample.bin").write_bytes(body)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    proc = subprocess.Popen([exe, "--interfaces", "127.0.0.1", "--port", str(port), str(root)],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 15
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"Server exited with {proc.returncode}")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/sample.bin", timeout=2) as response:
                    assert response.status == 200 and response.read() == body
                    return
            except ConnectionError:
                time.sleep(0.1)
            except urllib.error.URLError:
                time.sleep(0.1)
        raise TimeoutError("Server did not answer the loopback request")
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def check(name, directory):
    windows = platform.system() == "Windows"
    assert platform.machine().lower() in {"arm64", "aarch64"}
    exe = (directory / (name + (".exe" if windows else ""))).resolve()
    if windows:
        with exe.open("rb") as stream:
            assert stream.read(2) == b"MZ"
            stream.seek(60)
            offset, = struct.unpack("<I", stream.read(4))
            stream.seek(offset)
            assert stream.read(6) == b"PE\0\0\x64\xaa"
    else:
        assert platform.system() == "Darwin"
        subprocess.run(["lipo", exe, "-verify_arch", "arm64"], check=True)
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp) / "作業 folder"
        root.mkdir()
        env = dict(os.environ, NO_COLOR="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

        def run(*args, data=None, program=exe):
            p = subprocess.run([program, *args], cwd=root, input=data, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, env=env, timeout=45)
            if p.returncode:
                raise RuntimeError(f"{name} {args} exited with {p.returncode}: {(p.stdout+p.stderr)[-1500:]!r}")
            return p.stdout.decode("utf-8").replace("\r\n", "\n")

        if name in {"eza", "lsd", "erd"}:
            (root / "sub").mkdir()
            (root / "sub/資料.txt").write_bytes(b"document")
            (root / ".hidden.txt").touch()
            args = {"eza": ["--tree", "--color=never", "."], "lsd": ["--tree", "--color", "never", "--icon", "never"],
                    "erd": ["--color", "none"]}[name]
            tree = run(*args)
            assert "sub" in tree and "資料.txt" in tree and ".hidden.txt" not in tree, tree
        elif name == "onefetch":
            def git(*args):
                return run(*args, program="git")
            git("init", "-q")
            git("config", "user.name", "Catalog Fixture")
            git("config", "user.email", "fixture@example.invalid")
            (root / "hello.py").write_text("print(123)\n", encoding="utf-8")
            git("add", "hello.py")
            git("commit", "-qm", "first commit")
            info = json.loads(run("--output", "json"))
            payload = json.dumps(info)
            assert "Catalog Fixture" in payload and "Python" in payload, payload[:1000]
        elif name == "miniserve":
            check_server(exe, root)
        elif name == "genact":
            out = run("--modules", "cargo", "--exit-after-modules", "1", "--instant-print-lines", "10000",
                      "--speed-factor", "1000")
            assert "Downloading" in out and "Compiling" in out and "Finished" in out, out[-500:]
        elif name == "cargo-generate":
            template = root / "template"
            template.mkdir()
            (template / "hello.txt").write_text("Hello {{project-name}}!\n", encoding="utf-8")
            run("generate", "--path", "template", "--name", "arm-example", "--silent", "--vcs", "none")
            assert (root / "arm-example/hello.txt").read_text(encoding="utf-8").strip() == "Hello arm-example!"
        elif name == "diskus":
            (root / "sub").mkdir()
            (root / "alpha").write_bytes(b"a" * 12345)
            (root / "sub/beta").write_bytes(b"b" * 6789)
            flags = [] if windows else ["--apparent-size"]
            assert int(run("--directories", "excluded", *flags)) == 19134
        elif name == "fclones":
            for label, contents in (("a", b"a"), ("b", b"a"), ("c", b"c")):
                (root / (label + ".bin")).write_bytes(contents * 16384)
            report = json.loads(run("group", "--format", "json", "."))
            groups = report["groups"]
            assert len(groups) == 1 and {Path(f).name for f in groups[0]["files"]} == {"a.bin", "b.bin"}, groups
            assert all((root / (n + ".bin")).is_file() for n in "abc")
        elif name == "hck":
            out = run("-Ld,", "-f1,3", data="a,b,c\n東京,大阪,京都\n".encode())
            assert out.splitlines() == ["a\tc", "東京\t京都"], repr(out)
        else:
            raise ValueError(name)
    print(f"PASS {name}: native ARM64 and functional test")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    check(args.name, args.directory)
