"""Apply verified target-architecture and build-tool changes to pinned dependencies."""
import hashlib
from pathlib import Path
import subprocess
import tarfile

packages = {
    "crypton-2.2.7": ("623f9db75d6fbac4d2ff4d71e4104293526cc0250a3b730d7c93acff60317111", "Crypto/Random/Entropy/Windows.hs"),
    "xml-conduit-1.10.1.0": ("118ada3837b80c6327b11449bdab50d620043731be2b2494eadcd8e854bff83f", "xml-conduit.cabal"),
    "Glob-0.10.2": ("6af672ac8427d35cbd42d64142dc288feab266f0be92dae3c696e8860d8173c0", "System/FilePath/Glob/Utils.hs"),
    "hsc2hs-0.68.10": ("6f4e34d788fe2ca7091ee0a10307ee8a7c060a1ba890f2bffad16a7d4d5cef76", "src/Main.hs"),
}
# Revisions are the exact package descriptions from the signed Cabal plan.
revisions = {
    "crypton-2.2.7": (1, "eaa8bd04a14068a0eb72f247c42385f07777014a7c1786ef0de10a91bde6dbbf"),
    "xml-conduit-1.10.1.0": (0, "0e2416a214a326298df596f255c16acd6da69a9b14d5726c2b8fb7b8156765fe"),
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
    if pkg.startswith("xml-conduit-"):
        # The upstream custom Setup only initializes the doctest test suite.
        # The library build uses Cabal's standard build hooks.
        old = b"build-type:      Custom"
        setup = b"custom-setup\n    setup-depends:   base >= 4 && <5, Cabal <4, cabal-doctest >= 1 && <1.1\n"
        if data.count(setup) != 1:
            raise ValueError(f"Unexpected XML setup stanza in {path}")
        data = data.replace(setup, b"")
        new = b"build-type:      Simple"
    else:
        old = b"elif defined(ARCH_X86_64)" if pkg.startswith("crypton-") else b"elif defined(x86_64_HOST_ARCH)"
        new = old + b" || defined(aarch64_HOST_ARCH)"
    if data.count(old) != 1:
        raise ValueError(f"Unexpected source in {path}")
    path.write_bytes(data.replace(old, new))
