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


def link_units(plan):
    """Follow library dependency edges from the executable, excluding tool and setup edges."""
    units = {u["id"]: u for u in plan["install-plan"]}
    target = [u["id"] for u in units.values() if u.get("component-name") == "exe:pandoc"
              and u["pkg-name"] == "pandoc-cli" and u["pkg-version"] == "3.14"]
    require(len(target) == 1, "Expected a single pandoc-cli-3.14:exe:pandoc target")
    seen, queue = set(), target.copy()
    while queue:
        uid = queue.pop()
        if uid in seen:
            continue
        require(uid in units, f"Cabal dependency missing from build plan: {uid}")
        unit = units[uid]
        edges = unit.get("depends")
        if edges is None:
            # Simple and Custom packages may be represented as a single Cabal unit.
            # A Custom setup component belongs to the build environment.
            library = unit.get("components", {}).get("lib", {})
            edges = library.get("depends")
        require(isinstance(edges, list), f"Missing component-level library edges for {uid}")
        seen.add(uid)
        queue.extend(edges)
    return seen


def sources(plan):
    repo, local, boot = {}, {}, set()
    linked = link_units(plan)
    for u in plan["install-plan"]:
        name, ver = u["pkg-name"], u["pkg-version"]
        require(re.fullmatch(r"[\w-]+", name, re.ASCII) and re.fullmatch(r"[0-9.]+", ver),
                "Unexpected Cabal package name or version")
        pkg = f"{name}-{ver}"
        src = u.get("pkg-src", {})
        if u["type"] == "pre-existing":
            if u["id"] in linked:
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


def boot_selection(plan):
    lock = json.loads((HERE / "ghc-native-sources.json").read_bytes())
    require(plan["compiler-id"] == lock["compiler-id"],
            f"No native source lock for {plan['compiler-id']}. Supply its own component receipts.")
    linked = link_units(plan)
    boot_units = [u for u in plan["install-plan"] if u["type"] == "pre-existing" and u["id"] in linked]
    catalog = lock["archives"]
    groups = {}
    for u in boot_units:
        uid = u["id"]
        require(uid in lock["units"], f"Unknown native GHC library unit {uid}")
        unit = lock["units"][uid]
        group = groups.setdefault(unit["archive"], {"provides": [], "members": set()})
        group["provides"].append(f"{u['pkg-name']}-{u['pkg-version']}")
        group["members"].update([unit["description"], unit["member"]])
    # The startup/runtime sources cover native archive inputs, including alternatives within the CRT.
    # The actual object files selected by the linker are recorded in the producer's link map.
    runtime = {"mingw-w64", "compiler-rt", "libcxx", "libcxxabi", "libunwind"}
    for key in runtime:
        groups[key] = {"provides": ["runtime-source-" + key], "members": {catalog[key]["member"]}}
    components = []
    for key, group in sorted(groups.items()):
        archive = catalog[key]
        components.append({
            "provides": sorted(group["provides"]), "source": "ghc/archives/" + archive["file"],
            "sha256": archive["sha256"], "source-members": sorted(group["members"]),
            "notices": ["ghc/notices/" + key + "/" + n for n in notice_paths(key, archive)],
        })
    selected = {
        "compiler-id": plan["compiler-id"], "library-units": sorted(linked),
        "other-plan-units": sorted(u["id"] for u in plan["install-plan"] if u["id"] not in linked),
        "boot-units": sorted(u["id"] for u in boot_units), "components": components,
    }
    return lock, selected, sorted(groups)


def notice_paths(key, archive):
    # Strip the git-archive project prefix, which contains two full commit hashes on GitLab.
    return [n if key == "ghc-src" else n.split("/", 1)[1] for n in archive["notices"]]


