"""Download and checksum the public packages for one acceptance-test group."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess

from package import GROUPS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=[*GROUPS, "all"])
    parser.add_argument("release")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    repo = "hiraba/arm64-oss-catalog"
    command = ["gh", "release", "download", "--repo", repo, "--dir", directory]
    suffix = "-windows-arm64.zip" if os.name == "nt" else "-macos-arm64.tar.gz"
    groups = GROUPS if args.group == "all" else [args.group]
    names = [p + suffix for group in groups for p in GROUPS[group]]
    for name in ["SHA256SUMS", *names]:
        command.extend(["--pattern", name])
    subprocess.run([*command, "--", args.release], check=True)
    checksums = {}
    for line in (directory / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, filename = line.split("  ", 1)
        checksums[filename] = digest
    for name in names:
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != checksums[name]:
            raise ValueError(f"Incorrect digest for {name}")
        print(f"Verified public download: {name}")


if __name__ == "__main__":
    main()
