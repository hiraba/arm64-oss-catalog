"""Exercise one candidate CLI on an ARM64 Mac or Windows host."""

import argparse
import os
import platform
import struct
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


def check_arch(exe):
    if os.name == "nt":
        host = os.environ.get("PROCESSOR_ARCHITEW6432", platform.machine()).lower()
        with exe.open("rb") as stream:
            if stream.read(2) != b"MZ":
                raise ValueError("Expected a PE executable")
            stream.seek(0x3c)
            stream.seek(struct.unpack("<I", stream.read(4))[0])
            if stream.read(6) != b"PE\0\0\x64\xaa":
                raise ValueError("Expected a Windows ARM64 executable")
    elif platform.system() == "Darwin":
        host = platform.machine().lower()
        subprocess.run(["lipo", exe, "-verify_arch", "arm64"], check=True)
    else:
        raise ValueError("Run on an ARM64 Mac or Windows machine")
    if host not in {"arm64", "aarch64"}:
        raise ValueError(f"Expected an ARM64 host, detected {host}")


def check_flips(exe, tmp):
    original = bytes(range(256)) * 4
    edited = original[:512] + b"ARM64" + original[517:]
    (tmp / "original.bin").write_bytes(original)
    (tmp / "edited.bin").write_bytes(edited)
    for kind in ("bps", "ips"):
        patch = "edit." + kind
        restored = "restored-" + kind + ".bin"
        subprocess.run([exe, "--create", "--" + kind, "original.bin", "edited.bin", patch], cwd=tmp, check=True)
        subprocess.run([exe, "--apply", patch, "original.bin", restored], cwd=tmp, check=True)
        if (tmp / restored).read_bytes() != edited:
            raise ValueError(f"{kind.upper()} output differs from input")


def check_asar(exe, tmp):
    rom = tmp / "fixture.sfc"
    rom.write_bytes(bytes(32768))
    (tmp / "fixture.asm").write_text("lorom\norg $008000\nlda #$12\nsta $1234\nrts\n", encoding="ascii")
    subprocess.run([exe, "--no-title-check", "--fix-checksum=off", "fixture.asm", rom.name], cwd=tmp, check=True)
    expected = bytes.fromhex("a9 12 8d 34 12 60") + bytes(32768 - 6)
    if rom.read_bytes() != expected:
        raise ValueError("Assembled ROM differs from expected 65C816 instructions")


def check_superfamiconv(exe, tmp, source):
    fixture = source / "test_data/basic/rgba_flip.png"
    for flags, tile_size, words in (([], 64, [0, 1, 0xc001, 0xc000]), (["-F"], 128, [0, 1, 2, 3])):
        subprocess.run([exe, "convert", "-i", fixture, "-m", "map.bin", "-t", "tiles.bin", *flags], cwd=tmp, check=True)
        if (tmp / "map.bin").read_bytes() != struct.pack("<4H", *words) or (tmp / "tiles.bin").stat().st_size != tile_size:
            raise ValueError(f"Unexpected tile data or map for {flags}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=["flips", "asar", "superfamiconv"])
    parser.add_argument("executable", type=Path)
    parser.add_argument("--source", type=Path, help="pinned SuperFamiconv checkout containing test_data")
    args = parser.parse_args()
    if args.project == "superfamiconv" and args.source is None:
        parser.error("SuperFamiconv needs --source")
    exe = args.executable.resolve(strict=True)
    check_arch(exe)
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        if args.project == "flips":
            check_flips(exe, tmp)
        elif args.project == "asar":
            check_asar(exe, tmp)
        else:
            check_superfamiconv(exe, tmp, args.source.resolve(strict=True))
    print(f"Passed {args.project} on {platform.system()} ARM64")


if __name__ == "__main__":
    main()
