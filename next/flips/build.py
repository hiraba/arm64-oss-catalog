"""Build the pinned Floating IPS sources and test the installed package."""
import argparse
import gzip
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
SHARED = HERE if (HERE / "check.py").is_file() else HERE.parent
sys.path.insert(0, str(SHARED))
sys.dont_write_bytecode = True
from check import check_arch, check_flips

COMMIT = "359d414cff73b3e0400871d3c288a59b36564834"
ARCHIVE = "Flips-v198-source.tar.gz"


def get_source(checkout, package, work):
    archive = package / "source" / ARCHIVE
    archive.parent.mkdir()
    if checkout:
        head = subprocess.check_output(["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip()
        if head != COMMIT:
            raise ValueError(f"Expected Flips {COMMIT}, found {head}")
        raw = work / "source.tar"
        subprocess.run(["git", "-C", checkout, "archive", "--format=tar", "-o", raw,
                        COMMIT, "--", ".", ":(exclude)profile"], check=True)
        with raw.open("rb") as src, archive.open("wb") as dst, gzip.GzipFile(fileobj=dst, mode="wb", mtime=0) as gz:
            shutil.copyfileobj(src, gz)
    else:
        shutil.copyfile(HERE / ARCHIVE, archive)
    src = work / "upstream"
    src.mkdir()
    with tarfile.open(archive) as tar:
        for member in tar:
            path = Path(member.name)
            if path.is_absolute() or ".." in path.parts or not (member.isfile() or member.isdir()):
                raise ValueError(f"Unexpected source entry: {member.name}")
            tar.extract(member, src)
    return src


def compile_binaries(src, dest, work):
    suffix = src / "libdivsufsort-2.0.1"
    common = ["clang++", "-O2", "-std=c++98", "-fno-rtti", "-fno-exceptions", "-DNDEBUG",
              "-DFLIPS_COMMIT_COUNT=198", "-DHAVE_CONFIG_H", "-D__STDC_FORMAT_MACROS",
              "-I", str(suffix / "include"), "-I", str(src)]
    sources = [*sorted(src.glob("*.cpp")), *[suffix / "lib" / (f + ".c") for f in ("divsufsort", "sssort", "trsort")]]
    if os.name != "nt":
        subprocess.run([*common, "-arch", "arm64", "-DFLIPS_CLI", *sources, "-o", dest / "flips"], check=True)
        return
    rc = work / "flips.res.o"
    windres = shutil.which("llvm-windres") or shutil.which("windres")
    if not windres:
        raise RuntimeError("The CLANGARM64 llvm-windres resource compiler is required")
    subprocess.run([windres, "-O", "coff", "-i", "flips.rc", "-o", rc], cwd=src, check=True)
    for target, flags in [("FlipsGUI.exe", ["-mwindows"]), ("flips.exe", ["-municode", "-mconsole", HERE / "console.cpp"])]:
        subprocess.run([*common, "-DFLIPS_WINDOWS", *flags, *sources, rc, "-static",
                        "-lgdi32", "-lcomdlg32", "-lcomctl32", "-luser32", "-lkernel32", "-lshell32", "-ladvapi32",
                        "-o", dest / target], check=True)


def check(out):
    exe = out / "bin" / ("flips.exe" if os.name == "nt" else "flips")
    check_arch(exe)
    if os.name == "nt":
        check_arch(out / "bin/FlipsGUI.exe")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        check_flips(exe, work)
        original = work / "原本 データ.bin"
        original.write_bytes((work / "original.bin").read_bytes())
        patch = work / "差分 ファイル.bps"
        patch.write_bytes((work / "edit.bps").read_bytes())
        result = work / "復元 結果.bin"
        subprocess.run([exe, "--apply", patch, original, result], check=True)
        if result.read_bytes() != (work / "edited.bin").read_bytes():
            raise ValueError("Unicode-path BPS round trip changed the expected bytes")
    print("Flips passed IPS/BPS and Unicode-path acceptance", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--checkout", type=Path, help="pinned Git checkout for the first build")
    p.add_argument("--check-only", action="store_true")
    args = p.parse_args()
    out = args.output.resolve()
    if args.check_only:
        check(out)
        return
    if out.exists() and any(out.iterdir()):
        p.error("choose a new or empty output directory")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        work = Path(temp)
        package = work / "package"
        dest = package / "bin"
        dest.mkdir(parents=True)
        src = get_source(args.checkout, package, work)
        compile_binaries(src, dest, work)
        licenses = package / "licenses"
        licenses.mkdir()
        for name in ("COPYING", "COPYING.gpl3"):
            shutil.copy2(src / name, licenses / name)
        shutil.copy2(src / "libdivsufsort-2.0.1/COPYING", licenses / "libdivsufsort.txt")
        if os.name == "nt":
            notices = Path(shutil.which("clang++")).resolve().parent.parent / "share/licenses"
            for name in ("headers", "crt", "libc++", "libunwind", "compiler-rt"):
                if (notices / name).is_dir():
                    shutil.copytree(notices / name, licenses / name)
        for name in ("console.cpp", "build.py", "README.md", "LICENSE"):
            shutil.copy2(HERE / name, package / "source" / name)
        shutil.copy2(SHARED / "check.py", package / "source/check.py")
        shutil.copy2(HERE / "README.md", package / "README.md")
        check(package)
        if out.exists():
            out.rmdir()
        package.rename(out)


if __name__ == "__main__":
    main()
