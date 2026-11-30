#!/usr/bin/env python3
"""Package or exercise native ARM64 builds of Asar and SuperFamiconv."""
import argparse
import hashlib
import importlib.util
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

import check as cli

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "asar-sfc"
PROJECTS = {
    "asar": "6a6dbdaed8cb773e583052ce4f66375bd896c3a1",
    "superfamiconv": "ee30a652c4ec46cb3898f93535e02cf4e6b817c5",
}
WINDOWS = os.name == "nt"
SUFFIX = ".exe" if WINDOWS else ""
LIBRARY = "asar.dll" if WINDOWS else "libasar.3.dylib"
RUST_TARGET = "aarch64-pc-windows-msvc" if WINDOWS else "aarch64-apple-darwin"


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)


def run(*args, **kwargs):
    subprocess.run([str(arg) for arg in args], check=True, **kwargs)


def extract(archive, destination, root):
    # Both the pinned upstream trees and the Cargo vendor tree contain ordinary files.
    with tarfile.open(archive) as tar:
        for item in tar:
            parts = Path(item.name).parts
            if (not parts or parts[0] != root or ".." in parts or
                    not (item.isfile() or item.isdir())):
                raise ValueError("Unexpected source archive entry: " + item.name)
            tar.extract(item, destination)


def archive_tree(tree, archive, name):
    with tarfile.open(archive, "w:gz", compresslevel=5) as tar:
        tar.add(tree, arcname=name)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare_source(project, src, work, bundle):
    rev = PROJECTS[project]
    archive = bundle / "upstream.tar.gz"
    if (src / ".git").exists():
        actual = subprocess.check_output(["git", "-C", src, "rev-parse", "HEAD"], text=True).strip()
        if actual != rev:
            raise ValueError(f"Expected upstream {rev}, got {actual}")
        run("git", "-c", "core.autocrlf=false", "-C", src, "archive", "--prefix=upstream/",
            "--format=tar.gz", "-o", archive, rev)
    else:
        # Archives also carry the commit in the global PAX comment written by git archive.
        files = ["upstream.tar.gz"] + (["rust-vendor.tar.gz"] if project == "superfamiconv" else [])
        expected = dict(line.split("  ", 1)[::-1] for line in
                        (src / "SHA256SUMS").read_text(encoding="ascii").splitlines())
        for name in files:
            if sha(src / name) != expected[name]:
                raise ValueError("Invalid bundled source digest for " + name)
            copy(src / name, bundle / name)
    with tarfile.open(archive) as tar:
        if tar.pax_headers.get("comment") != rev:
            raise ValueError("Source archive has an unexpected Git commit")
    extract(archive, work, "upstream")
    return work / "upstream"


def read_binding(package):
    module = importlib.util.spec_from_file_location("asar_api", package / "bindings/python/asar.py")
    binding = importlib.util.module_from_spec(module)
    module.loader.exec_module(binding)
    return binding


def check_tiles(exe, package, work):
    fixture = package / "fixtures/test_data/basic/rgba_flip.png"
    golden = ASSETS / "golden"
    for label, flags in [("", []), ("-unfolded", ["-F"])]:
        run(exe, "convert", "-i", fixture, "-m", "map.bin", "-t", "tiles.bin", "-p", "palette.bin",
            *flags, cwd=work)
        for name in ("map", "tiles", "palette"):
            expected = name + (label if name != "palette" else "") + ".bin"
            if (work / (name + ".bin")).read_bytes() != (golden / expected).read_bytes():
                raise ValueError(f"{name} differs from the upstream reference in mode {flags}")


def check_package(project, package):
    exe = package / "bin" / (project + SUFFIX)
    cli.check_arch(exe)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if project == "superfamiconv":
            check_tiles(exe, package, work)
        else:
            cli.check_asar(exe, work)
            lib = package / "bin" / LIBRARY
            cli.check_arch(lib)
            api = read_binding(package)
            if not api.init(str(lib)):
                raise RuntimeError("Failed to initialize the packaged Asar shared library")
            try:
                if api.version() != 10901 or api.apiversion() != 303:
                    raise ValueError("Unexpected Asar or API version")
                ok, rom = api.patch(str(work / "fixture.asm"), bytes(32768), override_checksum=False)
                if not ok or rom != (work / "fixture.sfc").read_bytes():
                    raise ValueError(f"Library and CLI patch results differ: {api.geterrors()}")
            finally:
                api.close()
    print(f"PASS {project} {platform.system()} ARM64", flush=True)


def asar(src, work, out):
    build = work / "cmake"
    config = ["-A", "ARM64"] if WINDOWS else ["-DCMAKE_OSX_ARCHITECTURES=arm64"]
    run("cmake", "-S", src / "src", "-B", build, "-DASAR_GEN_LIB=OFF",
        "-DCMAKE_BUILD_TYPE=Release", *config)
    run("cmake", "--build", build, "--config", "Release", "--parallel", "4")
    exe = next((build / "asar/bin").rglob("asar" + SUFFIX))
    lib = next((build / "asar/lib").rglob(LIBRARY))
    for kind, target in [("app", exe), ("dll", lib)]:
        harness = next((build / "asar-tests").rglob("asar-" + kind + "-test" + SUFFIX))
        command = [harness, target, src / "tests", src / "dummy_rom.sfc", work / ("test-" + kind)]
        result = subprocess.run(command, capture_output=True, cwd=work)
        if result.returncode or b"94 out of 94 performed tests succeeded." not in result.stdout:
            sys.stdout.buffer.write(result.stdout + result.stderr)
            raise RuntimeError(f"Asar upstream {kind} suite failed")
        print("PASS 94 upstream " + kind + " tests", flush=True)
    copy(exe, out / "bin" / exe.name)
    copy(lib, out / "bin" / LIBRARY)
    if WINDOWS:
        copy(next((build / "asar/lib").rglob("asar.lib")), out / "lib/asar.lib")
    else:
        (out / "bin/libasar.dylib").symlink_to(LIBRARY)
    shutil.copytree(src / "src/asar-dll-bindings", out / "bindings")
    shutil.copytree(src / "docs", out / "docs")
    shutil.copytree(src / "ext", out / "ext")
    for name in ["LICENSE", "license-lgpl.txt", "license-gpl.txt", "license-wtfpl.txt"]:
        copy(src / name, out / "licenses/asar" / name)
    for file in ["platform/file-helpers.cpp", "crc32.cpp"]:
        copy(src / "src/asar" / file, out / "licenses/asar" / Path(file).name)
    copy(ASSETS / "notices/highlight-11.9.0-BSD.txt", out / "licenses/highlight-11.9.0-BSD.txt")


