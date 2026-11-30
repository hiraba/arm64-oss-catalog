"""Build the upstream Pandoc CLI with a native Windows AArch64 GHC."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import struct
import sys

GHC_TAG = "ghc-10.1.20261114-02693d8b17"
GHC_RELEASE = f"https://github.com/meop/ghc-windows-aarch64/releases/download/{GHC_TAG}"
MEOP = "93387b295624cfcc7a887f20325fcd81f643dbe6"
PANDOC = "3dde36a9ddd68b8677397d9c59c891d9b8763b89"
SOURCES = {
    "ghc.tar.gz": (f"{GHC_RELEASE}/ghc-10.1.20261114-aarch64-unknown-mingw32.tar.gz",
                   "0ad2ebd1a05f6bb140a905ef1d6545a9d74459c3694969c14dc280682a49aaca"),
    "hsc2hs.tar.gz": (f"{GHC_RELEASE}/hsc2hs-0ac065c.tar.gz",
                       "67fa97506b1ac2b327bf12831c467aa640c2d304f1a12feed805d84e4656398e"),
    "pandoc.tar.gz": (f"https://codeload.github.com/jgm/pandoc/tar.gz/{PANDOC}",
                      "7af064b201d137217032419806a8953afaa946dbee87db9d6f15b2ef0773ea0b"),
    "patches.tar.gz": (f"https://codeload.github.com/meop/ghc-windows-aarch64/tar.gz/{MEOP}",
                       "1f7e86ca9784feb3c6e7ccee48de9c2f199d92e3972a300fb2d465d94557f5a5"),
    "cabal.zip": ("https://downloads.haskell.org/~cabal/cabal-install-3.18.2.0/cabal-install-3.18.2.0-x86_64-mingw64.zip",
                  "7430982fd2aedef41539155d819e7e24349c664206ecf8c6e53c1c31acdbe630"),
}
HERE = Path(__file__).resolve().parent


def run(*args, cwd=None):
    command = [str(a) for a in args]
    print("+", subprocess.list2cmdline(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def unpack(work, name, destination, strip=0):
    url, expected = SOURCES[name]
    archive = work / name
    if not archive.is_file():
        run("curl.exe", "-fLsS", "--retry", "3", "-o", archive, url)
    with archive.open("rb") as src:
        digest = sha256()
        for data in iter(lambda: src.read(8 * 1024 * 1024), b""):
            digest.update(data)
    if digest.hexdigest() != expected:
        raise RuntimeError(f"Bad SHA-256 for {name}")
    # CI may restore Cabal's existing dist-newstyle inside the source directory.
    destination.mkdir(parents=True, exist_ok=True)
    run("tar", "-xf", archive, f"--strip-components={strip}", "-C", destination)


def pe_arm(path):
    with path.open("rb") as f:
        f.seek(60)
        offset, = struct.unpack("<I", f.read(4))
        f.seek(offset)
        assert f.read(6) == b"PE\0\0\x64\xaa", f"Expected PE ARM64 at {path}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    work, output = args.work.resolve(), args.output.resolve()
    work.mkdir(exist_ok=True, parents=True)
    source, ghc, cabal = work / "src", work / "ghc/bin/ghc.exe", work / "cabal/cabal.exe"
    for name, dest, strip in [("ghc.tar.gz", ghc.parent.parent, 1), ("cabal.zip", cabal.parent, 0),
                              ("pandoc.tar.gz", source, 1), ("hsc2hs.tar.gz", work / "hsc2hs", 0),
                              ("patches.tar.gz", work / "meop", 1)]:
        unpack(work, name, dest, strip)
    pe_arm(ghc)
    os.environ["CABAL_DIR"] = str(work / "store")
    os.environ["PATH"] = os.pathsep.join([str(ghc.parent), str(ghc.parent.parent / "mingw/bin"),
                                         os.environ["PATH"], str(Path(os.environ["ProgramFiles"]) / "Git/usr/bin")])
    run(ghc, "--info")
    run(ghc, "-e", "putStrLn \"WinARM GHCi works\"")
    run(cabal, "--version")
    run(cabal, "update", cwd=work)
    # These upstream compatibility patches target the exact package versions below.
    patched = ["blaze-markup-0.8.3.0", "semialign-1.4", "strict-0.5.1", "network-3.2.9.0"]
    for package in patched:
        run(cabal, "get", package, cwd=work)
        run("git", "apply", "--whitespace=nowarn", work / "meop/scripts/patches" / (package + ".patch"), cwd=work / package)
    # Win64 uses the default calling convention and pointer-sized handles on AArch64.
    for package, file, condition in [
        ("Glob-0.10.2", "System/FilePath/Glob/Utils.hs", "#elif defined(x86_64_HOST_ARCH)"),
        ("crypton-2.2.7", "Crypto/Random/Entropy/Windows.hs", "#elif defined(ARCH_X86_64)"),
    ]:
        run(cabal, "get", package, cwd=work)
        source_file = work / package / file
        original = source_file.read_text(encoding="utf-8")
        if original.count(condition) != 1:
            raise ValueError(f"Unexpected {package} Windows FFI source")
        source_file.write_text(original.replace(condition, condition + " || defined(aarch64_HOST_ARCH)"), encoding="utf-8")
        patched.append(package)
    # GHC's C stubs include RTS headers requiring C11. Preserve the GNU extensions crypton uses.
    crypton_cabal = work / "crypton-2.2.7/crypton.cabal"
    crypton_config = crypton_cabal.read_text(encoding="utf-8")
    if crypton_config.count("-std=gnu99") != 1:
        raise ValueError("Unexpected crypton C language standard")
    crypton_cabal.write_text(crypton_config.replace("-std=gnu99", "-std=gnu11"), encoding="utf-8")
    serialise = "serialise-0.2.6.1"
    run(cabal, "get", serialise, cwd=work)
    # Git for Windows may check out the catalog patch with CRLF; Cabal extracts the source with LF.
    serialise_patch = work / "serialise.patch"
    serialise_patch.write_bytes((HERE / "serialise-ghc10.patch").read_bytes().replace(b"\r\n", b"\n"))
    serialise_file = work / serialise / "src/Codec/Serialise/Class.hs"
    serialise_file.write_bytes(serialise_file.read_bytes().replace(b"\r\n", b"\n"))
    run("git", "-c", "core.autocrlf=false", "apply", "--whitespace=nowarn", serialise_patch, cwd=work / serialise)
    patched.append(serialise)
    project = """index-state: 2026-11-29T00:00:00Z
