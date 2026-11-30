"""Generate registration tables for symbols already linked into the target GHC runtime."""
from pathlib import Path
import re
import subprocess
import sys

nm, output, *archives = sys.argv[1:]
directory = Path(output)
directory.mkdir()
symbols = set()
for archive in archives:
    table = subprocess.check_output([nm, "--extern-only", "--defined-only", archive], text=True)
    for row in table.splitlines():
        fields = row.split()
        if (len(fields) == 3 and fields[1] in {"T", "D", "R", "B", "S", "W", "V"}
                and re.fullmatch(r"[A-Za-z0-9_.$]+", fields[2])):
            symbols.add(fields[2])
if not symbols:
    raise ValueError("No public symbols in target archives")
names = sorted(symbols)
functions = []
# Each C translation unit stays small enough for standard COFF section limits.
for start in range(0, len(names), 2000):
    chunk = names[start:start + 2000]
    function = f"register_arm64_symbols_{start}"
    functions.append(function)
    with (directory / (function + ".c")).open("w") as file:
        print('#include "Rts.h"\n#include "rts/Linker.h"', file=file)
        for i, name in enumerate(chunk):
            print(f'extern unsigned char symbol_{i}[] __asm__("{name}");', file=file)
        print('static struct { char *name; void *address; } const entries[] = {', file=file)
        for i, name in enumerate(chunk):
            print(f'  {{"{name}", symbol_{i}}},', file=file)
        print('};', file=file)
        print(f'int {function}(void) {{', file=file)
        print('  for (size_t n = 0; n < sizeof(entries) / sizeof(entries[0]); ++n)', file=file)
        print('    if (!insertSymbol(L"prelinked", entries[n].name, entries[n].address)) return 0;', file=file)
        print('  return 1;\n}', file=file)
with (directory / "register.c").open("w") as file:
    for function in functions:
        print(f"extern int {function}(void);", file=file)
    print("int register_arm64_symbols(void) {", file=file)
    for function in functions:
        print(f"  if (!{function}()) return 0;", file=file)
    print("  return 1;\n}", file=file)
print(f"Generated registration entries for {len(names)} linked symbols")