def collect_ghc(root, cache, registrations, download):
    _, plan = plan_at(root)
    lock, selection, groups = boot_selection(plan)
    source = root / "source"
    staged = source / "ghc"
    source.mkdir(parents=True, exist_ok=True)
    if staged.exists():
        receipt = staged / "selection.json"
        require(receipt.is_file() and json.loads(receipt.read_bytes()) == selection,
                f"Use a fresh evidence directory for a different plan: {staged}")
        verify_ghc(root, selection, lock, groups)
        print(f"Verified existing GHC source selection for {len(selection['boot-units'])} boot libraries")
        return
    with tempfile.TemporaryDirectory(dir=source) as td:
        work = Path(td) / "ghc"
        write_ghc(work, selection, lock, groups, cache, registrations, download)
        work.rename(staged)
    print(f"Prepared {len(selection['boot-units'])} linked compiler package registrations, "
          f"{len(groups)} source archives; {len(selection['other-plan-units'])} other plan units.")


def write_ghc(staged, selection, lock, groups, cache, registrations, download):
    staged.mkdir()
    for uid in selection["boot-units"]:
        conf = registrations / (uid + ".conf")
        require(conf.is_file() and digest(conf) == lock["units"][uid]["registration-sha256"],
                f"Wrong or missing bindist registration: {conf}")
        put(conf, staged / "package-db" / conf.name)
    for key in groups:
        archive = lock["archives"][key]
        cached = cache / archive["file"]
        if download and not cached.exists():
            import urllib.request
            cache.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=cache) as td:
                temp = Path(td) / "download"
                with urllib.request.urlopen(archive["url"], timeout=180) as response, temp.open("wb") as fh:
                    shutil.copyfileobj(response, fh)
                require(digest(temp) == archive["sha256"], f"Changed upstream source: {archive['url']}")
                temp.replace(cached)
        require(cached.is_file() and digest(cached) == archive["sha256"],
                f"Missing or changed {cached}; source: {archive['url']}")
        put(cached, staged / "archives" / cached.name)
        notices = dict(zip(archive["notices"], notice_paths(key, archive)))
        with tarfile.open(cached, "r|*") as tar:
            for member in tar:
                if member.name in notices:
                    require(member.isfile(), f"Expected an ordinary notice: {member.name}")
                    path = staged / "notices" / key / rel(notices.pop(member.name))
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(tar.extractfile(member).read())
            if "git-commit" in archive:
                require(tar.pax_headers.get("comment") == archive["git-commit"],
                        f"Git commit differs for {key}")
        require(not notices, f"Missing notices in {cached}: {list(notices)}")
    (staged / "selection.json").write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")


def verify_ghc(root, selection, lock, groups):
    staged = root / "source/ghc"
    for uid in selection["boot-units"]:
        require(digest(staged / "package-db" / (uid + ".conf")) == lock["units"][uid]["registration-sha256"],
                f"Changed native registration for {uid}")
    for key in groups:
        archive = lock["archives"][key]
        archived = staged / "archives" / archive["file"]
        require(digest(archived) == archive["sha256"], f"Changed native source archive: {key}")
        notices = dict(zip(archive["notices"], notice_paths(key, archive)))
        with tarfile.open(archived, "r|*") as tar:
            for item in tar:
                if item.name in notices:
                    saved = staged / "notices" / key / rel(notices.pop(item.name))
                    require(saved.read_bytes() == tar.extractfile(item).read(), f"Changed notice: {saved}")
        require(not notices, f"Missing notices: {list(notices)}")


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


def link_objects(path):
    """Read the input-section column of the LLD map produced by llvm-mingw's -Map."""
    objects = set()
    line_re = re.compile(r"^[0-9a-fA-F]+\s+[0-9a-fA-F]+\s+\d+\s+(.+?):\(.*\)\s*$")
    with path.open(encoding="utf-8-sig") as stream:
        require(stream.readline().split() == ["Address", "Size", "Align", "Out", "In", "Symbol"],
                "Unexpected llvm-mingw final linker map header")
        for line in stream:
            match = line_re.match(line)
            if match:
                objects.add(match[1].strip())
    require(objects, "Final linker map contains no input objects")
    return sorted(objects)