packages: ../hsc2hs {packages}
allow-newer: base, ghc-prim, ghc-bignum, template-haskell, containers, time, deepseq, bytestring, text, directory, filepath, process, Win32, array, os-string, file-io, stm, mtl, transformers, parsec, exceptions, binary, semaphore-compat
package data-default-class
  ghc-options: -package base
package hashable
  ghc-options: -package ghc-bignum
package pandoc
  flags: +embed_data_files
package pandoc-cli
  flags: +lua +server
  ghc-options: "-optl-Wl,-Map,{link_map}" -optl-Wl,--verbose
package lua
  flags: +cross-compile
package digest
  flags: -pkg-config
""".format(packages=" ".join("../" + x for x in patched), link_map=(work / "pandoc-link.map").as_posix())
    (source / "cabal.project.local").write_text(project, encoding="ascii")
    flags = ["--with-compiler=" + str(ghc), "--disable-optimization", "-j4"]
    target = "pandoc-cli:exe:pandoc"
    run(cabal, "build", "--dry-run", *flags, target, cwd=source)
    output.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source / "dist-newstyle/cache/plan.json", output / "build-plan.json")
    run(cabal, "build", "--keep-going", *flags, "Glob:lib:Glob", "crypton:lib:crypton",
        "serialise:lib:serialise", cwd=source)
    probe = work / "check-kind.exe"
    run(cabal, "exec", "--with-compiler=" + str(ghc), "--disable-optimization", "--",
        ghc, "-package", "serialise", "-package", "cborg", HERE / "CheckKindRep.hs",
        "-outputdir", work, "-o", probe, cwd=source)
    run(probe)
    # Re-link the small CLI after a cache restore so the map and linker trace describe this executable.
    # The large Pandoc library and all other package builds remain reusable.
    for cli_build in (source / "dist-newstyle/build").glob("*/*/pandoc-cli-3.14"):
        if cli_build.is_dir():
            shutil.rmtree(cli_build)
    run(cabal, "build", "--keep-going", *flags, target, cwd=source)
    exe = Path(subprocess.check_output([cabal, "list-bin", *flags, target], cwd=source, text=True).strip())
    pe_arm(exe)
    shutil.copy2(exe, output / "pandoc.exe")
    shutil.copy2(source / "COPYING.md", output)
    shutil.copy2(source / "COPYRIGHT", output)
    shutil.copy2(work / "pandoc-link.map", output)
    run(sys.executable, HERE / "utf8-manifest.py", "apply", output / "pandoc.exe")
    run(output / "pandoc.exe", "--version")


if __name__ == "__main__":
    main()
