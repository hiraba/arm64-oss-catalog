#!/usr/bin/env python3
"""Capture the Windows ARM64 native builder's inputs and complete its release evidence."""
import argparse
import concurrent.futures
import json
import ntpath
from pathlib import Path, PureWindowsPath
import re
import runpy
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
pack = runpy.run_path(str(HERE / "package-native.py"))
digest, put, require = (pack[n] for n in ("digest", "put", "require"))


def local_layout(plan):
    paths = {}
    for unit in plan["install-plan"]:
        src = unit.get("pkg-src", {})
        if src.get("type") == "local":
            pkg = unit["pkg-name"] + "-" + unit["pkg-version"]
            path = PureWindowsPath(ntpath.normpath(src["path"]))
            require(pkg not in paths or paths[pkg] == path, f"Conflicting local directories for {pkg}")
            paths[pkg] = path
    work = paths["pandoc-3.14"].parent
    layout = {pkg: Path(*p.relative_to(work).parts) for pkg, p in paths.items()}
    require(all(p.parts and not p.is_absolute() and ".." not in p.parts for p in layout.values()),
            "Local package directory outside the builder work tree")
    require(layout["pandoc-3.14"].parts == ("src",), "Unexpected Pandoc native source root")
    return layout


def copy_project(source, target):
    def ignored(directory, names):
        if Path(directory) == source:
            return {".git", "dist-newstyle"} & set(names)
        return {".git"} & set(names)
    # Windows Git checkouts may contain byte-for-byte link stubs; retain the files
    # used by this builder. Resolve filesystem symlinks within each project.
    def regular_file(original, dest):
        require(Path(original).resolve().is_relative_to(source.resolve()), f"Source link escapes its project: {original}")
        return shutil.copy2(original, dest)
    shutil.copytree(source, target, ignore=ignored, copy_function=regular_file)


def final_link_log(raw_log, out):
    """Select the actual pandoc map invocation, then retain only its Loaded records."""
    active, found = False, False
    with raw_log.open(encoding="utf-8-sig", errors="replace") as src, out.open("w", encoding="utf-8") as dst:
        for line in src:
            if "lld-link" in line.casefold() and "-lldmap:" in line.casefold():
                active = "pandoc-link.map" in line.casefold()
            if active and re.search(r"(?:ld\.lld|lld-link)(?:\.exe)?: Loaded ", line, re.I):
                dst.write(line)
                found = True
    return found


