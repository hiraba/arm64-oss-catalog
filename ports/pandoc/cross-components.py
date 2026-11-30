"""Collect pinned GHC and LLVM MinGW component sources for the ARM64 cross build."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tarfile


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def is_notice(path):
    name = path.name.casefold()
    return re.fullmatch(r"(licen[cs]e|copying|copyright|patents|authors|notice)([._-].*)?", name)


def save_notices(stream, dest, key, required=None):
    count = 0
    for entry in stream:
        if required is not None and entry.isfile():
            required.discard(entry.name)
        segments = PurePosixPath(entry.name).parts
        if len(segments) < 2 or not entry.isfile():
            continue
        path = PurePosixPath(*segments[1:])
        if entry.name.startswith("/") or ".." in path.parts:
            raise ValueError(f"Unsafe archive entry in {key}")
        if key in {"libffi-tarballs", "gmp-tarballs"} and len(path.parts) == 1 and path.name.endswith((".tar.gz", ".tar.xz")):
            with tarfile.open(fileobj=io.BytesIO(stream.extractfile(entry).read()), mode="r|*") as nested:
                count += save_notices(nested, dest / path.name, "nested")
        if not is_notice(path):
            continue
        if key == "llvm-project" and len(path.parts) > 1:
            if path.parts[0] not in {"compiler-rt", "libcxx", "libcxxabi", "libunwind", "openmp"}:
                continue
        target = dest.joinpath(*path.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb") as out:
            shutil.copyfileobj(stream.extractfile(entry), out)
        count += 1
    return count


def collect(args):
    recipe = Path(__file__).resolve().parent
    lock = json.loads((recipe / "cross-sources.json").read_bytes())
    root = args.output
    root.mkdir(exist_ok=False, parents=True)
    (root / "archives").mkdir()
    (root / "package-db").mkdir()
    args.cache.mkdir(exist_ok=True, parents=True)
    if digest(args.bindist) != lock["bindist-sha256"]:
        raise ValueError("Unexpected GHC bindist")
    pending = dict(lock["units"])
    with tarfile.open(args.bindist, "r|*") as bundle:
        for entry in bundle:
            path = PurePosixPath(entry.name)
            if path.parent.name == "package.conf.d" and path.stem in pending and path.suffix == ".conf":
                dst = root / "package-db" / path.name
                dst.write_bytes(bundle.extractfile(entry).read())
                if digest(dst) != pending.pop(path.stem)["registration-sha256"]:
                    raise ValueError(f"Unexpected original GHC registration {path.name}")
                if not pending:
                    break
    if pending:
        raise ValueError(f"GHC package registrations missing: {sorted(pending)}")
    components = []
    dlls = {}
    if args.app:
        dlls = {p.name.lower(): p for p in args.app.iterdir() if p.suffix.lower() == ".dll"}
        for name, path in dlls.items():
            if name not in lock["dlls"] or digest(path) != lock["dlls"][name]["sha256"]:
                raise ValueError(f"Unknown or mismatched LLVM MinGW runtime DLL: {name}")
    for key, record in lock["archives"].items():
        cache = args.cache / record["file"]
        if not cache.exists():
            subprocess.run(["curl", "-fLsS", "--retry", "3", record["url"], "-o", cache], check=True)
        if digest(cache) != record["sha256"]:
            raise ValueError(f"Incorrect source archive for {key}")
        shutil.copyfile(cache, root / "archives" / cache.name)
        with tarfile.open(cache, "r|*") as source:
            required = set(record["source-members"])
            if not save_notices(source, root / "notices" / key, key, required):
                raise ValueError(f"No upstream notices found for {key}")
            if required:
                raise ValueError(f"Source files missing from {key}: {sorted(required)}")
        credits = sorted(p.relative_to(root).as_posix() for p in (root / "notices" / key).rglob("*") if p.is_file())
        packages = [u["package"] for u in lock["units"].values() if u["source"] == key]
        runtime = [n for n in dlls if lock["dlls"][n]["source"] == key]
        components.append({
            "provides": sorted(packages + runtime) or ["runtime-source-" + key],
            "source": "cross/archives/" + cache.name, "sha256": record["sha256"],
            "source-members": record["source-members"], "notices": ["cross/" + name for name in credits],
        })
        print(f"Verified {key}", flush=True)
    (root / "components.json").write_text(json.dumps(components, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(recipe / "cross-sources.json", root / "cross-sources.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bindist", type=Path, help="Original pinned Linux-to-Windows GHC compiler tar.xz")
    parser.add_argument("cache", type=Path, help="Source archive cache, filled from pinned URLs as needed")
    parser.add_argument("output", type=Path, help="New output directory for source, notices and registration records")
    parser.add_argument("--app", type=Path, help="Built application directory for verifying matching redistributed runtime DLLs")
    collect(parser.parse_args())
