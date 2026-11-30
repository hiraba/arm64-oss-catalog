"""Check the host architecture and the machine code emitted by the assemblers."""
import os
from pathlib import Path
import platform
import struct
import subprocess
import tempfile
import zlib


def check_arch(binary):
    if os.name == "nt":
        with binary.open("rb") as f:
            assert f.read(2) == b"MZ", binary
            f.seek(60)
            offset, = struct.unpack("<I", f.read(4))
            f.seek(offset)
            assert f.read(6) == b"PE\0\0\x64\xaa", binary
    else:
        subprocess.run(["lipo", binary, "-verify_arch", "arm64"], check=True)
        deps = subprocess.check_output(["otool", "-L", binary], text=True).splitlines()[1:]
        assert all(d.lstrip().startswith(("/usr/lib/", "/System/Library/")) for d in deps), deps


def check(project, package):
    assert platform.machine().lower() in ("arm64", "aarch64"), "A native ARM64 environment is required"
    suffix = ".exe" if os.name == "nt" else ""
    binaries = package.resolve() / "bin"
    for binary in binaries.iterdir():
        if binary.is_file():
            check_arch(binary)
    with tempfile.TemporaryDirectory() as work:
        tmp = Path(work)
        def run(tool, *args):
            env = os.environ.copy()
            if os.name == "nt":
                # A clean PATH ensures a developer's MSYS2 DLLs cannot hide missing dependencies.
                env["PATH"] = str(Path(os.environ["SYSTEMROOT"]) / "System32")
            subprocess.run([binaries / (tool + suffix), *args], cwd=tmp, env=env, check=True, timeout=45)
        if project == "rgbds":
            (tmp / "test.asm").write_text('SECTION "Test", ROM0[$150]\n ld a, $2a\n ret\n')
            run("rgbasm", "-o", "test.o", "test.asm")
            run("rgblink", "-o", "test.gb", "test.o")
            run("rgbfix", "-v", "-p", "0", "-t", "ARMCHECK", "test.gb")
            rom = (tmp / "test.gb").read_bytes()
            assert len(rom) == 32768 and rom[0x150:0x153] == bytes.fromhex("3e 2a c9")
            assert rom[0x134:0x13c] == b"ARMCHECK"
            assert rom[0x14d] == (-sum(rom[0x134:0x14d]) - 25) & 255
            def chunk(tag, data):
                return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
            pixels = (b"\0" + bytes([0, 85, 170, 255] * 2)) * 8
            header = struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)
            (tmp / "tile.png").write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                                           + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))
            run("rgbgfx", "-o", "tile.bin", "tile.png")
            raw = (tmp / "tile.bin").read_bytes()
            assert len(raw) == 16 and len(set(raw)) == 2, raw
            run("rgbgfx", "-r", "1", "-o", "tile.bin", "back.png")
            run("rgbgfx", "-o", "copy.bin", "back.png")
            assert raw == (tmp / "copy.bin").read_bytes()
        elif project == "wla-dx":
            (tmp / "sample.s").write_text(
                ".memorymap\n defaultslot 0\n slotsize $2000\n slot 0 $8000\n.endme\n"
                ".rombanksize $2000\n.rombanks 1\n.bank 0 slot 0\n.org 0\n"
                " lda #$2a\n jsr target\n rts\ntarget:\n nop\n rts\n")
            (tmp / "linkfile").write_text("[objects]\nsample.o\n")
            run("wla-6502", "-o", "sample.o", "sample.s")
            run("wlalink", "linkfile", "result.bin")
            rom = (tmp / "result.bin").read_bytes()
            assert len(rom) == 8192 and rom[:8] == bytes.fromhex("a9 2a 20 06 80 60 ea 60")
        else:
            (tmp / "hello.asm").write_text(
                " org $8000\n ld a,42\n jr done\n lua allpass\n"
                " sj.add_byte(0x55)\n endlua\ndone: ret\n")
            run("sjasmplus", "--raw=hello.bin", "hello.asm")
            assert (tmp / "hello.bin").read_bytes() == bytes.fromhex("3e 2a 18 01 55 c9")
    print(f"{project}: native ARM64 binary and output checks passed")