def capture(work, output, builder, evidence, log):
    require(not evidence.exists(), f"Use a new capture destination: {evidence}")
    plan_file, plan = pack["plan_at"](output)
    # Use the final target plan in a successful build, retaining the earlier dry-run plan for diagnosis.
    if (output / "pandoc.exe").is_file():
        plan_file, plan = pack["plan_at"](work / "src")
    evidence.mkdir(parents=True)
    put(plan_file, evidence / "plan.json")
    source = evidence / "source"
    layout = local_layout(plan)
    roots = sorted({p.parts[0] for p in layout.values()})
    for name in roots:
        print(f"Capturing local source {name}", flush=True)
        copy_project(work / name, source / "local" / name)
    upstream = work / "pandoc.tar.gz"
    require(digest(upstream) == pack["UPSTREAM"], "Unexpected original Pandoc source archive")
    put(upstream, source / "pandoc-3.14.tar.gz")
    put(HERE / "offline-native-rebuild.py", source / "offline-native-rebuild.py")
    for name in ("hsc2hs.tar.gz", "patches.tar.gz"):
        put(work / name, source / "build" / name)
    copy_project(builder, source / "build/native-builder")
    put(HERE / "capture-native.py", source / "build/capture-native.py")
    layout = {pkg: "local/" + path.as_posix() for pkg, path in layout.items()}
    local_roots = {pkg: "/".join(p.split("/")[:2]) for pkg, p in layout.items()}
    catalog = {
        "compiler-id": plan["compiler-id"], "cabal-version": plan["cabal-version"],
        "native-cabal-options": recorded_options(log),
        "offline-rebuild": "offline-native-rebuild.py", "local": layout, "local-roots": local_roots,
        "local-notices": {}, "components": [], "tree-sha256": {}, "build-files": {},
        "plan-sha256": digest(plan_file),
    }
    package_flags = {}
    for u in plan["install-plan"]:
        if "flags" in u:
            name = u["pkg-name"]
            require(name not in package_flags or package_flags[name] == u["flags"], f"Conflicting flags for {name}")
            package_flags[name] = u["flags"]
    catalog["native-package-flags"] = package_flags
    for root in sorted(set(local_roots.values())):
        catalog["tree-sha256"][root] = pack["tree_digest"](source / root)
    for pkg, path in layout.items():
        if path.startswith("local/src/"):
            catalog["local-notices"][pkg] = ["local/src/COPYING.md", "local/src/COPYRIGHT", "local/src/AUTHORS.md"]
    files = [f for f in (source / "build").rglob("*") if f.is_file()] + [source / "offline-native-rebuild.py"]
    catalog["build-files"] = {p.relative_to(source).as_posix(): digest(p) for p in sorted(files)}
    if (output / "pandoc.exe").is_file():
        exe = output / "pandoc.exe"
        put(exe, evidence / "app/pandoc.exe")
        catalog["exe-sha256"] = digest(exe)
        if (source / pack["MANIFEST_TOOL"]).is_file() or (output / "post-link.json").exists():
            unit = next(u for u in plan["install-plan"] if u.get("component-name") == "exe:pandoc"
                        and u["pkg-name"] == "pandoc-cli")
            linked = Path(unit["bin-file"])
            pack["save_post_link"](source, catalog, output / "post-link.json", digest(linked),
                                   exe, pack["linked_sections"](linked), pack["coff_tables"](linked))
        mapfile = output / "pandoc-link.map"
        put(mapfile, evidence / mapfile.name)
        catalog["link-map-sha256"] = digest(mapfile)
        with tempfile.TemporaryDirectory() as td:
            only_link = Path(td) / "link.log"
            have_log = log is not None and final_link_log(log, only_link)
            pack["collect_link"](evidence, only_link if have_log else None)
        catalog["link-inputs-sha256"] = digest(evidence / "pandoc-link-inputs.json")
        capture_dlls(work, exe, evidence, catalog)
    (source / "materials.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    print(f"Captured {len(layout)} local packages across {len(roots)} source trees", flush=True)


def recorded_options(log):
    # Match the producer’s Cabal command, not configure output for a dependency.
    with log.open(encoding="utf-8-sig", errors="replace") as src:
        for line in src:
            if line.startswith("+ ") and "build --dry-run " in line and line.strip().endswith("pandoc-cli:exe:pandoc"):
                opts = line.split("build --dry-run ", 1)[1].split()
                return [o for o in opts[:-1] if not o.startswith("--with-compiler=")]
    raise ValueError(f"The original pandoc-cli dry-run options are missing from {log}")


def capture_dlls(work, exe, evidence, catalog):
    dirs = [exe.parent, work / "ghc/bin", work / "ghc/mingw/bin",
            work / "ghc/mingw/aarch64-w64-mingw32/bin"]
    # Only inspect candidate directories if the PE imports a private module; some toolchain
    # utilities share names between folders but those executables are never distributed.
    sys_name = lambda n: n in pack["SYSTEM"] or n.startswith(("api-ms-win-", "ext-ms-win-"))
    private = {}
    pending = [(exe, False)]
    while pending:
        binary, dll = pending.pop()
        for name in pack["imports"](binary, dll):
            if name in private or sys_name(name):
                continue
            candidates = [directory / name for directory in dirs if (directory / name).is_file()]
            require(candidates, f"Missing runtime DLL from the native builder: {name}")
            path = candidates[0]
            require(all(digest(p) == digest(path) for p in candidates), f"Conflicting runtime DLL copies: {name}")
            put(path, evidence / "runtime" / name)
            private[name] = path
            pending.append((path, True))
    catalog["native-dlls"] = {name: digest(path) for name, path in sorted(private.items())}


def ensure_tarballs(plan, cache):
    packages, _, _ = pack["sources"](plan)
    def get(pkg):
        name, version, expected, _ = packages[pkg]
        path = cache / name / version / (pkg + ".tar.gz")
        if path.is_file() and digest(path) == expected:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as td:
            temp = Path(td) / "source.tar.gz"
            url = f"https://hackage-content.haskell.org/package/{pkg}/{pkg}.tar.gz"
            subprocess.run(["curl", "-fLsS", "--retry", "3", "-o", temp, url], check=True)
            require(digest(temp) == expected, f"Downloaded archive differs from plan: {pkg}")
            temp.replace(path)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(get, packages))


def complete(work, evidence):
    _, plan = pack["plan_at"](evidence)
    cache = work / "store/packages/hackage.haskell.org"
    ensure_tarballs(plan, cache)
    pack["collect"](evidence, cache)
    dbs = list((work / "ghc/lib").rglob("rts-1.0.3.conf"))
    require(len(dbs) == 1, "Expected one original native GHC package database")
    pack["collect_ghc"](evidence, work / "release-source-cache", dbs[0].parent, True)
    catalog_path = evidence / "source/materials.json"
    catalog = json.loads(catalog_path.read_bytes())
    # Bundled LLVM-MinGW runtime DLLs, if used, share the fixed runtime archives.
    dll_to_sources = {"libc++.dll": "libcxx", "libunwind.dll": "libunwind", "libc++abi.dll": "libcxxabi",
                      "libwinpthread-1.dll": "mingw-w64"}
    selection = json.loads((evidence / "source/ghc/selection.json").read_bytes())
    require("exe-sha256" in catalog, "Capture contains no successful Pandoc executable")
    catalog["components"] = [c for c in catalog["components"] if not set(c["provides"]).intersection(catalog["native-dlls"])]
    for name in catalog["native-dlls"]:
        require(name in dll_to_sources, f"Supply matching source and notices for private DLL {name}")
        key = "runtime-source-" + dll_to_sources[name]
        comp = next(c for c in selection["components"] if key in c["provides"])
        catalog["components"].append(dict(comp, provides=[name]))
    catalog_path.write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    pack["inspect"](evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    stage = sub.add_parser("capture")
    for name in ("work", "output", "builder", "evidence"):
        stage.add_argument(name, type=Path)
    stage.add_argument("--log", type=Path, required=True)
    finish = sub.add_parser("complete")
    for name in ("work", "evidence"):
        finish.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.action == "capture":
        capture(args.work.resolve(), args.output.resolve(), args.builder.resolve(), args.evidence.resolve(), args.log)
    else:
        complete(args.work.resolve(), args.evidence.resolve())


if __name__ == "__main__":
    main()