def collect_link(root, log):
    objects = link_objects(root / "pandoc-link.map")
    result = {"input-objects": objects}
    if log:
        members = set()
        loaded = re.compile(r"(?:ld\.lld|lld-link)(?:\.exe)?: Loaded (.+\.(?:a|lib))\((.+?)\) for ", re.I)
        with log.open(encoding="utf-8-sig", errors="replace") as stream:
            for line in stream:
                match = loaded.search(line)
                if match:
                    members.add((match[1], match[2]))
        require(members, "No archive-member records in the final link's verbose log")
        result["loaded-archive-members"] = sorted([archive, obj] for archive, obj in members)
    (root / "pandoc-link-inputs.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Recorded {len(objects)} final linker input objects")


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


BASE_RELEASE_SHA256 = "46e37477b344ef236470485d6eefc40633bc3dca74b733b30cf553847cc3e67d"
MANIFEST_TOOL = "build/native-builder/utf8-manifest.py"
POST_LINK_RECORD = "build/post-link.json"


def linked_sections(exe):
    """Hash the pre-existing non-resource sections, including their virtual addresses."""
    sections = {}
    with exe.open("rb") as stream:
        stream.seek(60)
        pe = struct.unpack("<I", stream.read(4))[0]
        stream.seek(pe)
        require(stream.read(6) == b"PE\0\0\x64\xaa", "Expected ARM64 PE for resource update")
        count = struct.unpack("<H", stream.read(2))[0]
        stream.seek(pe + 20)
        optional = struct.unpack("<H", stream.read(2))[0]
        stream.seek(pe + 24 + optional)
        headers = [stream.read(40) for _ in range(count)]
        for hdr in headers:
            name = hdr[:8].rstrip(b"\0").decode("ascii")
            virtual_size, address, raw_size, raw = struct.unpack_from("<IIII", hdr, 8)
            flags = struct.unpack_from("<I", hdr, 36)[0]
            if name == ".rsrc":
                continue
            require(name not in sections, f"Duplicate PE section {name}")
            stream.seek(raw)
            remaining, h = raw_size, hashlib.sha256()
            while remaining:
                chunk = stream.read(min(1024 * 1024, remaining))
                require(chunk, f"Truncated PE section {name}")
                h.update(chunk)
                remaining -= len(chunk)
            sections[name] = [address, virtual_size, flags, h.hexdigest()]
    require(".text" in sections, "Missing Pandoc machine code")
    return sections


def coff_tables(exe):
    """Identify the exact COFF symbols, long-name strings and remaining linker overlay."""
    size = exe.stat().st_size
    with exe.open("rb") as stream:
        stream.seek(60)
        header = struct.unpack("<I", stream.read(4))[0]
        stream.seek(header)
        require(stream.read(6) == b"PE\0\0\x64\xaa", "Expected an ARM64 PE")
        section_count = struct.unpack("<H", stream.read(2))[0]
        stream.seek(header + 12)
        pointer, symbols, optional = struct.unpack("<IIH", stream.read(10))
        stream.seek(header + 24 + optional)
        last_section = 0
        for _ in range(section_count):
            section = stream.read(40)
            length, offset = struct.unpack_from("<II", section, 16)
            last_section = max(last_section, offset + length)
        symbol_size = symbols * 18
        require(symbols and last_section <= pointer and pointer + symbol_size + 4 <= size,
                "Invalid COFF symbol table pointer or size; linker overlay may have been stripped")
        stream.seek(pointer)
        symbol_hash = hashlib.sha256(stream.read(symbol_size)).hexdigest()
        string_size = struct.unpack("<I", stream.read(4))[0]
        require(4 <= string_size <= size - pointer - symbol_size, "Invalid COFF string table size")
        stream.seek(pointer + symbol_size)
        string_hash = hashlib.sha256(stream.read(string_size)).hexdigest()
        stream.seek(last_section)
        overlay_hash = hashlib.sha256(stream.read()).hexdigest()
    return {
        "symbol-count": symbols, "symbol-bytes": symbol_size, "symbol-sha256": symbol_hash,
        "string-bytes": string_size, "string-sha256": string_hash,
        "overlay-bytes": size - last_section, "overlay-sha256": overlay_hash,
    }


