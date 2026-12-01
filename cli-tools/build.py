"""Produce a source-inclusive ZIP on Windows ARM64 using Python 3.11+ and Rust MSVC."""
import argparse
import hashlib
import json
import os
import platform
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib
import zipfile

HERE = Path(__file__).resolve().parent
PROJECTS = {p["id"]: p for p in json.loads((HERE / "projects.json").read_text())}
TARGET = "aarch64-pc-windows-msvc"


def run(*args, **kwargs):
    return subprocess.check_output(args, **kwargs)


def build(name, out):
    project = PROJECTS[name]
    if os.name != "nt" or platform.machine().lower() not in {"arm64", "aarch64"}:
        raise RuntimeError("Use a native Windows ARM64 build host")
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as temporary, tempfile.TemporaryDirectory(dir=out) as staging:
        root = Path(temporary)
        src = root / "src"
        run("git", "-c", "core.longpaths=true", "clone", "--quiet", "--depth=1", "--branch",
            project["tag"], "https://github.com/" + project["repository"], src)
        if run("git", "rev-parse", "HEAD", cwd=src).decode().strip() != project["commit"]:
            raise ValueError("Upstream tag differs from pinned commit")
        target_dir = root / "target"
        flags = ["--features", "native-tls"] if name == "xh" else []
        command = ["cargo", "build", "--locked", "--release", "--target", TARGET, "--bin", name, *flags]
        env = dict(os.environ, CARGO_TARGET_DIR=str(target_dir),
                   CARGO_TARGET_AARCH64_PC_WINDOWS_MSVC_RUSTFLAGS="-C target-feature=+crt-static")
        with subprocess.Popen([*command, "--message-format=json-render-diagnostics"], cwd=src,
                              env=env, stdout=subprocess.PIPE, encoding="utf-8") as proc:
            crates = set()
            for line in proc.stdout:
                msg = json.loads(line)
                if msg["reason"] == "compiler-artifact":
                    location = Path(msg["manifest_path"]).parent
                    if not location.is_relative_to(src):
                        crates.add(location)
            if proc.wait():
                raise RuntimeError("cargo build failed")
        exe = target_dir / TARGET / "release" / (name + ".exe")
        upstream = root / "upstream.tar.gz"
        run("git", "archive", "--format=tar.gz", "--output", upstream, "HEAD", cwd=src)
        locked = {f"{p['name']}-{p['version']}": p["checksum"]
                  for p in tomllib.loads((src / "Cargo.lock").read_text(encoding="utf-8"))["package"]
                  if "checksum" in p}
        package = Path(staging) / f"{name}-windows-arm64.zip"
        with zipfile.ZipFile(package, "w", zipfile.ZIP_DEFLATED, compresslevel=6, strict_timestamps=False) as z:
            z.write(exe, exe.name)
            z.write(upstream, "source/upstream.tar.gz", zipfile.ZIP_STORED)
            for p in src.glob("LICENSE*"):
                if p.is_file():
                    z.write(p, "licenses/" + p.name)
            for fname in ("build.py", "check.py", "projects.json"):
                z.write(HERE / fname, "recipe/" + fname)
            dependencies = []
            for crate in sorted(crates):
                filename = crate.name + ".crate"
                cached = crate.parents[2] / "cache" / crate.parent.name / filename
                if hashlib.sha256(cached.read_bytes()).hexdigest() != locked[crate.name]:
                    raise ValueError(f"Source checksum mismatch for {filename}")
                z.write(cached, "source/crates/" + filename, zipfile.ZIP_STORED)
                meta = tomllib.loads((crate / "Cargo.toml").read_text(encoding="utf-8"))["package"]
                dependencies.append({"name": meta["name"], "version": meta["version"],
                                     "license": meta.get("license") or meta.get("license-file"),
                                     "source": "source/crates/" + filename, "sha256": locked[crate.name]})
                for notice in sorted(crate.iterdir()):
                    if notice.is_file() and notice.name.upper().startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE", "COPYRIGHT", "UNLICENSE")):
                        z.write(notice, f"licenses/crates/{crate.name}/{notice.name}")
            z.writestr("licenses/dependencies.json", json.dumps(dependencies, indent=2) + "\n")
            info = run("rustc", "-vV").decode().strip() + "\n" + run("cargo", "-V").decode().strip()
            z.writestr("BUILD.txt", info + "\n" + " ".join(command) + "\n")
            z.writestr("README.md", f"""# {name} {project['tag']} for Windows ARM64

Extract the ZIP and run `./{name}.exe --help` in PowerShell. This community build uses
https://github.com/{project['repository']}/tree/{project['commit']} and the locked dependencies.
Run `python recipe/check.py {name} .` to exercise the executable on Windows ARM64.
For a new build, install the Rust MSVC toolchain, Visual Studio ARM64 C++ build tools,
CMake, Git and Python 3.11+, and run `python recipe/build.py {name} dist` with network access.
See BUILD.txt for compiler details. Upstream source and the source packages of the
compiled dependencies (including their notices) are in source/. Upstream license: {project['license']}.

## 日本語

ZIPを展開し、PowerShellで `./{name}.exe --help` を実行してください。固定コミットから作成した
コミュニティ版です。上記のcheck.pyで動作を検証できます。再ビルドには上記の開発環境と
ネット接続を用意し、build.pyを実行してください。元のソースと、使用した依存ライブラリの
ソース・著作権表示をsource/に、上流のライセンスをlicenses/に収録しています。
""")
        package.replace(out / package.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROJECTS)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.project, args.output.resolve())
