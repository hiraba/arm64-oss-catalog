#!/usr/bin/env python3
"""Build and exercise the catalog's native ARM64 image utilities."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile

from checks import check_package

HERE = Path(__file__).resolve().parent
WINDOWS = os.name == "nt"
JPEG = "libjpeg-turbo-3.2.1"
PNG = "libpng-1.6.59"
ZLIB = "zlib-1.3.2"
SOURCES = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
PROJECTS = {
    "optipng": ("optipng-7.9.1",),
    "jpegoptim": ("jpegoptim-1.5.6", JPEG),
    "webp": ("libwebp-1.6.0", JPEG, ZLIB, PNG),
}
TOOLS = {
    "optipng": ["optipng"],
    "jpegoptim": ["jpegoptim"],
    "webp": ["cwebp", "dwebp", "webpmux", "webpinfo", "img2webp"],
}


def run(*args):
    subprocess.run([str(arg) for arg in args], check=True)


def fetch(name, directory):
    record = SOURCES[name]
    target = directory / record["archive"]
    candidates = [HERE / record["archive"]]
    if os.environ.get("ARM64_MEDIA_CACHE"):
        candidates.append(Path(os.environ["ARM64_MEDIA_CACHE"]) / record["archive"])
    for local in candidates:
        if local.is_file():
            shutil.copyfile(local, target)
            break
    else:
        for url in record["urls"]:
            status = subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", target.as_posix(), url])
            if status.returncode == 0 and hashlib.sha256(target.read_bytes()).hexdigest() == record["sha256"]:
                break
    if not target.is_file() or hashlib.sha256(target.read_bytes()).hexdigest() != record["sha256"]:
        raise ValueError("Source unavailable or checksum mismatch: " + record["archive"])
    return target


def cmake(src, work, prefix, options, targets=(), install=False):
    build = work / ("build-" + src.name)
    args = ["cmake", "-S", src, "-B", build, "-G", "Ninja",
            "-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_C_COMPILER=clang", "-DCMAKE_CXX_COMPILER=clang++",
            "-DCMAKE_INSTALL_PREFIX=" + prefix.as_posix(), "-DCMAKE_INSTALL_LIBDIR=lib"]
    if WINDOWS:
        args.append("-DCMAKE_EXE_LINKER_FLAGS=-static")
    else:
        args.extend(["-DCMAKE_OSX_ARCHITECTURES=arm64", "-DCMAKE_APPLE_SILICON_PROCESSOR=arm64"])
    run(*args, *options)
    args = ["cmake", "--build", build, "--parallel", "4"]
    if targets:
        args.extend(["--target", *targets])
    run(*args)
    if install:
        run("cmake", "--install", build)
    return build


def build_tools(product, work):
    src = work / PROJECTS[product][0]
    prefix = work / "prefix"
    if product == "optipng":
        return cmake(src, work, prefix, ["-DOPTIPNG_BUILD_TESTS=OFF"], TOOLS[product])
    cmake(work / JPEG, work, prefix, ["-DENABLE_SHARED=OFF", "-DENABLE_STATIC=ON",
          "-DWITH_TURBOJPEG=OFF", "-DWITH_TOOLS=OFF", "-DWITH_TESTS=OFF"], install=True)
    jpeg = next((prefix / "lib").glob("*jpeg*.a"))
    inc = (prefix / "include").as_posix()
    if product == "jpegoptim":
        return cmake(src, work, prefix, ["-DLIBJPEG_INCLUDE_DIR=" + inc,
                     "-DLIBJPEG_LIBRARY=" + jpeg.as_posix()], TOOLS[product])
    cmake(work / ZLIB, work, prefix, ["-DZLIB_BUILD_SHARED=OFF", "-DZLIB_BUILD_TESTING=OFF"], install=True)
    zlib = next((prefix / "lib").glob("libz*.a"))
    zlib_options = ["-DZLIB_LIBRARY=" + zlib.as_posix(), "-DZLIB_INCLUDE_DIR=" + inc]
    cmake(work / PNG, work, prefix, [*zlib_options, "-DPNG_SHARED=OFF", "-DPNG_TESTS=OFF",
                                     "-DPNG_TOOLS=OFF", "-DPNG_FRAMEWORK=OFF"], install=True)
    png = next((prefix / "lib").glob("*png16*.a"))
    return cmake(src, work, prefix, [*zlib_options, "-DBUILD_SHARED_LIBS=OFF",
                 "-DJPEG_LIBRARY=" + jpeg.as_posix(), "-DJPEG_INCLUDE_DIR=" + inc,
                 "-DPNG_LIBRARY=" + png.as_posix(), "-DPNG_PNG_INCLUDE_DIR=" + inc,
                 "-DCMAKE_DISABLE_FIND_PACKAGE_TIFF=ON", "-DCMAKE_DISABLE_FIND_PACKAGE_GIF=ON",
                 "-DWEBP_BUILD_GIF2WEBP=OFF", "-DWEBP_BUILD_VWEBP=OFF",
                 "-DWEBP_BUILD_ANIM_UTILS=OFF", "-DWEBP_BUILD_EXTRAS=OFF"], TOOLS[product])


def prepare(product, dest, work):
    source_dir = work / "package" / "source"
    source_dir.mkdir(parents=True)
    for name in PROJECTS[product]:
        archive = fetch(name, source_dir)
        # All input archives are pinned upstream tarballs without links.
        with tarfile.open(archive) as tar:
            for member in tar:
                path = Path(member.name)
                if path.is_absolute() or ".." in path.parts or not (member.isdir() or member.isfile()):
                    raise ValueError("Unexpected archive entry: " + member.name)
                tar.extract(member, work)
        for notice in SOURCES[name]["notices"]:
            target = work / "package" / "licenses" / name / notice
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(work / name / notice, target)
    binary_dir = build_tools(product, work)
    packaged_bin = work / "package" / "bin"
    packaged_bin.mkdir()
    for tool in TOOLS[product]:
        filename = tool + (".exe" if WINDOWS else "")
        shutil.copy2(binary_dir / filename, packaged_bin / filename)
    for filename in ["build.py", "checks.py", "sources.json", "README.md", "LICENSE"]:
        shutil.copy2(HERE / filename, source_dir / filename)
    shutil.copyfile(HERE / "README.md", work / "package" / "README.md")
    check_package(product, work / "package", TOOLS[product])
    shutil.copytree(work / "package", dest, dirs_exist_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", choices=PROJECTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-only", action="store_true", help="Test a previously extracted release offline")
    args = parser.parse_args()
    if sys.platform not in {"win32", "darwin"} or platform.machine().lower() not in {"arm64", "aarch64"}:
        parser.error("Use native ARM64 Python on Windows or macOS.")
    dest = args.output.resolve()
    if args.check_only:
        check_package(args.product, dest, TOOLS[args.product])
    else:
        if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
            parser.error("Choose a new or empty output directory.")
        with tempfile.TemporaryDirectory(prefix="media-arm64-") as tmp:
            prepare(args.product, dest, Path(tmp).resolve())
    print(f"{args.product} {platform.system()} ARM64 checks passed")


if __name__ == "__main__":
    main()
