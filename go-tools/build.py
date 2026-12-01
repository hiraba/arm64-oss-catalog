"""Build one native package from the catalog's pinned upstream revision."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
GO = "go1.27.4"


def output(*args, **kwargs):
    return subprocess.check_output(args, text=True, encoding="utf-8", **kwargs).strip()


def dependencies(archive, modules, source, env):
    """Include the authenticated Go module ZIPs for dependencies linked into the binary."""
    index = []
    pending = []
    for mod in modules:
        actual = mod.get("Replace", mod)
        if not actual.get("Version"):
            location = (source / actual["Path"]).resolve()
            if not location.is_relative_to(source):
                raise ValueError(f"External local replacement: {location}")
            continue
        pending.append(actual)
    for start in range(0, len(pending), 16):
        batch = pending[start:start + 16]
        names = [m["Path"] + "@" + m["Version"] for m in batch]
        raw = output("go", "mod", "download", "-json", *names, cwd=source, env=env)
        for mod in batch:
            data, end = json.JSONDecoder().raw_decode(raw)
            raw = raw[end:].lstrip()
            if (data["Path"], data["Version"], data["Sum"]) != (mod["Path"], mod["Version"], mod["Sum"]):
                raise ValueError(f"Dependency digest mismatch: {mod['Path']}")
            member = f"source/modules/{len(index):03}.zip"
            archive.write(data["Zip"], member, compress_type=zipfile.ZIP_STORED)
            index.append(dict(mod, archive=member))
    archive.writestr("source/modules.json", json.dumps(index, indent=2) + "\n")


def build(project, destination, work, recipe=HERE):
    target = {"Windows": "windows", "Darwin": "darwin"}[platform.system()]
    if platform.machine().lower() not in {"arm64", "aarch64"}:
        raise RuntimeError("Use an ARM64 host")
    label = "macos" if target == "darwin" else target
    env = dict(os.environ, CGO_ENABLED="0", GOOS=target, GOARCH="arm64",
               GOTOOLCHAIN="local", GIT_LFS_SKIP_SMUDGE="1", GOWORK="off")
    if output("go", "env", "GOVERSION", env=env) != GO:
        raise RuntimeError(f"Install {GO}")
    if project.get("cgo"):
        env["CGO_ENABLED"] = "1"
        if target == "windows":
            env.setdefault("CC", "aarch64-w64-mingw32-clang")
    source = work / "upstream"
    legacy = project.get("gopath_module")
    if legacy:
        env.update(GOPATH=str(work / "gopath"), GO111MODULE="off")
        source = work / "gopath" / "src" / legacy
        source.parent.mkdir(parents=True)
    subprocess.run(["git", "-c", "core.longpaths=true", "-c", "core.autocrlf=false", "clone",
                    "--quiet", "--depth=1", "--branch", project["tag"],
                    "https://github.com/" + project["repository"] + ".git", source], check=True, env=env)
    if output("git", "rev-parse", "HEAD", cwd=source) != project["commit"]:
        raise ValueError("Upstream tag commit changed")
    patch = recipe / "patches" / (project["id"] + ".patch")
    if patch.exists():
        subprocess.run(["git", "apply", "--ignore-space-change", patch], cwd=source, check=True)
    overlay = None
    if target == "darwin" and project.get("darwin_unix_module"):
        # The bundled pre-module x/sys uses Darwin trampolines removed by modern Go.
        module = project["darwin_unix_module"]
        download_env = dict(env, GO111MODULE="on")
        overlay = json.loads(output("go", "mod", "download", "-json", module["path"] + "@" + module["version"],
                                    cwd=work, env=download_env))
        if overlay["Sum"] != module["sum"]:
            raise ValueError("Darwin system-call module checksum mismatch")
        unix = source / "vendor/golang.org/x/sys/unix"
        shutil.rmtree(unix)
        shutil.copytree(Path(overlay["Dir"]) / "unix", unix)
    exe = work / (project["id"] + (".exe" if target == "windows" else ""))
    flags = "-s -w" + "".join(f" -X '{symbol}'" for symbol in project["symbols"])
    args = ["go", "build", "-mod=readonly", "-trimpath", "-ldflags", flags, "-o", str(exe)]
    if project["id"] in {"freeze", "vhs"}:
        # Their Git LFS assets are documentation and test images.
        args.append("-buildvcs=false")
    if legacy:
        args.remove("-mod=readonly")
    if project.get("tags"):
        args.extend(["-tags", ",".join(project["tags"])])
    if project.get("native_tests"):
        subprocess.run(["go", "test", "-mod=readonly", "-run", project["native_tests"]["pattern"],
                        project["native_tests"]["package"]], cwd=source, check=True, env=env)
    subprocess.run(args + [project["package"]], cwd=source, check=True, env=env)
    info = json.loads(output("go", "version", "-m", "-json", exe, env=env))
    settings = {s["Key"]: s["Value"] for s in info["Settings"]}
    if (settings["GOOS"], settings["GOARCH"], info["GoVersion"]) != (target, "arm64", GO):
        raise RuntimeError("Unexpected binary build metadata")
    sources = work / "upstream.tar.gz"
    subprocess.run(["git", "archive", "--format=tar.gz", "-o", sources, "HEAD"], cwd=source, check=True)
    name = f"{project['id']}-{label}-arm64.zip"
    with zipfile.ZipFile(work / name, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
        archive.write(exe, exe.name)
        if overlay:
            archive.write(overlay["Zip"], "source/darwin-x-sys.zip", compress_type=zipfile.ZIP_STORED)
        archive.write(sources, "source/upstream.tar.gz", compress_type=zipfile.ZIP_STORED)
        for path in source.iterdir():
            if path.is_file() and path.name.lower().startswith(("license", "licence", "copying", "notice", "authors", "copyright")):
                archive.write(path, "licenses/" + path.name)
        archive.write(Path(output("go", "env", "GOROOT", env=env)) / "LICENSE", "licenses/Go-LICENSE")
        archive.write(Path(__file__), "recipe/build.py")
        for filename in ("check.py", "projects.json", "README.md"):
            archive.write(recipe / filename, "recipe/" + filename)
        notices = recipe / "notices" / project["id"]
        if notices.is_dir():
            for notice in sorted(notices.iterdir()):
                archive.write(notice, "licenses/" + notice.name)
                archive.write(notice, "recipe/notices/" + project["id"] + "/" + notice.name)
        if patch.exists():
            archive.write(patch, "recipe/patches/" + patch.name)
        archive.writestr("build-info.json", json.dumps(info, indent=2) + "\n")
        dependencies(archive, info.get("Deps", []), source, env)
    destination.mkdir(parents=True, exist_ok=True)
    shutil.move(str(work / name), str(destination / name))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("destination", type=Path)
    parser.add_argument("--catalog", type=Path, default=HERE, help="directory containing projects.json and check.py")
    args = parser.parse_args()
    recipe = args.catalog.resolve()
    catalog = {p["id"]: p for p in json.loads((recipe / "projects.json").read_text("utf-8"))}
    with tempfile.TemporaryDirectory() as temp:
        build(catalog[args.project], args.destination.resolve(), Path(temp).resolve(), recipe)
