#!/usr/bin/env python3
"""Collect source inputs or verify and package native Pandoc 3.14 on Windows ARM64."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
UPSTREAM = "7af064b201d137217032419806a8953afaa946dbee87db9d6f15b2ef0773ea0b"
SYSTEM = {name + ".dll" for name in """advapi32 bcrypt bcryptprimitives cabinet cfgmgr32 comctl32 comdlg32
crypt32 cryptbase dbghelp dnsapi dwmapi gdi32 gdi32full imm32 iphlpapi kernel32
kernelbase mpr msimg32 opengl32 msvcrt mswsock ncrypt netapi32 normaliz ntdll ole32
oleaut32 powrprof psapi rpcrt4 secur32 setupapi shell32 shlwapi user32 userenv
ucrtbase version winhttp wininet winmm winscard winspool wintrust ws2_32 wsock32 wtsapi32""".split()} | {"winspool.drv"}
NOTICE = ("license", "licence", "copying", "copyright", "notice", "patents", "authors")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(file):
    h = hashlib.sha256()
    with file.open("rb") as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(data)
    return h.hexdigest()


def tree_digest(directory):
    """Hash ordinary file paths and contents; an internal symlink hashes as its packaged contents."""
    directory = directory.resolve(strict=True)
    require(directory.is_dir(), f"Expected a source directory: {directory}")
    h = hashlib.sha256()
    for path in sorted(directory.rglob("*"), key=lambda p: p.relative_to(directory).as_posix()):
        if not path.is_file():
            continue
        require(path.resolve().is_relative_to(directory), f"Source symlink escapes its tree: {path}")
        h.update(path.relative_to(directory).as_posix().encode("utf-8") + b"\0" + bytes.fromhex(digest(path)))
    return h.hexdigest()


def rel(name):
    p = PurePosixPath(name)
    require(p.parts and not p.is_absolute() and ".." not in p.parts and ":" not in name
            and "\\" not in name and "\x00" not in name, f"Unexpected path {name!r}")
    return Path(*p.parts)


def locate(root, filenames):
    for name in filenames:
        if (root / name).is_file():
            return root / name
    raise ValueError("Missing " + " or ".join(filenames))


def plan_at(root):
    path = locate(root, ["plan.json", "build-plan.json", "dist-newstyle/cache/plan.json"])
    plan = json.loads(path.read_bytes())
    require(plan.get("arch") in ("aarch64", "arm64") and plan.get("os") == "windows",
            "Expected a Windows ARM64 Cabal plan")
    units = plan["install-plan"]
    require(any(u.get("component-name") == "exe:pandoc" and u.get("pkg-name") == "pandoc-cli"
                and u.get("pkg-version") == "3.14" for u in units), "Missing pandoc-cli-3.14:exe:pandoc target")
    return path, plan


def sources(plan):
    repo, local, boot = {}, {}, set()
    for u in plan["install-plan"]:
        name, ver = u["pkg-name"], u["pkg-version"]
        require(re.fullmatch(r"[\w-]+", name, re.ASCII) and re.fullmatch(r"[0-9.]+", ver),
                "Unexpected Cabal package name or version")
        pkg = f"{name}-{ver}"
        src = u.get("pkg-src", {})
        if u["type"] == "pre-existing":
            boot.add(pkg)
        elif src.get("type") == "local":
            local[pkg] = name
        elif src.get("type") == "repo-tar":
            hashes = (u.get("pkg-src-sha256"), u.get("pkg-cabal-sha256"))
            require(all(h and re.fullmatch("[0-9a-f]{64}", h) for h in hashes), f"Unpinned {pkg}")
            require(pkg not in repo or repo[pkg][2:] == hashes, f"Conflicting source revisions for {pkg}")
            repo[pkg] = (name, ver, *hashes)
        else:
            raise ValueError(f"Unsupported source for {pkg}: {src}")
    return repo, local, boot


def put(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def collect(root, cache):
    _, plan = plan_at(root)
    packages, _, _ = sources(plan)
    dest = root / "source/hackage"
    dest.mkdir(parents=True, exist_ok=True)
    missing, revisions = [], {}
    for pkg, (name, ver, archive_hash, cabal_hash) in sorted(packages.items()):
        filename = pkg + ".tar.gz"
        archived = dest / filename
        description = dest / (pkg + ".cabal")
        if archived.is_file() and digest(archived) == archive_hash:
            if description.is_file() and digest(description) == cabal_hash:
                continue
            cached = archived
        else:
            cached = cache / name / ver / filename
        if not cached.is_file() or digest(cached) != archive_hash:
            missing.append(str(cached))
            continue
        if cached != archived:
            put(cached, archived)
        with tarfile.open(cached) as tar:
            cabal = tar.extractfile(f"{pkg}/{name}.cabal").read()
        if hashlib.sha256(cabal).hexdigest() == cabal_hash:
            (dest / (pkg + ".cabal")).write_bytes(cabal)
        else:
            revisions[f"{name}/{ver}/{name}.cabal"] = (pkg, cabal_hash)
    if revisions:
        index = locate(cache, ["01-index.tar", "01-index.tar.gz"])
        with tarfile.open(index, "r|*") as tar:
            for item in tar:
                if item.isfile() and item.name in revisions:
                    pkg, expected = revisions[item.name]
                    data = tar.extractfile(item).read()
                    if hashlib.sha256(data).hexdigest() == expected:
                        (dest / (pkg + ".cabal")).write_bytes(data)
                        del revisions[item.name]
                if not revisions:
                    break
    require(not (missing or revisions), "Missing or mismatched cache inputs:\n" +
            "\n".join(missing + list(revisions)))
    print(f"Verified {len(packages)} Hackage archives and exact Cabal revisions")


def unpack_hackage(root, output):
    """Expand all planned tarballs and overlay the exact .cabal revisions before an offline rebuild."""
    require(not output.exists(), f"Destination exists: {output}")
    _, plan = plan_at(root)
    repo, _, _ = sources(plan)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        tree = Path(td) / "packages"
        tree.mkdir()
        for pkg, (name, _, src_hash, cabal_hash) in sorted(repo.items()):
            archive = root / "source/hackage" / (pkg + ".tar.gz")
            cabal = root / "source/hackage" / (pkg + ".cabal")
            require(digest(archive) == src_hash and digest(cabal) == cabal_hash,
                    f"Invalid Hackage source or Cabal revision for {pkg}")
            with tarfile.open(archive) as tar:
                for item in tar:
                    path = rel(item.name)
                    require(path.parts[0] == pkg and (item.isdir() or item.isfile()),
                            f"Unexpected archive entry: {item.name}")
                    tar.extract(item, tree)
            put(cabal, tree / pkg / (name + ".cabal"))
        tree.rename(output)
    print(f"Prepared {len(repo)} verified local packages with their Cabal revisions")


def imports(file, dll):
    data = file.read_bytes()
    require(data[:2] == b"MZ", f"{file}: missing DOS header")
    start = struct.unpack_from("<I", data, 60)[0]
    require(data[start:start + 6] == b"PE\0\0\x64\xaa", f"{file}: expected native ARM64 PE")
    count = struct.unpack_from("<H", data, start + 6)[0]
    size, flags = struct.unpack_from("<HH", data, start + 20)
    require(bool(flags & 0x2000) == dll and flags & 2, f"{file}: unexpected EXE/DLL type")
    opt = start + 24
    require(struct.unpack_from("<H", data, opt)[0] == 0x20b, f"{file}: expected PE32+")
    base = struct.unpack_from("<Q", data, opt + 24)[0]
    dirs = struct.unpack_from("<I", data, opt + 108)[0]
    sections = [struct.unpack_from("<III", data, opt + size + i * 40 + 12) for i in range(count)]

    def offset(rva):
        for va, length, raw in sections:
            if va <= rva < va + length and raw + rva - va < len(data):
                return raw + rva - va
        raise ValueError(f"{file}: invalid RVA {rva}")

    names = set()
    for directory, width in [(1, 20), (13, 32)]:
        if directory >= dirs:
            continue
        rva, length = struct.unpack_from("<II", data, opt + 112 + 8 * directory)
        if not rva:
            continue
        pos = offset(rva)
        for i in range(length // width):
            entry = data[pos + width*i:pos + width*(i+1)]
            require(len(entry) == width, "Truncated PE import table")
            if not any(entry):
                break
            if directory == 1:
                name_rva = struct.unpack_from("<I", entry, 12)[0]
            else:
                attr, name_rva = struct.unpack_from("<II", entry)
                if not attr & 1:
                    name_rva -= base
            begin = offset(name_rva)
            name = data[begin:data.index(b"\0", begin, begin + 256)].decode("ascii").lower()
            require(re.fullmatch(r"[a-z0-9_.+-]+\.(dll|drv)", name), f"Invalid imported DLL {name}")
            names.add(name)
        else:
            raise ValueError(f"{file}: unterminated import table")
    return names


def closure(exe, search):
    files = {}
    for directory in search:
        if directory.is_dir():
            for path in directory.iterdir():
                if path.is_file() and path.suffix.lower() in (".dll", ".drv"):
                    name = path.name.lower()
                    require(name not in files or digest(files[name]) == digest(path),
                            f"Conflicting copies of {name}")
                    files[name] = path
    found, system, queue = {}, set(), [exe]
    while queue:
        binary = queue.pop()
        for name in sorted(imports(binary, binary != exe)):
            if name in SYSTEM or (name.endswith(".dll") and name.startswith(("api-ms-win-", "ext-ms-win-"))):
                system.add(name)
            elif name not in found:
                require(name in files, f"{binary.name} requires missing private DLL {name}")
                found[name] = files[name]
                queue.append(files[name])
    return found, system


def field(data, key):
    match = re.search(r"(?im)^" + key + r"[ \t]*:[ \t]*([^\n]*(?:\n[ \t]+[^\n]+)*)", data)
    return " ".join(match.group(1).split()) if match else ""


def hackage_notices(source, repo, catalog, notices):
    for pkg, (name, _, source_hash, cabal_hash) in repo.items():
        archive, revision = [source / "hackage" / (pkg + ext) for ext in (".tar.gz", ".cabal")]
        require(archive.is_file() and digest(archive) == source_hash, f"Missing/mismatched Hackage archive {pkg}")
        require(revision.is_file() and digest(revision) == cabal_hash, f"Missing/mismatched Cabal revision {pkg}")
        meta = revision.read_text(encoding="utf-8-sig")
        require(field(meta, "license"), f"Missing license declaration for {pkg}")
        notices[f"hackage/{pkg}/{name}.cabal"] = revision.read_bytes()
        with tarfile.open(archive) as tar:
            credits = {}
            for item in tar:
                p = rel(item.name)
                if item.isfile() and p.parts[0] == pkg:
                    path = Path(*p.parts[1:]).as_posix()
                    credits[path] = item
            declared = re.findall(r'"([^"]+)"|([^\s,]+)', field(meta, "license-files?"))
            named = {a or b for a, b in declared if not (a or b).startswith("--")}
            for name in named:
                require(name.removeprefix("./") in credits, f"Missing declared license {pkg}/{name}")
            selected = [n for n in credits if Path(n).name.lower().startswith(NOTICE) or n in named]
            for n in selected:
                notices[f"hackage/{pkg}/{n}"] = tar.extractfile(credits[n]).read()
            if not selected:
                extra = catalog.get("extra-notices", {}).get(pkg, [])
                fallback = HERE / "native-notices" / (pkg + ".txt")
                if fallback.is_file():
                    notices[f"hackage/{pkg}/{fallback.name}"] = fallback.read_bytes()
                require(extra or fallback.is_file() or field(meta, "license").lower() in ("publicdomain", "cc0-1.0"),
                        f"Provide source/materials.json extra-notices for {pkg}")
                for n in extra:
                    p = source / rel(n)
                    notices[f"hackage/{pkg}/{p.name}"] = p.read_bytes()


def inspect_sources(root, plan, private, notices):
    source = root / "source"
    repo, local, boot = sources(plan)
    upstream = source / "pandoc-3.14.tar.gz"
    require(upstream.is_file() and digest(upstream) == UPSTREAM, "Missing/mismatched pinned Pandoc 3.14 source")
    with tarfile.open(upstream) as tar:
        for name in ["COPYING.md", "COPYRIGHT", "AUTHORS.md"]:
            member = "pandoc-3dde36a9ddd68b8677397d9c59c891d9b8763b89/" + name
            notices["pandoc/" + name] = tar.extractfile(member).read()
    catalog = json.loads((source / "materials.json").read_text(encoding="utf-8"))
    require(catalog["compiler-id"] == plan["compiler-id"], "Build receipt compiler differs from Cabal plan")
    if Path(catalog["offline-rebuild"]).name == "offline-native-rebuild.py":
        require(catalog.get("cabal-version") == plan["cabal-version"]
                and isinstance(catalog.get("native-cabal-options"), list),
                "Native rebuild requires the producing Cabal version and original build options")
    files = catalog.get("build-files", {})
    require(files and catalog["offline-rebuild"] in files, "Pin the offline recipe and build inputs in build-files")
    for name, expected in files.items():
        require(digest(source / rel(name)) == expected, f"Changed build input {name}")
    roots = {catalog["local-roots"][pkg] for pkg in local}
    for name in roots:
        require(tree_digest(source / rel(name)) == catalog["tree-sha256"][name],
                "Modified build tree differs from receipt: " + name)
    for pkg, name in local.items():
        local_path = catalog["local"][pkg]
        directory = source / rel(local_path)
        # Source links may point from a local component to another part of the same Pandoc tree.
        source_tree = source / rel(catalog["local-roots"][pkg])
        require(directory.resolve().is_relative_to(source_tree.resolve()), f"Invalid source root for {pkg}")
        cabal = (directory / (name + ".cabal")).read_text(encoding="utf-8-sig")
        require(field(cabal, "name") == name and field(cabal, "version").split("--")[0].strip() == pkg[len(name)+1:],
                f"Build tree differs from planned local package {pkg}")
        require(any(directory.rglob("*.hs")) or any(directory.rglob("*.hsc")), f"Empty local sources for {pkg}")
        credits = [p for p in directory.iterdir() if p.is_file() and p.name.lower().startswith(NOTICE)]
        # Some in-tree Pandoc components refer to the main repository's notices.
        if not credits:
            require(catalog.get("local-notices", {}).get(pkg), f"Missing notices for local package {pkg}")
            credits = [source / rel(n) for n in catalog["local-notices"][pkg]]
        for p in credits:
            notices[f"local/{pkg}/{p.name}"] = p.read_bytes()
    hackage_notices(source, repo, catalog, notices)
    provided = set()
    for component in catalog["components"]:
        material = source / rel(component["source"])
        require(material.is_file() and digest(material) == component["sha256"],
                f"Missing/mismatched external source {material}")
        require(material.stat().st_size > 0 and component["notices"] and component["provides"],
                f"Missing provenance or notice for {material}")
        require(component.get("source-members"), f"Missing source file list for {material}")
        # GHC and third-party components may share a single full source archive.
        with tarfile.open(material) as dep:
            for name in component["source-members"]:
                require(dep.getmember(rel(name).as_posix()).isfile(), f"Missing source {material}:{name}")
        for n in component["notices"]:
            path = rel(n)
            notices["external/" + path.as_posix()] = (source / path).read_bytes()
        provided.update(component["provides"])
    required = boot | set(private)
    require(not (required - provided), "Missing corresponding source/notices for: " + ", ".join(sorted(required-provided)))
    recipe = source / rel(catalog["offline-rebuild"])
    require(recipe.is_file() and recipe.stat().st_size, "Missing offline build recipe")
    require(recipe.suffix.lower() in (".sh", ".ps1", ".py"), "Expected an executable offline rebuild script")
    return len(repo), len(local), len(boot)


def document_check(exe):
    require(os.name == "nt" and platform.machine().lower() in ("arm64", "aarch64"),
            "Release acceptance requires native Windows ARM64 Python")
    env = os.environ.copy()
    windows = Path(os.environ["SYSTEMROOT"])
    env["PATH"] = os.pathsep.join(map(str, [exe.parent, windows / "System32", windows, Path(sys.executable).parent]))
    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        user_data = work / "empty-data"
        user_data.mkdir()
        def run(*args):
            return subprocess.check_output([exe, "--data-dir", user_data, *args], cwd=work, env=env, text=True, encoding="utf-8")
        require(run("--version").splitlines()[0] == "pandoc 3.14", "Expected official Pandoc version 3.14")
        (work / "input.md").write_text("# NativeMark\n", encoding="utf-8")
        run("input.md", "-o", "roundtrip.docx")
        require("NativeMark" in run("roundtrip.docx", "-t", "gfm"), "DOCX conversion failed")
        (work / "filter.py").write_text(
            "import json, sys\nd=json.load(sys.stdin)\n"
            "d['blocks'][0]['c'][2][0]['c']='FilterRan'\njson.dump(d,sys.stdout)\n", encoding="utf-8")
        require("FilterRan" in run("input.md", "-F", str(work / "filter.py"), "-t", "plain"), "External JSON filter failed")


def inspect(root):
    plan_file, plan = plan_at(root)
    exe = locate(root, ["app/pandoc.exe", "pandoc.exe", "bin/pandoc.exe"])
    private, system = closure(exe, [exe.parent, root / "runtime"])
    manifest = json.loads((root / "source/materials.json").read_bytes()) if (root / "source/materials.json").is_file() else {}
    require(manifest.get("exe-sha256") == digest(exe) and manifest.get("plan-sha256") == digest(plan_file),
            "Missing or mismatched executable/plan build receipt in source/materials.json")
    notices = {}
    counts = inspect_sources(root, plan, private, notices)
    print(f"Checked {counts[0]} repository, {counts[1]} local, {counts[2]} compiler packages; "
          f"{len(private)} private and {len(system)} system DLLs")
    return exe, private, notices, plan_file


def rebuild(root, output):
    """Run the supplied, audited build recipe in a fresh copy with verified local package sources."""
    require(not output.exists(), f"Destination exists: {output}")
    inspect(root)
    source = root / "source"
    recipe = rel(json.loads((source / "materials.json").read_bytes())["offline-rebuild"])
    runners = {".ps1": ["pwsh", "-NoProfile", "-File"], ".sh": ["bash"], ".py": [sys.executable]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        work = Path(td)
        kit = work / "source"
        shutil.copytree(source, kit)
        packages = work / "hackage"
        unpack_hackage(root, packages)
        exe = work / "pandoc.exe"
        subprocess.run([*runners[recipe.suffix.lower()], kit / recipe, kit, packages, exe],
                       cwd=work, check=True)
        require(exe.is_file(), "Offline recipe did not produce pandoc.exe")
        imports(exe, False)
        if os.name == "nt":
            private, _ = closure(exe, [exe.parent, root / "bin", root / "app", root / "runtime", root])
            for name, path in private.items():
                if path.parent != exe.parent:
                    put(path, exe.parent / name)
            document_check(exe)
        exe.rename(output)
    print("Rebuilt a Windows ARM64 executable. Use pack/check on Windows for release acceptance.")


def bundle(root, output):
    require(not output.exists(), f"Destination exists: {output}")
    exe, private, notices, plan_file = inspect(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as td:
        work = Path(td)
        stage = work / "package"
        put(exe, stage / "bin/pandoc.exe")
        for name, path in private.items():
            put(path, stage / "bin" / name)
        document_check(stage / "bin/pandoc.exe")
        for name, data in notices.items():
            path = stage / "licenses" / rel(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        shutil.copytree(root / "source", stage / "source")
        put(plan_file, stage / "plan.json")
        put(HERE / "package-native.py", stage / "package-native.py")
        put(HERE / "native-package.md", stage / "native-package.md")
        shutil.copytree(HERE / "native-notices", stage / "native-notices")
        paths = sorted(p for p in stage.rglob("*") if p.is_file())
        (stage / "SHA256SUMS").write_text(
            "".join(f"{digest(p)}  {p.relative_to(stage).as_posix()}\n" for p in paths), encoding="utf-8")
        zipped = work / "pandoc.zip"
        with zipfile.ZipFile(zipped, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
            for file in paths + [stage / "SHA256SUMS"]:
                z.write(file, file.relative_to(stage).as_posix())
        verify_archive(zipped)
        zipped.rename(output)


def verify_archive(archive):
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(archive) as z:
        root = Path(tmp)
        members = [rel(n).as_posix() for n in z.namelist()]
        require(len(set(n.casefold() for n in members)) == len(members), "Duplicate package entries")
        z.extractall(root)
        records = (root / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
        expected = {}
        for line in records:
            value, name = line.split("  ", 1)
            require(name not in expected, f"Duplicate digest for {name}")
            expected[name] = value
        require(set(expected) == set(members) - {"SHA256SUMS"}, "Checksum manifest does not match archive members")
        for name, value in expected.items():
            require(digest(root / rel(name)) == value, "File digest mismatch: " + name)
        exe = root / "bin/pandoc.exe"
        private, _ = closure(exe, [exe.parent])
        require({p.name.lower() for p in exe.parent.iterdir()} == set(private) | {"pandoc.exe"},
                "Unexpected files alongside the executable")
        plan_file, plan = plan_at(root)
        manifest = json.loads((root / "source/materials.json").read_bytes())
        require(manifest.get("exe-sha256") == digest(exe) and manifest.get("plan-sha256") == digest(plan_file),
                "Archived build receipt mismatch")
        notices = {}
        inspect_sources(root, plan, private, notices)
        for name, data in notices.items():
            require((root / "licenses" / rel(name)).read_bytes() == data, "License mismatch: " + name)
        document_check(exe)
    print("PASS: native Windows ARM64 Pandoc 3.14, DOCX, external filter, sources, notices and ZIP integrity")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("collect-hackage", "unpack-hackage", "rebuild", "audit", "pack"):
        cmd = sub.add_parser(action)
        cmd.add_argument("evidence", type=Path)
        if action == "collect-hackage":
            cmd.add_argument("--cache", type=Path, required=True)
        if action in ("pack", "unpack-hackage", "rebuild"):
            cmd.add_argument("output", type=Path)
    sub.add_parser("check").add_argument("archive", type=Path)
    sub.add_parser("tree-sha256").add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "tree-sha256":
            print(tree_digest(args.directory))
        elif args.action == "collect-hackage":
            collect(args.evidence.resolve(), args.cache.resolve())
        elif args.action == "unpack-hackage":
            unpack_hackage(args.evidence.resolve(), args.output.resolve())
        elif args.action == "rebuild":
            rebuild(args.evidence.resolve(), args.output.resolve())
        elif args.action == "audit":
            inspect(args.evidence.resolve())
            print("Input audit passed. Native execution is checked by pack/check.")
        elif args.action == "pack":
            bundle(args.evidence.resolve(), args.output.resolve())
        else:
            verify_archive(args.archive.resolve())
    except (OSError, KeyError, IndexError, ValueError, tarfile.TarError, zipfile.BadZipFile,
            struct.error, subprocess.CalledProcessError) as err:
        parser.exit(1, f"Incomplete or invalid native package: {err}\n")


if __name__ == "__main__":
    main()
