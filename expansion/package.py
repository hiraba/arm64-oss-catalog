"""Build and test the catalog packages with native host tools."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

GROUPS = {
    "codecs": ("lz4", "flac", "wavpack"),
    "git-tools": ("delta",),
    "development": ("rgbds", "wla-dx", "sjasmplus"),
    "media": ("optipng", "jpegoptim", "webp"),
    "xml": ("expat",),
}
ROOT = Path(__file__).resolve().parent


def archive(project, target, package, dest):
    stem = f"{project}-{target}-arm64"
    if target == "windows":
        if project != "delta":
            clang = Path(shutil.which("clang")).resolve()
            notices = clang.parent.parent / "share" / "licenses"
            for component in ("crt", "headers", "libc++", "libunwind", "compiler-rt", "llvm", "winpthreads", "libwinpthread"):
                upstream = notices / component
                if upstream.is_dir():
                    shutil.copytree(upstream, package / "licenses/toolchain" / component, dirs_exist_ok=True)
        path = dest / (stem + ".zip")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for file in sorted(package.rglob("*")):
                if file.is_file():
                    z.write(file, (Path(stem) / file.relative_to(package)).as_posix())
    else:
        path = dest / (stem + ".tar.gz")
        with tarfile.open(path, "w:gz", compresslevel=6) as t:
            t.add(package, arcname=stem)
    print(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}", flush=True)
    return path


def check(group, project, target, dest):
    stem = f"{project}-{target}-arm64"
    windows = target == "windows"
    filename = stem + (".zip" if windows else ".tar.gz")
    with tempfile.TemporaryDirectory() as tmp:
        # Archives are those produced by this recipe or verified against the release manifest.
        shutil.unpack_archive(dest / filename, tmp)
        unpacked = Path(tmp) / stem
        names = [f.name for f in unpacked.rglob("*") if f.is_file()]
        if not any("license" in n.lower() or "copying" in n.lower() for n in names):
            raise ValueError(f"{filename} is missing its license")
        if "build.py" not in names:
            raise ValueError(f"{filename} is missing its rebuild script")
        env = os.environ.copy()
        if windows:
            # Test standalone downloads without third-party DLL directories on PATH.
            root = Path(os.environ["SYSTEMROOT"])
            env["PATH"] = os.pathsep.join(map(str, [root / "System32", root]))
        subprocess.run([sys.executable, ROOT / group / "build.py", project,
                        unpacked, "--check-only"], check=True, env=env)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("build", "check"))
    p.add_argument("group", choices=[*GROUPS, "all"])
    p.add_argument("dest", type=Path)
    args = p.parse_args()
    system = platform.system()
    if system not in {"Darwin", "Windows"} or platform.machine().lower() not in {"arm64", "aarch64"}:
        p.error(f"a native ARM64 Python interpreter is required ({system}, {platform.machine()})")
    target = "windows" if system == "Windows" else "macos"
    dest = args.dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    groups = GROUPS if args.group == "all" else [args.group]
    for group in groups:
        for project in GROUPS[group]:
            print(f"::group::{args.action} {project} on {target}", flush=True)
            if args.action == "build":
                with tempfile.TemporaryDirectory() as tmp:
                    out = Path(tmp) / "package"
                    subprocess.run([sys.executable, ROOT / group / "build.py",
                                    project, out], check=True)
                    archive(project, target, out, dest)
            else:
                check(group, project, target, dest)
            print("::endgroup::", flush=True)


if __name__ == "__main__":
    main()
