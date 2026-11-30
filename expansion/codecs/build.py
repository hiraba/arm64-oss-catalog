"""Build, exercise and package native LZ4, WavPack or FLAC command-line tools."""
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

# Keep the recipe and source directories read-only when rebuilding a package.
sys.dont_write_bytecode = True

from check import PROGRAMS, verify

HERE = Path(__file__).resolve().parent
# Official release assets. The exact same archives ship with the binaries.
ARCHIVES = {
    "lz4": ("lz4/lz4", "v1.11.1", "lz4-1.11.1.tar.gz",
            "683fed08a844ad012196381e40badf80c0bbe4962959761416d41c9e67d77ec7"),
    "wavpack": ("dbry/WavPack", "5.9.0", "wavpack-5.9.0.tar.xz",
                "b5291bc4e6d69ebbd3da3800c5bf4a70f19bb92679b23e09b3b612c1e648d1ff"),
    "flac": ("xiph/flac", "1.5.0", "flac-1.5.0.tar.xz",
             "f2c1c76592a82ffff8413ba3c4a1299b6c7ab06c734dee03fd88630485c2b920"),
    "ogg": ("xiph/ogg", "v1.3.6", "libogg-1.3.6.tar.xz",
            "5c8253428e181840cd20d41f3ca16557a9cc04bad4a3d04cce84808677fa1061"),
}
LICENSES = {
    "lz4": ["LICENSE", "lib/LICENSE", "programs/COPYING"],
    "wavpack": ["COPYING"],
    "flac": ["COPYING.Xiph", "COPYING.GPL", "COPYING.LGPL", "COPYING.FDL", "ogg/COPYING"],
}
TARGETS = {
    "lz4": ["lz4cli"],
    "wavpack": ["wavpackapp", "wvunpack", "wvgain", "wvtag"],
    "flac": ["flacapp", "metaflac"],
}


def sources(key, package, scratch):
    repo, tag, filename, expected = ARCHIVES[key]
    archive = package / "source" / filename
    bundled = HERE / filename
    if bundled.is_file():
        shutil.copyfile(bundled, archive)
    else:
        url = f"https://github.com/{repo}/releases/download/{tag}/{filename}"
        subprocess.run(["curl", "--fail", "--location", "--silent", "--show-error", "--retry", "3",
                        "--output", str(archive), url], check=True)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Digest mismatch for {filename}")
    with tarfile.open(archive) as tar:
        members = tar.getmembers()
        for item in members:
            path = Path(item.name)
            if path.is_absolute() or ".." in path.parts or not (item.isdir() or item.isfile()):
                raise ValueError(f"Unexpected member in {filename}: {item.name}")
        tar.extractall(scratch, members=members)
    return scratch / filename.split(".tar.")[0]


def build(key, out):
    if platform.machine().lower() not in ("aarch64", "arm64") or sys.platform not in ("darwin", "win32"):
        raise SystemExit("Run with native ARM64 Python on macOS or Windows.")
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise SystemExit(f"Choose an empty or new output directory: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        scratch = Path(work)
        package = scratch / "package"
        (package / "source").mkdir(parents=True)
        src = sources(key, package, scratch)
        if key == "flac":
            # FLAC explicitly supports an ogg/ source subtree and links its static target.
            sources("ogg", package, scratch).rename(src / "ogg")
        source_dir = src / "build/cmake" if key == "lz4" else src
        build_dir = scratch / "build"
        command = [
            "cmake", "-S", str(source_dir), "-B", str(build_dir), "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5",
            "-DCMAKE_C_COMPILER=clang", "-DCMAKE_CXX_COMPILER=clang++", "-DBUILD_SHARED_LIBS=OFF",
        ]
        if sys.platform == "win32":
            command.extend(["-DCMAKE_EXE_LINKER_FLAGS=-static",
                            "-DCMAKE_LINK_SEARCH_START_STATIC=ON", "-DCMAKE_LINK_SEARCH_END_STATIC=ON"])
        else:
            command.append("-DCMAKE_OSX_ARCHITECTURES=arm64")
        if key == "flac":
            if sys.platform == "darwin":
                # Upstream getopt optionally links Homebrew gettext for error translations.
                command.append("-DCMAKE_DISABLE_FIND_PACKAGE_Intl=ON")
            command.extend(["-DBUILD_TESTING=OFF", "-DBUILD_CXXLIBS=OFF", "-DBUILD_EXAMPLES=OFF",
                            "-DBUILD_DOCS=OFF", "-DWITH_OGG=ON"])
        elif key == "wavpack":
            command.extend(["-DWAVPACK_BUILD_PROGRAMS=ON", "-DWAVPACK_ENABLE_LEGACY=ON"])
        else:
            command.extend(["-DLZ4_BUILD_CLI=ON", "-DBUILD_STATIC_LIBS=ON"])
        subprocess.run(command, check=True)
        subprocess.run(["cmake", "--build", str(build_dir), "--parallel", "4", "--target", *TARGETS[key]], check=True)
        for name in PROGRAMS[key]:
            filename = name + (".exe" if os.name == "nt" else "")
            binaries = [x for x in build_dir.rglob(filename) if x.is_file()]
            if len(binaries) != 1:
                raise FileNotFoundError(f"Expected one {filename}; found {binaries}")
            shutil.copy2(binaries[0], package / filename)
        for relative in LICENSES[key]:
            dest = package / "licenses" / key / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / relative, dest)
        for filename in ("build.py", "check.py", "README.md", "LICENSE"):
            shutil.copy2(HERE / filename, package / "source" / filename)
        shutil.copy2(HERE / "README.md", package / "README.md")
        verify(key, package)
        if out.exists():
            out.rmdir()  # only succeeds if still empty
        package.rename(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROGRAMS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-only", action="store_true", help="test an existing package offline")
    args = parser.parse_args()
    if args.check_only:
        verify(args.project, args.output.resolve())
    else:
        build(args.project, args.output.resolve())
