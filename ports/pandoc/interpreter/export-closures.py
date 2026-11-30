"""Export the Haskell values the bytecode linker requests through GetProcAddress."""
from pathlib import Path
import re
import subprocess
import sys

nm, output, *archives = sys.argv[1:]
symbols = set()
for archive in archives:
    table = subprocess.check_output([nm, "--extern-only", "--defined-only", archive], text=True)
    for line in table.splitlines():
        entry = line.split()
        if len(entry) == 3 and re.fullmatch(r"[A-Za-z0-9_.$]+_(closure|con_info|bytes)", entry[2]):
            symbols.add(entry[2])
# PE exports have 16-bit ordinals. Exporting every internal object label
# would exceed that limit with ghc-internal alone.
if not 0 < len(symbols) < 65536:
    raise ValueError(f"Invalid export count: {len(symbols)}")
Path(output).write_text("EXPORTS\n" + "\n".join(sorted(symbols)) + "\n")
print(f"Created an export table for {len(symbols)} compiled Haskell symbols")
