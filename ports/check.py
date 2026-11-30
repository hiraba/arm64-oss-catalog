"""Run the packaged ARM64 executables against small, generated inputs."""
import csv
import hashlib
import os
from pathlib import Path
import platform
import struct
import subprocess
import sys
import tempfile
import wave
import zlib

fixtures = Path(__file__).resolve().parent / "fixtures"
name, package = sys.argv[1], Path(sys.argv[2]).resolve()
windows = os.name == "nt"
assert platform.machine().lower() in {"arm64", "aarch64"}, platform.machine()


def tool(program):
    binary = next(package.rglob(program + (".exe" if windows else "")))
    if windows:
        header = binary.read_bytes()
        assert struct.unpack_from("<H", header, struct.unpack_from("<I", header, 60)[0] + 4)[0] == 0xAA64, binary
    else:
        subprocess.run(["lipo", binary, "-verify_arch", "arm64"], check=True)
    return str(binary)


def run(program, *args):
    return subprocess.run([tool(program), *args], check=True, stdout=subprocess.PIPE, timeout=120).stdout


def check():
    if name == "ww2ogg":
        run(name, str(fixtures / "tone.wem"), "-o", "tone.ogg")
        raw = Path("tone.ogg").read_bytes()
        packets = bytearray()
        i = 0
        while i < len(raw):
            assert raw[i:i + 4] == b"OggS"
            end = i + 27 + raw[i + 26]
            length = sum(raw[i + 27:end])
            packets.extend(raw[end:end + length])
            i = end + length
        assert hashlib.sha256(packets).hexdigest() == "f04ebb4b46c8d745e5a63d413cd86057c8a757500ea009d1d311374389e34c06"
    elif name == "guetzli":
        def chunk(tag, data):
            return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
        rows = b"".join(b"\0" + bytes((x * 3 + y) % 256 for x in range(64)) for y in range(48))
        header = struct.pack(">IIBBBBB", 64, 48, 8, 0, 0, 0, 0)
        Path("image.png").write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
        run(name, "image.png", "image.jpg")
        data = Path("image.jpg").read_bytes()
        assert data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
        offset = next(i for i in range(len(data) - 1) if data[i] == 255 and data[i + 1] in (0xc0, 0xc1, 0xc2))
        assert struct.unpack_from(">HH", data, offset + 5) == (48, 64)
    elif name == "maxcso":
        raw = bytes(range(256)) * 128
        Path("disc.iso").write_bytes(raw)
        run(name, "--threads=2", "disc.iso", "-o", "disc.cso")
        run(name, "--decompress", "disc.cso", "-o", "copy.iso")
        assert Path("copy.iso").read_bytes() == raw
    elif name == "vgmstream":
        samples = struct.pack("<256h", *range(-128, 128))
        with wave.open("source.lwav", "wb") as f:
            f.setparams((1, 2, 22050, 256, "NONE", ""))
            f.writeframes(samples)
        run("vgmstream-cli", "-o", "out.wav", "source.lwav")
        with wave.open("out.wav", "rb") as f:
            assert f.getframerate() == 22050 and f.readframes(1000) == samples
    elif name == "rfxgen":
        values = [0.0] * 22
        values[1], values[3], values[4], values[17] = 0.2, 0.2, 0.4, 1.0
        params = struct.pack("<ii22f", 1, 2, *values)
        Path("sound.rfx").write_bytes(b"rFX " + struct.pack("<HH", 200, len(params)) + params)
        run(name, "--input", "sound.rfx", "--output", "sound.wav", "--format", "22050,16,1")
        with wave.open("sound.wav", "rb") as f:
            assert f.getframerate() == 22050 and any(f.readframes(f.getnframes()))
    elif name == "binjgb":
        rom = bytearray(32768)
        rom[0x100:0x102] = bytes((0x18, 0xfe))  # JR to itself
        for i in range(32):
            rom[0x114 + i] = (0xe06c8834 >> (31 - i)) & 1
        rom[0x14d] = (-25 - sum(rom[0x134:0x14d])) & 255
        Path("loop.gb").write_bytes(rom)
        for prog in ("binjgb", "binjgb-debugger"):
            tool(prog)
        if windows:
            import ctypes
            directory = Path(tool("binjgb")).parent
            with os.add_dll_directory(str(directory)):
                sdl = ctypes.CDLL(str(directory / "SDL2.dll"))
                assert sdl.SDL_GetNumVideoDrivers() > 0
                assert ctypes.windll.kernel32.GetModuleHandleW("SDL3.dll")
        run("binjgb-tester", "-f", "2", "-o", "frame.ppm", "loop.gb")
        run("binjgb-tester-debug", "-f", "2", "-o", "debug.ppm", "loop.gb")
        data = Path("frame.ppm").read_bytes()
        assert b"160 144" in data[:30] and len(data) >= 160 * 144 * 3
        assert data == Path("debug.ppm").read_bytes()
    elif name in ("xsv", "xlsxio"):
        Path("cities.csv").write_text('city,count\n東京,2\n"Osaka, JP",3\n', encoding="utf8")
        if name == "xsv":
            selected = run(name, "select", "city", "cities.csv").decode("utf8").splitlines()
            assert list(csv.reader(selected)) == [["city"], ["東京"], ["Osaka, JP"]]
            assert run(name, "count", "cities.csv").strip() == b"2"
        else:
            run("xlsxio_csv2xlsx", "-s", ",", "cities.csv")
            run("xlsxio_xlsx2csv", "-s", ",", "cities.csv.xlsx")
            output = next(Path(".").glob("cities.csv.xlsx.*.csv"))
            assert list(csv.reader(output.read_text(encoding="utf-8-sig").splitlines())) == [["city", "count"], ["東京", "2"], ["Osaka, JP", "3"]]
    elif name == "wabt":
        Path("add.wat").write_text('(module (func (export "answer") (result i32) i32.const 42))')
        run("wat2wasm", "add.wat", "-o", "add.wasm")
        run("wasm-validate", "add.wasm")
        assert b"answer" in run("wasm2wat", "add.wasm")
        assert b"i32:42" in run("wasm-interp", "add.wasm", "--run-all-exports")
    else:
        raise ValueError(name)


with tempfile.TemporaryDirectory() as directory:
    previous = os.getcwd()
    try:
        os.chdir(directory)
        check()
    finally:
        os.chdir(previous)
print(f"{name}: ARM64 functional check passed")
