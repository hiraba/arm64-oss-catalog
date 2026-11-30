"""Compare the actual output of the Windows ARM64 Haskell executable to every pinned input."""
import hashlib
import json
from pathlib import Path

expected = json.loads(Path("resources.json").read_text())
actual = {p.relative_to("extracted").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
          for p in Path("extracted").rglob("*") if p.is_file()}
if actual != expected:
    raise SystemExit("Resource paths or contents differ")
print(f"Checked all {len(expected)} embedded Pandoc resources, including hidden OOXML relationships")
