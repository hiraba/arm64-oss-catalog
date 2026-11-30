"""Find DLL names in LLVM's Windows ARM64 import archives for the OS loader."""
from pathlib import Path
import re
import struct
import sys


def imports(path):
    data = path.read_bytes()
    if not data.startswith(b"!<arch>\n"):
        return set()
    offset = 8
    names = set()
    while offset < len(data):
        header = data[offset:offset + 60]
        size = int(header[48:58])
        member = data[offset + 60:offset + 60 + size]
        offset += 60 + size + size % 2
        if member[:4] == b"\0\0\xff\xff" and member[6:8] == b"d\xaa":
            parts = member[20:].split(b"\0")
            if len(parts) > 1 and re.fullmatch(rb"[\w+.-]+\.dll", parts[1], re.I):
                names.add(parts[1].decode("ascii"))
        elif member[:2] == b"d\xaa":
            # A regular object with code or initialized data must be linked too.
            count = struct.unpack_from("<H", member, 2)[0]
            for sec in range(count):
                entry = member[20 + sec * 40:60 + sec * 40]
                if len(entry) != 40:
                    return set()
                if struct.unpack_from("<I", entry, 16)[0] and not entry[:8].startswith(b".idata$"):
                    return set()
    return names


if __name__ == "__main__":
    root = Path(sys.argv[1])
    with Path(sys.argv[2]).open("w") as manifest:
        for path in sorted(root.glob("*.a")):
            for name in sorted(imports(path)):
                print(path, name, sep="\t", file=manifest)
