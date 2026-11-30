"""Build, exercise and package the Expat XML command-line parser."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import tarfile
import xml.etree.ElementTree as ET

VERSION = "2.11.0"
ARCHIVE = f"expat-{VERSION}.tar.gz"
URL = f"https://github.com/libexpat/libexpat/releases/download/R_2_11_0/{ARCHIVE}"
DIGEST = "b3e3fcbb629e4d357a9cc0af5b146b85959bcf1cefe87e529d2c0a9234be737f"


def verify(executable, work):
    data = executable.read_bytes()
    if os.name == "nt":
        pe = struct.unpack_from("<I", data, 60)[0]
        if data[pe:pe + 6] != b"PE\x00\x00\x64\xaa":
            raise ValueError("Expected an ARM64 PE executable")
    elif data[:8] != bytes.fromhex("cffaedfe0c000001"):
        raise ValueError("Expected a thin ARM64 Mach-O executable")

    good = work / "valid.xml"
    good.write_text('<catalog><item id="1">雪 &amp; sea</item></catalog>', encoding="utf-8")
    dest = work / "normalized"
    dest.mkdir()
    subprocess.run([executable, "-d", dest, good.name], check=True, cwd=work)
    item = ET.parse(dest / good.name).find("item")
    if item is None or item.attrib != {"id": "1"} or item.text != "雪 & sea":
        raise ValueError("Normalized XML content changed")
    bad = work / "invalid.xml"
    bad.write_text("<a></b>", encoding="utf-8")
    if subprocess.run([executable, bad], cwd=work).returncode != 2:
        raise ValueError("Expected xmlwf to reject malformed XML with status 2")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=["expat"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    out = args.output.resolve()
    if args.check_only:
        with tempfile.TemporaryDirectory() as temporary:
            verify(out / "bin" / ("xmlwf.exe" if os.name == "nt" else "xmlwf"), Path(temporary))
        return
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        parser.error("output directory must be empty")
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        archive = Path(__file__).resolve().parent / ARCHIVE
        if not archive.exists():
            archive = work / ARCHIVE
            subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", archive.as_posix(), URL], check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("Unexpected upstream source digest")
        with tarfile.open(archive) as tar:
            for member in tar:
                rel = Path(member.name)
                if rel.is_absolute() or ".." in rel.parts or not (member.isdir() or member.isfile()):
                    raise ValueError(f"Unexpected source archive member: {member.name}")
                tar.extract(member, work)
        src = work / f"expat-{VERSION}"
        build = work / "build"
        flags = ["-DEXPAT_SHARED_LIBS=OFF", "-DEXPAT_BUILD_DOCS=OFF", "-DEXPAT_BUILD_EXAMPLES=OFF",
                 "-DEXPAT_BUILD_TESTS=OFF", "-DEXPAT_BUILD_TOOLS=ON"]
        if os.name == "nt":
            flags.extend(["-DCMAKE_C_COMPILER=clang", "-DCMAKE_EXE_LINKER_FLAGS=-static"])
        else:
            flags.append("-DCMAKE_OSX_ARCHITECTURES=arm64")
        subprocess.run(["cmake", "-S", src, "-B", build, "-G", "Ninja",
                        "-DCMAKE_BUILD_TYPE=Release", *flags], check=True)
        subprocess.run(["cmake", "--build", build, "--target", "xmlwf"], check=True)
        name = "xmlwf.exe" if os.name == "nt" else "xmlwf"
        binary = next(p for p in build.rglob(name) if p.is_file())
        (out / "bin").mkdir()
        installed = Path(shutil.copy2(binary, out / "bin" / name))
        verify(installed, work)
        (out / "source").mkdir()
        shutil.copy2(src / "COPYING", out / "LICENSE.txt")
        shutil.copy2(archive, out / "source" / ARCHIVE)
        shutil.copy2(__file__, out / "source" / "build.py")
        shutil.copy2(Path(__file__).with_name("LICENSE"), out / "source" / "LICENSE")
        readme = Path(__file__).with_name("README.md")
        if not readme.is_file():
            readme = readme.parent.parent / readme.name
        shutil.copy2(readme, out / readme.name)
        print(f"Verified {installed.name}: native ARM64, UTF-8 XML normalization and malformed input")


if __name__ == "__main__":
    main()
