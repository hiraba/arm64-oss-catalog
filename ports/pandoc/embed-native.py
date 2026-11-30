"""Materialize the immutable inputs to Pandoc 3.14's file-embed splices."""
import hashlib
import json
from pathlib import Path
import sys


def literal(path):
    data = path.read_bytes()
    # Fixed-length ByteString literals retain NUL bytes and arbitrary binary data.
    value = "".join(f"\\x{b:02x}" for b in data)
    return f'(Embedded.unsafePackLenLiteral {len(data)} "{value}"#)'


def files_below(base):
    return [p for p in sorted(base.rglob("*")) if p.is_file()
            and all(not part.startswith(".") for part in p.relative_to(base).parts)]


def directory(base):
    return "[\n  " + ",\n  ".join(
        f"({json.dumps(p.relative_to(base).as_posix())}, {literal(p)})"
        for p in files_below(base)) + "\n  ]"


def expand(root, manifest):
    data = root / "data"
    extras = {"MANUAL.txt": root / "MANUAL.txt", "docx/_rels/.rels": data / "docx/_rels/.rels",
              "pptx/_rels/.rels": data / "pptx/_rels/.rels"}
    inputs = {p.relative_to(data).as_posix(): p for p in files_below(data)}
    inputs.update(extras)
    manifest.write_text(json.dumps({name: hashlib.sha256(path.read_bytes()).hexdigest()
                                    for name, path in inputs.items()}, sort_keys=True))
    changes = {
        "Data/BakedIn": {'$(embedDir "data")': directory(data),
                         **{f'$(embedFile "{p.relative_to(root).as_posix()}")': literal(p) for p in extras.values()}},
        "Citeproc/Data": {'$(embedDir "citeproc/biblatex-localization")': directory(root / "citeproc/biblatex-localization")},
        "Readers/DocBook": {'$(embedFile "data/docbook-entities.txt")': literal(data / "docbook-entities.txt")},
    }
    for name, replacements in changes.items():
        path = root / "src/Text/Pandoc" / (name + ".hs")
        source = path.read_text()
        for old, new in {**replacements, "import Data.FileEmbed": "import qualified Data.ByteString.Internal as Embedded",
                         "{-# LANGUAGE TemplateHaskell #-}": "{-# LANGUAGE MagicHash #-}"}.items():
            if source.count(old) != 1:
                raise ValueError(f"{path}: expected exactly one occurrence of {old}")
            source = source.replace(old, new)
        path.write_text(source)


if __name__ == "__main__":
    expand(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
