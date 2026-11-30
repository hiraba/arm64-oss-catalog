"""Package or exercise the three ROM tools on a native ARM64 host."""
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

HERE = Path(__file__).resolve().parent
PROJECTS = ("flips", "asar", "superfamiconv")


def check(project, package):
    if project == "flips":
        subprocess.run([sys.executable, HERE / "flips/build.py", package, "--check-only"], check=True)
        if os.name == "nt":
            subprocess.run(["pwsh", "-NoProfile", "-File", HERE / "verify-flips-gui.ps1",
                            "-Executable", package / "bin/FlipsGUI.exe"], check=True)
    else:
        subprocess.run([sys.executable, HERE / "package-tools.py", project, "--check-only", package], check=True)


def run(action, project, dist, checkout, tag, system):
    stem = f"{project}-{system}-arm64"
    win = system == "windows"
    archive = dist / (stem + (".zip" if win else ".tar.gz"))
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        package = tmp / stem
        if action == "download":
            subprocess.run(["gh", "release", "download", tag, "-R", "hiraba/arm64-oss-catalog",
                            "--pattern", archive.name, "--dir", dist], check=True)
            sums = (dist / "SHA256SUMS").read_text().splitlines()
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            if f"{digest}  {archive.name}" not in sums:
                raise ValueError(f"Checksum mismatch: {archive.name}")
        if action == "build":
            if project == "flips":
                subprocess.run([sys.executable, HERE / "flips/build.py", "--checkout", checkout, package], check=True)
            else:
                subprocess.run([sys.executable, HERE / "package-tools.py", project, checkout, package], check=True)
            if win:
                # Cargo ships some source notices with Unix epoch mtimes. ZIP starts in 1980.
                with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
                    for file in sorted(package.rglob("*")):
                        if file.is_file():
                            z.write(file, file.relative_to(tmp).as_posix())
            else:
                with tarfile.open(archive, "w:gz") as t:
                    t.add(package, arcname=stem)
        else:
            shutil.unpack_archive(archive, tmp)
            check(project, package)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["build", "check", "download"])
    parser.add_argument("project", choices=[*PROJECTS, "all"])
    parser.add_argument("dist", type=Path)
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--tag")
    args = parser.parse_args()
    if args.action == "build" and (args.project == "all" or not args.checkout):
        parser.error("To build, select a single project and specify --checkout")
    if args.action == "download" and not args.tag:
        parser.error("Specify a release with --tag")
    system = platform.system()
    if system not in ("Windows", "Darwin") or platform.machine().lower() not in ("arm64", "aarch64"):
        parser.error("Use native ARM64 Python on Windows or macOS")
    dist = args.dist.resolve()
    dist.mkdir(parents=True, exist_ok=True)
    if args.action == "download":
        subprocess.run(["gh", "release", "download", args.tag, "-R", "hiraba/arm64-oss-catalog",
                        "--pattern", "SHA256SUMS", "--dir", dist], check=True)
    for project in (PROJECTS if args.project == "all" else [args.project]):
        run(args.action, project, dist, args.checkout, args.tag,
            "windows" if system == "Windows" else "macos")
        print(f"{args.action} passed: {project}", flush=True)


if __name__ == "__main__":
    main()