def save_post_link(source, catalog, record, before_hash, after, original_sections, original_coff):
    result = json.loads(record.read_bytes())
    require(result.get("operation") == "utf8-manifest" and result.get("input-sha256") == before_hash
            and result.get("output-sha256") == digest(after) and before_hash != digest(after),
            "UTF-8 manifest receipt differs from the linked or distributed executable")
    require(original_sections == linked_sections(after), "The manifest update changed a non-resource PE section")
    require(original_coff == coff_tables(after), "The manifest update changed COFF symbols, strings or overlay")
    catalog["post-link-coff"] = original_coff
    put(record, source / POST_LINK_RECORD)
    catalog["build-files"][POST_LINK_RECORD] = digest(source / POST_LINK_RECORD)
    catalog["build-files"][MANIFEST_TOOL] = digest(source / MANIFEST_TOOL)
    catalog["post-link"] = {"tool": MANIFEST_TOOL, "receipt": POST_LINK_RECORD}
    catalog["exe-sha256"] = result["output-sha256"]


def revise_utf8(archive, tool, output):
    """Repackage the pinned first release with its original linker outputs and source kit."""
    require(digest(archive) == BASE_RELEASE_SHA256, "Expected the original pandoc-native-3.14-arm64.1 ZIP")
    require(not output.exists(), f"Destination exists: {output}")
    with tempfile.TemporaryDirectory() as td, zipfile.ZipFile(archive) as zipped:
        root = Path(td)
        zipped.extractall(root)
        source, exe = root / "source", root / "bin/pandoc.exe"
        catalog = json.loads((source / "materials.json").read_bytes())
        before_hash = digest(exe)
        require(before_hash == catalog["exe-sha256"], "Prior executable differs from its build receipt")
        original_sections = linked_sections(exe)
        original_coff = coff_tables(exe)
        put(tool, source / MANIFEST_TOOL)
        put(HERE / "offline-native-rebuild.py", source / "offline-native-rebuild.py")
        catalog["build-files"]["offline-native-rebuild.py"] = digest(source / "offline-native-rebuild.py")
        subprocess.run([sys.executable, source / MANIFEST_TOOL, "apply", exe], check=True)
        subprocess.run([sys.executable, source / MANIFEST_TOOL, "check", exe], check=True)
        save_post_link(source, catalog, exe.parent / "post-link.json", before_hash, exe, original_sections, original_coff)
        catalog["original-distribution-sha256"] = BASE_RELEASE_SHA256
        (source / "materials.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
        bundle(root, output)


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
    if "post-link" in catalog:
        exe = locate(root, ["app/pandoc.exe", "pandoc.exe", "bin/pandoc.exe"])
        require(catalog.get("post-link-coff") == coff_tables(exe), "Released COFF metadata differs from the linked image")
        rule = catalog["post-link"]
        require(rule == {"tool": MANIFEST_TOOL, "receipt": POST_LINK_RECORD}
                and MANIFEST_TOOL in files and POST_LINK_RECORD in files, "Missing UTF-8 post-link inputs")
        change = json.loads((source / POST_LINK_RECORD).read_bytes())
        require(change.get("operation") == "utf8-manifest" and
                re.fullmatch(r"[0-9a-f]{64}", change.get("input-sha256", "")) and
                change.get("output-sha256") == catalog["exe-sha256"] != change["input-sha256"],
                "Invalid post-link executable hashes")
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
        credits = [p for p in directory.rglob("*") if p.is_file() and p.name.lower().startswith(NOTICE)]
        for p in credits:
            name_in_tree = p.relative_to(directory).as_posix()
            notices[f"local/{pkg}/{name_in_tree}"] = p.read_bytes()
        # Some local components inherit their own license from the parent checkout
        # while also carrying notices for bundled subdirectories.
        inherited = catalog.get("local-notices", {}).get(pkg, [])
        require(credits or inherited, f"Missing notices for local package {pkg}")
        for n in inherited:
            p = source / rel(n)
            notices[f"local/{pkg}/project/{p.name}"] = p.read_bytes()
    hackage_notices(source, repo, catalog, notices)
    provided = set()
    external = list(catalog["components"])
    receipt = source / "ghc/selection.json"
    if plan["compiler-id"] == "ghc-10.1.20261114":
        require(receipt.is_file(), "Run collect-ghc with the producing native GHC package database")
        link_map = root / "pandoc-link.map"
        require(link_map.is_file() and link_map.stat().st_size > 0 and
                catalog.get("link-map-sha256") == digest(link_map),
                "Missing final pandoc-link.map or matching producer link-map-sha256")
        objects = link_objects(link_map)
        summary = root / "pandoc-link-inputs.json"
        if summary.is_file():
            require(catalog.get("link-inputs-sha256") == digest(summary) and
                    json.loads(summary.read_bytes())["input-objects"] == objects,
                    "Final linker input summary differs from build receipt or map")
    if receipt.is_file():
        selection = json.loads(receipt.read_bytes())
        lock, expected, groups = boot_selection(plan)
        require(selection == expected, "GHC receipt differs from the pinned sources or target plan")
        verify_ghc(root, selection, lock, groups)
        external.extend(selection["components"])
    for component in external:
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


def document_check(exe, utf8_paths=False):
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
        if utf8_paths:
            folder = work / "資料 フォルダー"
            folder.mkdir()
            lua = folder / "変換.lua"
            (work / "設定用.txt").write_text("日本語名成功", encoding="utf-8")
            lua.write_text(
                'function Str(s) if s.text == "NativeMark" then '
                'local f = assert(io.open("設定用.txt", "rb")); s.text = f:read("*a"); f:close(); return s end end',
                encoding="utf-8")
            run("input.md", "--lua-filter", lua.relative_to(work), "-t", "plain", "-o", "変換結果.txt")
            require((work / "変換結果.txt").read_text(encoding="utf-8").strip() == "日本語名成功",
                    "Japanese Lua filter path or Lua file I/O failed")
            print("PASS: Japanese Lua filename, directory, input data and output filename")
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
            document_check(exe, "post-link" in json.loads((kit / "materials.json").read_bytes()))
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
        document_check(stage / "bin/pandoc.exe", "post-link" in json.loads((root / "source/materials.json").read_bytes()))
        for name, data in notices.items():
            path = stage / "licenses" / rel(name)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        shutil.copytree(root / "source", stage / "source")
        put(plan_file, stage / "plan.json")
        for filename in ["pandoc-link.map", "pandoc-link-inputs.json"]:
            if (root / filename).is_file():
                put(root / filename, stage / filename)
        put(HERE / "package-native.py", stage / "package-native.py")
        put(HERE / "native-package.md", stage / "native-package.md")
        put(HERE / "ghc-native-sources.json", stage / "ghc-native-sources.json")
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
        document_check(exe, "post-link" in manifest)
    print("PASS: native Windows ARM64 Pandoc 3.14, DOCX, external filter, sources, notices and ZIP integrity")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("collect-hackage", "collect-ghc", "collect-link", "unpack-hackage", "rebuild", "audit", "pack"):
        cmd = sub.add_parser(action)
        cmd.add_argument("evidence", type=Path)
        if action in ("collect-hackage", "collect-ghc"):
            cmd.add_argument("--cache", type=Path, required=True)
        if action == "collect-link":
            cmd.add_argument("--log", type=Path, help="Verbose log of the final executable link only")
        if action == "collect-ghc":
            cmd.add_argument("--package-db", type=Path, required=True)
            cmd.add_argument("--download", action="store_true")
        if action in ("pack", "unpack-hackage", "rebuild"):
            cmd.add_argument("output", type=Path)
    revise = sub.add_parser("revise-utf8")
    for name in ("archive", "manifest_tool", "output"):
        revise.add_argument(name, type=Path)
    sub.add_parser("check").add_argument("archive", type=Path)
    sub.add_parser("tree-sha256").add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "revise-utf8":
            revise_utf8(args.archive.resolve(), args.manifest_tool.resolve(), args.output.resolve())
        elif args.action == "tree-sha256":
            print(tree_digest(args.directory))
        elif args.action == "collect-hackage":
            collect(args.evidence.resolve(), args.cache.resolve())
        elif args.action == "collect-link":
            collect_link(args.evidence.resolve(), args.log)
        elif args.action == "collect-ghc":
            collect_ghc(args.evidence.resolve(), args.cache.resolve(), args.package_db.resolve(), args.download)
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