def crate_licenses(vendor, licenses):
    starts = ("LICENSE", "LICENCE", "COPYING", "COPYRIGHT", "NOTICE", "UNLICENSE", "PATENTS", "AUTHORS")
    for crate in sorted(vendor.iterdir()):
        dest = licenses / "crates" / crate.name
        for file in crate.rglob("*"):
            if file.is_file() and file.name.upper().startswith(starts):
                copy(file, dest / file.relative_to(crate))
        for file in (ASSETS / "notices").glob(crate.name + "-*.txt"):
            copy(file, dest / file.name)
        if not dest.is_dir():
            raise ValueError("Missing license for " + crate.name)
    sysroot = Path(subprocess.check_output(["rustc", "--print", "sysroot"], text=True).strip())
    rustdoc = sysroot / "share/doc/rust"
    notice = rustdoc / "COPYRIGHT-library.html"
    if not notice.exists():
        notice = rustdoc / "COPYRIGHT.html"
    copy(notice, licenses / "rust" / notice.name)
    shutil.copytree(rustdoc / "licenses", licenses / "rust/licenses")


def superfamiconv(src, work, out):
    bundle = out / "source"
    vendor = work / "vendor"
    archive = bundle / "rust-vendor.tar.gz"
    if archive.exists():
        extract(archive, work, "vendor")
    else:
        run("cargo", "vendor", "--locked", "--versioned-dirs", vendor, cwd=src)
        archive_tree(vendor, archive, "vendor")
    # paths in this .cargo/config.toml resolve relative to the source root
    (src / ".cargo").mkdir(exist_ok=True)
    (src / ".cargo/config.toml").write_text(
        '[source.crates-io]\nreplace-with = "local"\n[source.local]\ndirectory = "../vendor"\n',
        encoding="utf-8")
    opts = ["--offline", "--locked", "--target", RUST_TARGET, "--target-dir", work / "target"]
    env = os.environ.copy()
    if WINDOWS:
        env["CARGO_TARGET_AARCH64_PC_WINDOWS_MSVC_RUSTFLAGS"] = "-C target-feature=+crt-static"
    run("cargo", "test", *opts, cwd=src, env=env)
    run("cargo", "build", "--release", *opts, cwd=src, env=env)
    name = "superfamiconv" + SUFFIX
    copy(work / "target" / RUST_TARGET / "release" / name, out / "bin" / name)
    fixture = Path("test_data/basic/rgba_flip.png")
    copy(src / fixture, out / "fixtures" / fixture)
    copy(src / "LICENSE", out / "licenses/superfamiconv-LICENSE")
    copy(src / "README.md", out / "docs/upstream-README.md")
    shutil.copytree(src / "img", out / "docs/img")
    crate_licenses(vendor, out / "licenses")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROJECTS)
    parser.add_argument("--check-only", action="store_true")
    parser.add_argument("paths", type=Path, nargs="+", help="source and destination, or extracted package with --check-only")
    args = parser.parse_args()
    if platform.system() not in {"Windows", "Darwin"} or platform.machine().lower() not in {"arm64", "aarch64"}:
        parser.error("Run with native ARM64 Python on macOS or Windows")
    if len(args.paths) != (1 if args.check_only else 2):
        parser.error("Use <project> <source> <output> or <project> --check-only <output>")
    out = args.paths[-1].resolve()
    if args.check_only:
        check_package(args.project, out)
        return
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Output must be an empty or new directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    # A short system temporary path keeps MSVC object and depfile paths manageable.
    with tempfile.TemporaryDirectory(prefix="at-") as tmp:
        work = Path(tmp).resolve()
        package = work / "package"
        bundle = package / "source"
        bundle.mkdir(parents=True)
        src = prepare_source(args.project, args.paths[0].resolve(), work, bundle)
        {"asar": asar, "superfamiconv": superfamiconv}[args.project](src, work, package)
        copy(HERE / "package-tools.py", bundle / "package-tools.py")
        copy(HERE / "check.py", bundle / "check.py")
        shutil.copytree(ASSETS, bundle / "asar-sfc", ignore=shutil.ignore_patterns("__pycache__"))
        copy(ASSETS / (args.project + ".md"), package / "README.md")
        (bundle / "SHA256SUMS").write_text("".join(
            f"{sha(path)}  {path.name}\n" for path in sorted(bundle.glob("*.tar.gz"))), encoding="ascii")
        # The child releases the dynamic library before the staging tree is removed on Windows.
        run(sys.executable, "-B", bundle / "package-tools.py", args.project, "--check-only", package)
        shutil.copytree(package, out, symlinks=True, dirs_exist_ok=True)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
