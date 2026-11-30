"""Build one assembler on ARM64, or exercise an already extracted distribution."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

from check import check

HERE = Path(__file__).resolve().parent
RELEASE = "https://github.com/{}/releases/download/{}/{}"
CODELOAD = "https://codeload.github.com/{}/tar.gz/{}"
REVISIONS = {
    "rgbds": "f7b8207322aa9e3714ef0d98d01989f320103026",
    "wla-dx": "887e74809d26d4f58130e62ae525f1c29790b490",
    "sjasmplus": "ccc7c1747cead633fe82ae9a0922254683e5bc90",
}
INPUTS = {
    "rgbds": [
        ("rgbds-source.tar.gz", RELEASE.format("gbdev/rgbds", "v1.0.4", "rgbds-source.tar.gz"),
         "17a92be6ef6b3c15b90ef01808359d981c5399b19d7ba17aa36e676aa0911e04"),
        ("libpng-1.6.58.tar.gz", CODELOAD.format("pnggroup/libpng", "refs/tags/v1.6.58"),
         "a9d4df463d36a6e5f9c29bd6f4967312d17e996c1854f3511f833924eb1993cf"),
        ("zlib-1.3.2.tar.gz", CODELOAD.format("madler/zlib", "refs/tags/v1.3.2"),
         "b99a0b86c0ba9360ec7e78c4f1e43b1cbdf1e6936c8fa0f6835c0cd694a495a1"),
    ],
    "wla-dx": [("wla-dx-10.8.tar.gz", CODELOAD.format("vhelin/wla-dx", REVISIONS["wla-dx"]),
                "1785801fafcd8f22d74e5f4e5a9ab4a60d29cc588bb9859e139b07b2815a1f73")],
    "sjasmplus": [
        ("sjasmplus_1.24.1+dfsg.orig.tar.xz", RELEASE.format("z00m128/sjasmplus", "v1.24.1", "sjasmplus_1.24.1%2Bdfsg.orig.tar.xz"),
         "3f8d40eef30cfaa5ac8490f5818d49669e52894a004aa7f9060651b9c2573406"),
        ("sjasmplus-lua.tar", None, "3cc8f3c0b08c73b548e6ddc8e6e31d611a2fafe32ed733f42983340296317c02"),
    ],
}


def run(*command):
    subprocess.run([str(arg) for arg in command], check=True)


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path}")


def download(url, path):
    run("curl", "--fail", "--location", "--silent", "--show-error", "--retry", "3", "--output", path, url)


def fetch_lua(path, work):
    # The DFSG release omits bundled Lua. Fetch only Lua from the full release
    # into the package, keeping the optional Spectrum ROM tests out of the sources.
    full = work / "sjasmplus-1.24.1-src.tar.xz"
    download(RELEASE.format("z00m128/sjasmplus", "v1.24.1", full.name), full)
    verify(full, "d7788d5cfc53170813c0639c68951cba73348209d36ca993e3a6f38be61d356d")
    with tarfile.open(full) as upstream, tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as lua:
        for entry in sorted(upstream.getmembers(), key=lambda m: m.name):
            if entry.isfile() and entry.name.startswith("sjasmplus-1.24.1/lua5.5/"):
                item = tarfile.TarInfo(entry.name.split("/", 1)[1])
                item.size = entry.size
                lua.addfile(item, upstream.extractfile(entry))


def unpack(path, root):
    # The trusted, hash-checked archives contain Unix-only symlinked test files.
    # Only ordinary source files are required by the native build on either OS.
    root.mkdir()
    with tarfile.open(path) as art:
        for item in art:
            if not item.isfile():
                continue
            rel = Path(item.name)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError(item.name)
            file = root / rel
            file.parent.mkdir(parents=True, exist_ok=True)
            with art.extractfile(item) as src, file.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            file.chmod(item.mode & 0o777)
    top, = root.iterdir()
    return top


def build(name, package, work):
    source = package / "source"
    source.mkdir(parents=True)
    roots = []
    for index, (filename, url, digest) in enumerate(INPUTS[name]):
        archive = source / filename
        supplied = HERE.parent / "source" / filename
        if supplied.is_file():
            shutil.copyfile(supplied, archive)
        elif url:
            download(url, archive)
        else:
            fetch_lua(archive, work)
        verify(archive, digest)
        roots.append(unpack(archive, work / str(index)))
    src = roots[0]
    build_dir = work / "build"
    dest = package / "bin"
    dest.mkdir()
    notices = package / "licenses"
    notices.mkdir()
    opts = ["-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_C_COMPILER=clang", "-DCMAKE_CXX_COMPILER=clang++"]
    if sys.platform == "darwin":
        opts.append("-DCMAKE_OSX_ARCHITECTURES=arm64")
    if os.name == "nt":
        opts.append("-DCMAKE_EXE_LINKER_FLAGS=-static")
    if name == "sjasmplus":
        shutil.copytree(roots[1], src / "lua5.5")
        for orig, new in [("LICENSE.md", "SjASMPlus.md"), ("crc32c/crc32c.cpp", "CRC32C.cpp"),
                          ("lua5.5/lua.h", "Lua.h"), ("LuaBridge/Manual.html", "LuaBridge.html")]:
            shutil.copyfile(src / orig, notices / new)
    else:
        shutil.copyfile(src / "LICENSE", notices / f"{name}.txt")
    if name == "rgbds":
        # RGBDS already defines the static ZLIB::ZLIB target and its header paths.
        # A second FindZLIB would mix the system version and our bundled library.
        png_config = roots[1] / "CMakeLists.txt"
        text = png_config.read_text()
        assert text.count("find_package(ZLIB REQUIRED)") == 1
        png_config.write_text(text.replace("find_package(ZLIB REQUIRED)",
                                           "if(NOT TARGET ZLIB::ZLIB)\n  find_package(ZLIB REQUIRED)\nendif()"))
        opts += [f"-DFETCHCONTENT_SOURCE_DIR_PNG={roots[1].as_posix()}",
                 f"-DFETCHCONTENT_SOURCE_DIR_ZLIB={roots[2].as_posix()}",
                 "-DFETCHCONTENT_TRY_FIND_PACKAGE_MODE=NEVER", "-DBUILD_TESTING=OFF", "-DRGBDS_VERSION_STRING=v1.0.4"]
        if sys.platform == "darwin":
            bison = Path(subprocess.check_output(["brew", "--prefix", "bison"], text=True).strip()) / "bin/bison"
            opts.append(f"-DBISON_EXECUTABLE={bison}")
        shutil.copyfile(roots[1] / "LICENSE", notices / "libpng.txt")
        shutil.copyfile(roots[2] / "LICENSE", notices / "zlib.txt")
    if name == "wla-dx":
        opts += ["-DGEN_DOC=OFF", "-DCMAKE_POLICY_VERSION_MINIMUM=3.5"]
    run("cmake", "-S", src, "-B", build_dir, "-G", "Ninja", *opts)
    run("cmake", "--build", build_dir, "--parallel", os.environ.get("CMAKE_BUILD_PARALLEL_LEVEL", "4"))
    suffix = ".exe" if os.name == "nt" else ""
    if name == "rgbds":
        tools = [src / (tool + suffix) for tool in ["rgbasm", "rgblink", "rgbfix", "rgbgfx"]]
    elif name == "wla-dx":
        tools = sorted((build_dir / "binaries").glob("wla-*" + suffix))
        if len(tools) != 20:
            raise RuntimeError(f"Expected 20 CPU assemblers, built {len(tools)}")
        tools += [build_dir / "binaries" / (tool + suffix) for tool in ["wlalink", "wlab"]]
    else:
        tools = [build_dir / ("sjasmplus" + suffix)]
    if os.name == "nt":
        clang = Path(shutil.which("clang")).resolve()
        licenses = clang.parent.parent / "share" / "licenses"
        for component in ("crt", "headers", "libc++", "libunwind", "compiler-rt", "llvm"):
            if (licenses / component).is_dir():
                shutil.copytree(licenses / component, notices / "toolchain" / component)
    for binary in tools:
        shutil.copy2(binary, dest / binary.name)
    recipe = package / "rebuild"
    recipe.mkdir()
    for file in ("build.py", "check.py", "README.md", "LICENSE"):
        shutil.copyfile(HERE / file, recipe / file)
    shutil.copyfile(HERE / "README.md", package / "README.md")
    (package / "SOURCE_COMMIT").write_text(REVISIONS[name] + "\n")
    (source / "SHA256SUMS").write_text("".join(f"{d}  {f}\n" for f, _, d in INPUTS[name]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=INPUTS)
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    output = args.output.resolve()
    if args.check_only:
        check(args.project, output)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error("output must be an empty or new directory")
    with tempfile.TemporaryDirectory(dir=output.parent) as stage, tempfile.TemporaryDirectory() as temp:
        ready = Path(stage) / "package"
        build(args.project, ready, Path(temp))
        check(args.project, ready)
        if output.exists():
            output.rmdir()
        ready.rename(output)


if __name__ == "__main__":
    main()
