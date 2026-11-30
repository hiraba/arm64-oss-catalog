"""Copy the LLVM MinGW runtime DLLs imported by this target program."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

reader, image, runtime_dir = sys.argv[1:]
image = Path(image)
available = {p.name.lower(): p for p in Path(runtime_dir).glob("*.dll")}
pending = [image]
seen = set()
while pending:
    current = pending.pop()
    imports = subprocess.check_output([reader, "--coff-imports", current], text=True)
    for name in re.findall(r"^\s+Name: ([^\r\n]+\.dll)\s*$", imports, re.MULTILINE | re.IGNORECASE):
        key = name.lower()
        if key in available and key not in seen:
            seen.add(key)
            destination = image.parent / available[key].name
            shutil.copyfile(available[key], destination)
            print(f"{current.name} imports {destination.name}")
            pending.append(destination)
