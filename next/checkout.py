"""Fetch the exact sources used by the next-port checks into a new directory."""

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

PROJECTS = {
    "flips": ("Sir-Walrus/Flips", "v198", "359d414cff73b3e0400871d3c288a59b36564834"),
    "asar": ("RPGHacker/asar", "v1.91", "6a6dbdaed8cb773e583052ce4f66375bd896c3a1"),
    "superfamiconv": ("Optiroc/SuperFamiconv", "v0.12.0-beta4", "ee30a652c4ec46cb3898f93535e02cf4e6b817c5"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=PROJECTS)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    destination = args.destination.resolve()
    if destination.exists():
        parser.error(f"Destination already exists: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    repo, tag, commit = PROJECTS[args.project]
    with TemporaryDirectory(dir=destination.parent) as temp:
        checkout = Path(temp) / args.project
        subprocess.run(["git", "clone", "--depth", "1", "--branch", tag,
                        f"https://github.com/{repo}.git", str(checkout)], check=True)
        actual = subprocess.check_output(["git", "-C", str(checkout), "rev-parse", "HEAD"], text=True).strip()
        if actual != commit:
            raise SystemExit(f"{repo} {tag} resolved to {actual}, expected {commit}")
        checkout.rename(destination)
    print(f"{destination} ({commit})")


if __name__ == "__main__":
    main()
