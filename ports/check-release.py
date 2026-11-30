"""Verify downloaded core release files and run the native acceptance checks."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

root = Path(sys.argv[1]).resolve()
verify = Path(__file__).with_name("check.py")
suffix = "-windows-arm64.zip" if os.name == "nt" else "-macos-arm64.tar.gz"
digests = dict(line.split("  ", 1)[::-1] for line in (root / "SHA256SUMS").read_text().splitlines())
for name in ("binjgb", "guetzli", "maxcso", "rfxgen", "vgmstream", "wabt", "ww2ogg", "xlsxio", "xsv"):
    archives = [p for p in root.glob(name + "-*" + suffix) if "-codecs-" not in p.name]
    assert len(archives) == 1, (name, archives)
    archive = archives[0]
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == digests[archive.name], archive
    with tempfile.TemporaryDirectory() as directory:
        if os.name == "nt":
            with zipfile.ZipFile(archive) as bundle:
                bundle.extractall(directory)
        else:
            subprocess.run(["tar", "-xzf", archive, "-C", directory], check=True)
        subprocess.run([sys.executable, verify, name, directory], check=True)
