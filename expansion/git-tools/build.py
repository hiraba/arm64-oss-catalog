"""Package and check delta for native Windows ARM64 and Apple Silicon."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tarfile
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
REV = "45e0bfab569bde6fe90c73d0357cd3c91acbe66e"
ARCHIVE = "delta-0.23.0.tar.gz"
SHA256 = "fe034ebd71c48370d90de58f483e475bc0c099ff674bad2d873daf8361e61612"
URL = f"https://codeload.github.com/dandavison/delta/tar.gz/{REV}"
PATCH = b"""diff --git a/example.rs b/example.rs
index 01fb32b..abb84d2 100644
--- a/example.rs
+++ b/example.rs
@@ -1,3 +1,3 @@
 fn main() {
-    println!("old");
+    println!("new");
 }
"""


def checked_hash(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def check(exe):
    windows = os.name == "nt"
    if windows:
        with exe.open("rb") as stream:
            if stream.read(2) != b"MZ":
                raise ValueError("Missing DOS header")
            stream.seek(0x3c)
            stream.seek(struct.unpack("<I", stream.read(4))[0])
            if stream.read(6) != b"PE\0\0\x64\xaa":
                raise ValueError("Expected a native ARM64 PE executable")
    else:
        subprocess.run(["lipo", exe, "-verify_arch", "arm64"], check=True)
        for entry in subprocess.check_output(["otool", "-L", exe], text=True).splitlines()[1:]:
            if not entry.strip().startswith(("/usr/lib/", "/System/Library/")):
                raise ValueError(f"Unexpected runtime dependency: {entry}")
    env = os.environ.copy()
    env.pop("NO_COLOR", None)
    env.update(TERM="xterm-256color", COLORTERM="truecolor")
    with tempfile.TemporaryDirectory() as tmp:
        def run(args, data=b""):
            return subprocess.check_output([exe, *args], input=data, env=env, cwd=tmp).replace(b"\r\n", b"\n")
        if run(["--version"]).strip() != b"delta 0.23.0":
            raise ValueError("Unexpected delta version")
        if b"delta tui" not in run(["tui", "--help"]):
            raise ValueError("Missing TUI command")
        colored = run(["--no-gitconfig", "--paging=never", "--color-only", "--width=80"], PATCH)
        plain = re.sub(rb"\x1b\[[0-?]*[ -/]*[@-~]", b"", colored)
        if b"\x1b[" not in colored or plain != PATCH:
            raise ValueError(f"Color-only diff did not preserve its input: {plain!r}")
    print("PASS: ARM64 executable, delta version, TUI help and colorized Git patch", flush=True)


def unpack_upstream(source_dir, tmp):
    source_dir.mkdir()
    archive = source_dir / ARCHIVE
    bundled = HERE / ARCHIVE
    if bundled.is_file():
        shutil.copy2(bundled, archive)
    else:
        curl = "curl.exe" if os.name == "nt" else "curl"
        subprocess.run([curl, "-fsSL", "--retry", "3", "-o", archive, URL], check=True)
    checked_hash(archive, SHA256)
    with tarfile.open(archive) as package:
        for member in package:
            parts = member.name.split("/")
            if parts[0] != "delta-" + REV or ".." in parts or not (member.isfile() or member.isdir()):
                raise ValueError(f"Unexpected archive member {member.name}")
        package.extractall(tmp)
    return tmp / ("delta-" + REV)


def compile_delta(src, target, build_dir, windows):
    env = os.environ.copy()
    if windows:
        env["CARGO_TARGET_AARCH64_PC_WINDOWS_MSVC_RUSTFLAGS"] = "-C target-feature=+crt-static"
    command = ["cargo", "build", "--release", "--locked", "--target", target, "--target-dir", build_dir,
               "--features", "git2/vendored-libgit2", "--message-format=json-render-diagnostics"]
    crates = set()
    with subprocess.Popen(command, cwd=src, stdout=subprocess.PIPE, text=True, env=env) as proc:
        for line in proc.stdout:
            event = json.loads(line)
            if event["reason"] == "compiler-artifact":
                manifest = Path(event["manifest_path"])
                if manifest.parent != src:
                    crates.add(manifest.parent)
        if proc.wait() != 0:
            raise subprocess.CalledProcessError(proc.returncode, command)
    return crates


def field(block, name):
    match = re.search(rf'^{name} = "([^"]+)"$', block, re.M)
    return match.group(1) if match else ""


def bundle_crates(crates, src, sources, licenses):
    locked = {}
    for block in (src / "Cargo.lock").read_text().split("[[package]]")[1:]:
        if field(block, "checksum"):
            locked[field(block, "name") + "-" + field(block, "version")] = field(block, "checksum")
    (sources / "crates").mkdir()
    (licenses / "crates").mkdir()
    entries = []
    for crate in sorted(crates):
        digest = locked[crate.name]
        filename = crate.name + ".crate"
        archive = crate.parents[2] / "cache" / crate.parent.name / filename
        checked_hash(archive, digest)
        shutil.copyfile(archive, sources / "crates" / filename)
        cargo_toml = (crate / "Cargo.toml").read_text(encoding="utf-8")
        package = cargo_toml.split("[package]", 1)[1].split("\n[", 1)[0]
        entries.append((crate.name, field(package, "license"), digest, filename))
        notices = []
        stems = ("LICENSE", "LICENCE", "COPYING", "COPYRIGHT", "NOTICE", "UNLICENSE", "PATENTS", "AUTHORS")
        for path in sorted(crate.rglob("*")):
            if path.is_file() and (path.name.upper().startswith(stems) or path == crate / field(package, "license-file")):
                notices.extend([str(path.relative_to(crate).as_posix()), path.read_text(encoding="utf-8", errors="replace")])
        if notices:
            (licenses / "crates" / (crate.name + ".txt")).write_text("\n\n".join(notices), encoding="utf-8")
        if crate.name == "bat-0.26.1":
            blob = zlib.decompress((crate / "assets/acknowledgements.bin").read_bytes())
            if struct.unpack("<Q", blob[:8])[0] != len(blob) - 8:
                raise ValueError("Unexpected bat acknowledgements format")
            (licenses / "bat-assets.txt").write_bytes(blob[8:])
    if not (licenses / "bat-assets.txt").is_file():
        raise ValueError("Missing syntax and theme credits")
    with (sources / "crates.tsv").open("w", encoding="utf-8") as index:
        print("Package\tLicense expression\tSHA-256\tFile", file=index)
        for row in entries:
            print(*row, sep="\t", file=index)
    print(f"Bundled {len(entries)} checksum-verified dependency source archives", flush=True)


def build(tmp, out, windows):
    sources = out / "source"
    src = unpack_upstream(sources, tmp)
    target = "aarch64-pc-windows-msvc" if windows else "aarch64-apple-darwin"
    name = "delta.exe" if windows else "delta"
    build_dir = Path(os.environ.get("CARGO_TARGET_DIR", tmp / "build")).resolve()
    crates = compile_delta(src, target, build_dir, windows)
    shutil.copy2(build_dir / target / "release" / name, out / name)
    check(out / name)
    licenses = out / "licenses"
    licenses.mkdir()
    shutil.copyfile(src / "LICENSE", licenses / "delta-LICENSE")
    shutil.copyfile(src / "src/utils/bat/LICENSE", licenses / "delta-bat-LICENSE")
    sysroot = Path(subprocess.check_output(["rustc", "--print", "sysroot"], text=True).strip())
    rustdoc = sysroot / "share/doc/rust"
    rust_notice = rustdoc / "COPYRIGHT-library.html"
    if not rust_notice.exists():
        rust_notice = rustdoc / "COPYRIGHT.html"
    shutil.copyfile(rust_notice, licenses / rust_notice.name)
    shutil.copytree(rustdoc / "licenses", licenses / "rust")
    bundle_crates(crates, src, sources, licenses)
    for recipe in ["build.py", "README.md", "LICENSE"]:
        shutil.copyfile(HERE / recipe, sources / recipe)
    shutil.copyfile(HERE / "README.md", out / "README.md")
    shutil.copyfile(src / "Cargo.lock", sources / "Cargo.lock")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=["delta"])
    parser.add_argument("output", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if platform.system() not in ("Darwin", "Windows") or platform.machine().lower() not in ("arm64", "aarch64"):
        parser.error("Run on Windows ARM64 or Apple Silicon with native Python")
    out = args.output.resolve()
    windows = os.name == "nt"
    if args.check_only:
        check(out / ("delta.exe" if windows else "delta"))
        return
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        parser.error("Output must be a new or empty directory")
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        tmp = Path(work)
        package = tmp / "package"
        package.mkdir()
        build(tmp, package, windows)
        if out.exists():
            out.rmdir()
        package.rename(out)


if __name__ == "__main__":
    main()
