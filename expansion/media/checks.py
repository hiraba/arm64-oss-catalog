"""Offline functional and binary checks for the packaged executables."""
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zlib


def require(condition, message):
    if not condition:
        raise ValueError(message)


def executable_check(path):
    data = path.read_bytes()
    if os.name != "nt":
        require(data[:8] == bytes.fromhex("cffaedfe0c000001"), f"Expected thin ARM64 Mach-O: {path}")
        linked = subprocess.check_output(["otool", "-L", path], text=True).splitlines()[1:]
        for line in linked:
            require(line.strip().startswith(("/usr/lib/", "/System/Library/")), f"Non-system dependency: {line}")
        return
    pe = struct.unpack_from("<I", data, 60)[0]
    require(data[pe:pe + 6] == b"PE\0\0\x64\xaa", f"Expected ARM64 PE: {path}")
    coff = pe + 4
    nsections = struct.unpack_from("<H", data, coff + 2)[0]
    optional_size = struct.unpack_from("<H", data, coff + 16)[0]
    optional = coff + 20
    require(struct.unpack_from("<H", data, optional)[0] == 0x20b, "Expected PE32+")
    sections = [struct.unpack_from("<IIII", data, optional + optional_size + 40 * i + 8)
                for i in range(nsections)]

    def offset(rva):
        for _, start, size, position in sections:
            if start <= rva < start + size:
                return position + rva - start
        raise ValueError(f"Invalid PE import address {rva}")

    imports = struct.unpack_from("<I", data, optional + 120)[0]
    pos = offset(imports)
    while any(data[pos:pos + 20]):
        rva = struct.unpack_from("<I", data, pos + 12)[0]
        start = offset(rva)
        dll = data[start:data.index(b"\0", start)].decode("ascii").lower()
        require(dll.startswith(("api-ms-win-", "ext-ms-win-")) or dll in {
            "kernel32.dll", "ntdll.dll", "ucrtbase.dll", "msvcrt.dll", "advapi32.dll",
            "shell32.dll", "shlwapi.dll", "ole32.dll", "oleaut32.dll", "windowscodecs.dll",
            "user32.dll", "gdi32.dll", "bcrypt.dll", "ws2_32.dll", "comdlg32.dll", "version.dll",
        }, f"Unexpected imported DLL {dll} in {path.name}")
        pos += 20


WIDTH, HEIGHT = 31, 23


def pixels():
    return bytes(c for y in range(HEIGHT) for x in range(WIDTH)
                 for c in (x * 7, y * 11, (x * 5 + y * 3) % 256))


def png_bytes(raw=None):
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload +
                struct.pack(">I", zlib.crc32(kind + payload)))

    stride = WIDTH * 3
    raw = pixels() if raw is None else raw
    scanlines = b"".join(b"\0" + raw[i:i + stride] for i in range(0, len(raw), stride))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(scanlines, 0)) + chunk(b"IEND", b""))


