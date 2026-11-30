"""Exercise a native Pandoc 3.14 release with Lua and an external JSON filter."""
import argparse
import json
import platform
import stat
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path


def check_architecture(exe):
    system = platform.system()
    if platform.machine().lower() not in {"aarch64", "arm64"}:
        raise ValueError("Run this test with native ARM64 Python")
    if system == "Darwin":
        architectures = subprocess.check_output(["lipo", "-archs", exe], text=True).split()
        if "arm64" not in architectures:
            raise ValueError("Missing arm64 Mach-O slice")
    elif system == "Windows":
        with exe.open("rb") as binary:
            dos = binary.read(64)
            if dos[:2] != b"MZ":
                raise ValueError("Missing DOS header")
            binary.seek(struct.unpack_from("<I", dos, 60)[0])
            if binary.read(6) != b"PE\0\0\x64\xaa":
                raise ValueError("Expected a Windows ARM64 executable (0xaa64)")
    else:
        raise ValueError("This check requires macOS or Windows on Arm")


def check(exe, work):
    check_architecture(exe)
    def run(*args):
        return subprocess.check_output([exe, *args], cwd=work, text=True, encoding="utf-8")

    version = run("--version").splitlines()[0]
    if version != "pandoc 3.14":
        raise ValueError(f"Unexpected version: {version}")
    (work / "入力 原稿.md").write_text("# 文書確認\n\n**Original**\n", encoding="utf-8")
    run("入力 原稿.md", "-o", "日本語 文書.docx")
    with zipfile.ZipFile(work / "日本語 文書.docx") as doc:
        doc.getinfo("word/document.xml")
    (work / "変換.lua").write_text(
        'function Str(s) if s.text == "Original" then return pandoc.Str("LuaOK") end end\n',
        encoding="utf-8",
    )
    # Exercise Pandoc's Python interpreter dispatch on Windows and macOS.
    external = work / "外部 filter.py"
    external.write_text(
        '#!/usr/bin/env python3\nimport json, sys\n'
        'doc = json.load(sys.stdin.buffer)\n'
        'for block in doc["blocks"]:\n'
        '    if block["t"] == "Para":\n'
        '        for inline in block["c"]:\n'
        '            if inline == {"t": "Strong", "c": [{"t": "Str", "c": "LuaOK"}]}:\n'
        '                inline["c"][0]["c"] = "ExternalOK"\n'
        'json.dump(doc, sys.stdout)\n', encoding="utf-8")
    external.chmod(external.stat().st_mode | stat.S_IXUSR)
    filtered = json.loads(run("日本語 文書.docx", "--lua-filter=変換.lua",
                              "--filter", external, "-t", "json"))
    headers = [b["c"][2] for b in filtered["blocks"] if b["t"] == "Header"]
    paragraphs = [b["c"] for b in filtered["blocks"] if b["t"] == "Para"]
    if [{"t": "Str", "c": "文書確認"}] not in headers:
        raise ValueError("DOCX heading changed")
    if [{"t": "Strong", "c": [{"t": "Str", "c": "ExternalOK"}]}] not in paragraphs:
        raise ValueError("DOCX formatting or filter chain failed")
    print(f"{version}: ARM64, Unicode DOCX, Lua and external JSON filter passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="pandoc ARM64 ") as tmp:
        check(args.executable.resolve(strict=True), Path(tmp))
