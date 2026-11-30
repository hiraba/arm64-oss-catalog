"""Add the Windows ARM64 calling convention to the two older packages in this plan."""
import hashlib
from pathlib import Path
import subprocess
import tarfile

packages = {
    "Glob-0.10.2": ("6af672ac8427d35cbd42d64142dc288feab266f0be92dae3c696e8860d8173c0", "System/FilePath/Glob/Utils.hs"),
    "hsc2hs-0.68.10": ("6f4e34d788fe2ca7091ee0a10307ee8a7c060a1ba890f2bffad16a7d4d5cef76", "src/Main.hs"),
}
# Revisions are the exact package descriptions from the signed Cabal plan.
revisions = {
    "Glob-0.10.2": (3, "dd2ddbecae8f84e8f4cacb5b856901a19c25ceaa11f2525d3ee88d034acb0081"),
    "hsc2hs-0.68.10": (5, "39b25fd929b02b01a3fe59fec7ca8b2da6f0f9e282276b7a84e63a4702c4d725"),
}
root = Path("arm64-packages")
root.mkdir()
for pkg, (digest, source) in packages.items():
    archive = root / (pkg + ".tar.gz")
    subprocess.run(["curl", "-fsSL", "--retry", "3", f"https://hackage-content.haskell.org/package/{pkg}.tar.gz",
                    "-o", archive], check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Incorrect source archive: {pkg}")
    with tarfile.open(archive) as tar:
        tar.extractall(root, filter="data")
    revision, revision_digest = revisions[pkg]
    descriptor = next((root / pkg).glob("*.cabal"))
    subprocess.run(["curl", "-fsSL", "--retry", "3", f"https://hackage-content.haskell.org/package/{pkg}/revision/{revision}.cabal",
                    "-o", descriptor], check=True)
    if hashlib.sha256(descriptor.read_bytes()).hexdigest() != revision_digest:
        raise ValueError(f"Incorrect Cabal revision: {pkg}")
    path = root / pkg / source
    data = path.read_bytes()
    old = b"elif defined(x86_64_HOST_ARCH)"
    if data.count(old) != 1:
        raise ValueError(f"Unexpected architecture selection in {path}")
    path.write_bytes(data.replace(old, old + b" || defined(aarch64_HOST_ARCH)"))