def decode_png(path):
    data = path.read_bytes()
    require(data.startswith(b"\x89PNG\r\n\x1a\n"), "Bad PNG signature")
    offset = 8
    compressed = bytearray()
    while offset < len(data):
        length, name = struct.unpack_from(">I4s", data, offset)
        block = data[offset + 8:offset + 8 + length]
        crc = struct.unpack_from(">I", data, offset + 8 + length)[0]
        require(zlib.crc32(name + block) == crc, "PNG CRC mismatch")
        if name == b"IHDR":
            require(struct.unpack(">IIBBBBB", block) == (WIDTH, HEIGHT, 8, 2, 0, 0, 0), "Unexpected PNG format")
        if name == b"IDAT":
            compressed.extend(block)
        offset += 12 + length
    raw = zlib.decompress(compressed)
    stride = WIDTH * 3
    require(len(raw) == HEIGHT * (stride + 1), "Unexpected decoded PNG size")
    output = bytearray()
    previous = bytearray(stride)
    for start in range(0, len(raw), stride + 1):
        filter_kind = raw[start]
        row = bytearray(raw[start + 1:start + stride + 1])
        for i, byte in enumerate(row):
            left = row[i - 3] if i >= 3 else 0
            up = previous[i]
            corner = previous[i - 3] if i >= 3 else 0
            prediction = left + up - corner
            neighbors = (left, up, corner)
            paeth = min(neighbors, key=lambda v: abs(v - prediction))
            row[i] = (byte + (0, left, up, (left + up) // 2, paeth)[filter_kind]) % 256
        output.extend(row)
        previous = row
    return bytes(output)


def flat_jpeg():
    # A single 8x8 grayscale block at level 128. Its quantized DC and AC are all zero.
    def segment(marker, data):
        return bytes([255, marker]) + struct.pack(">H", len(data) + 2) + data

    counts = bytes([1] + [0] * 15)
    return (b"\xff\xd8" + segment(0xfe, b"catalog metadata") + segment(0xdb, b"\0" + bytes([1]) * 64) +
            segment(0xc0, bytes.fromhex("08 0008 0008 01 01 11 00")) +
            segment(0xc4, b"\0" + counts + b"\0\x10" + counts + b"\0") +
            segment(0xda, bytes.fromhex("01 01 00 00 3f 00")) + b"\x3f\xff\xd9")


def verify_flat_jpeg(data):
    require(data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"), "Incomplete optimized JPEG")
    tables = {}
    i = 2
    while i < len(data) - 2:
        require(data[i] == 255, "Unexpected JPEG marker boundary")
        marker = data[i + 1]
        size = struct.unpack_from(">H", data, i + 2)[0]
        payload = data[i + 4:i + 2 + size]
        i += 2 + size
        if marker == 0xc0:
            require(payload == bytes.fromhex("08 0008 0008 01 01 11 00"), "Wrong JPEG dimensions or components")
        if marker == 0xc4:
            while payload:
                key = payload[0]
                counts = payload[1:17]
                symbols = iter(payload[17:17 + sum(counts)])
                codes = {}
                code = 0
                for bits, count in enumerate(counts, 1):
                    for _ in range(count):
                        codes[format(code, f"0{bits}b")] = next(symbols)
                        code += 1
                    code <<= 1
                tables[key] = codes
                payload = payload[17 + sum(counts):]
        if marker == 0xda:
            require(payload == bytes.fromhex("01 01 00 00 3f 00"), "Unexpected JPEG scan")
            bits = "".join(f"{b:08b}" for b in data[i:-2].replace(b"\xff\0", b"\xff"))
            for key in (0, 16):
                match = next((c for c in tables[key] if bits.startswith(c)), None)
                require(match and tables[key][match] == 0, "Expected a constant gray block")
                bits = bits[len(match):]
            require(len(bits) < 8 and all(b == "1" for b in bits), "Unexpected extra JPEG coefficients")
            return
    raise ValueError("JPEG scan missing")


def check_package(product, package, tools):
    programs = {name: package / "bin" / (name + (".exe" if os.name == "nt" else "")) for name in tools}
    for path in programs.values():
        executable_check(path)
    with tempfile.TemporaryDirectory(prefix="media-test-") as tmp:
        work = Path(tmp)
        def run(tool, *args):
            return subprocess.run([programs[tool], *args], cwd=work, check=True, capture_output=True).stdout

        if product == "jpegoptim":
            jpg = work / "flat.jpg"
            jpg.write_bytes(flat_jpeg())
            run("jpegoptim", "--force", "--strip-all", "flat.jpg")
            optimized = jpg.read_bytes()
            require(b"catalog metadata" not in optimized, "JPEG comment survived stripping")
            verify_flat_jpeg(optimized)
        elif product == "optipng":
            original = png_bytes()
            (work / "input.png").write_bytes(original)
            run("optipng", "-quiet", "-o1", "-out", "smaller.png", "input.png")
            output = work / "smaller.png"
            require(output.stat().st_size < len(original), "PNG was not compressed")
            require(decode_png(output) == pixels(), "Optimized PNG differs at pixel level")
        else:
            (work / "input.png").write_bytes(png_bytes())
            run("cwebp", "-quiet", "-lossless", "input.png", "-o", "image.webp")
            run("dwebp", "image.webp", "-quiet", "-ppm", "-o", "decoded.ppm")
            decoded = (work / "decoded.ppm").read_bytes()
            header = re.match(rb"P6\s+31\s+23\s+255\s", decoded)
            require(header and decoded[header.end():] == pixels(), "Lossless WebP pixel mismatch")
            (work / "flat.jpg").write_bytes(flat_jpeg())
            run("cwebp", "-quiet", "flat.jpg", "-o", "gray.webp")
            metadata = b"<x:xmpmeta xmlns:x='adobe:ns:meta/'/>"
            (work / "input.xmp").write_bytes(metadata)
            run("webpmux", "-set", "xmp", "input.xmp", "image.webp", "-o", "meta.webp")
            run("webpmux", "-get", "xmp", "meta.webp", "-o", "output.xmp")
            require((work / "output.xmp").read_bytes() == metadata, "XMP round trip failed")
            (work / "second.png").write_bytes(png_bytes(bytes(255 - c for c in pixels())))
            run("img2webp", "-d", "120", "input.png", "-d", "240", "second.png", "-o", "anim.webp")
            info = run("webpinfo", "-diag", "anim.webp")
            require(b"No error detected" in info and info.count(b"Chunk ANMF") == 2, "Expected two animation frames")
