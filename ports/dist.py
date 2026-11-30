"""Assemble downloads from tested builds, pinned sources and third-party notices."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = {"ww2ogg": "0.24", "guetzli": "1.0.1", "maxcso": "1.13.0",
            "xlsxio": "0.2.37", "binjgb": "0.1.11", "wabt": "1.0.42",
            "rfxgen": "5.0", "vgmstream": "r2168", "xsv": "0.13.0"}
BREW = {"guetzli": "libpng", "maxcso": "libuv lz4 libdeflate", "xlsxio": "libzip",
        "binjgb": "sdl2", "wabt": "openssl@3"}


def git(repository, *args):
    return subprocess.check_output(["git", "-C", repository, *args], text=True).strip()


def export(repository, dest):
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryFile() as archive:
        subprocess.run(["git", "-C", repository, "archive", "HEAD"], stdout=archive, check=True)
        archive.seek(0)
        subprocess.run(["tar", "-xf", "-", "-C", dest], stdin=archive, check=True)


def is_notice(path):
    return path.is_file() and path.name.lower().startswith(("license", "licence", "copying", "copyright", "notice", "unlicense"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="catalog submodule path")
    for arg in ("mac", "windows", "output"):
        parser.add_argument(arg, type=Path)
    parser.add_argument("--raylib", type=Path)
    parser.add_argument("--cargo-vendor", type=Path)
    options = parser.parse_args()
    project = ROOT / options.project
    name = project.name
    stem = f"{name}-{VERSIONS[name]}"
    revision = git(project, "rev-parse", "HEAD")
    options.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        source = work / (stem + "-source")
        export(project, source / "upstream")
        for sub in {"binjgb": ["third_party/imgui"], "wabt": ["third_party/picosha2", "third_party/wasm-c-api"]}.get(name, []):
            export(project / sub, source / "upstream" / sub)
        if name == "rfxgen":
            if git(options.raylib, "rev-parse", "HEAD") != "c1ab645ca298a2801097931d1079b10ff7eb9df8":
                raise ValueError("Unexpected raylib version")
            export(options.raylib, source / "raylib")
        if name == "xsv":
            if not (options.cargo_vendor / "winapi" / "Cargo.toml").is_file():
                raise ValueError("Missing Windows ARM64 dependencies from cargo vendor")
            shutil.copytree(options.cargo_vendor, source / "vendor")
        shutil.copytree(ROOT / "ports", source / "ports")
        (source / "SOURCE_COMMIT").write_text(revision + "\n")
        suffix = "-source.tar.gz"
        with tarfile.open(options.output / (stem + suffix), "w:gz", compresslevel=5) as archive:
            archive.add(source, arcname=source.name)
        for platform, built in [("macos", options.mac), ("windows", options.windows)]:
            if (built / "SOURCE_COMMIT").read_text().strip() != revision:
                raise ValueError(f"Source mismatch in {built}")
            package = work / f"{stem}-{platform}-arm64"
            shutil.copytree(built, package)
            for path in source.rglob("*"):
                if is_notice(path) and path.relative_to(source).parts[0] != "ports":
                    target = package / "licenses" / path.relative_to(source)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, target)
            if name == "xlsxio":
                # Distribute the CLI. The development package can be installed to the user's chosen prefix.
                for directory in ("include", "lib", "cmake"):
                    shutil.rmtree(package / directory, ignore_errors=True)
            text = f"{name} {VERSIONS[name]} ({platform} ARM64)\nUpstream: {git(project, 'remote', 'get-url', 'origin')}\nRevision: {revision}\n"
            text += f"Corresponding sources / 対応ソース: {stem}{suffix}\n"
            if platform == "macos" and name in BREW:
                text += f"Install runtime libraries / 実行時ライブラリの導入:\n  brew install {BREW[name]}\n"
            (package / "BUILD-INFO.txt").write_text(text)
            if platform == "windows":
                with zipfile.ZipFile(options.output / (package.name + ".zip"), "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    for path in sorted(package.rglob("*")):
                        if path.is_file():
                            archive.write(path, path.relative_to(work))
            else:
                with tarfile.open(options.output / (package.name + ".tar.gz"), "w:gz") as archive:
                    archive.add(package, arcname=package.name)


if __name__ == "__main__":
    main()
