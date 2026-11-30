"""Rebuild a Windows-native GHC Pandoc kit with verified local Cabal packages."""
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys


def main(kit, packages, output):
    if os.name != "nt" or platform.machine().lower() not in ("arm64", "aarch64"):
        raise SystemExit("This recipe requires native Windows ARM64 and the recorded GHC/Cabal toolchain.")
    receipt = json.loads((kit / "materials.json").read_bytes())
    project = kit / receipt["local"]["pandoc-3.14"]
    cabal = shutil.which("cabal")
    ghc = shutil.which("ghc")
    if not cabal or not ghc:
        raise SystemExit("Add the producing Cabal, GHC and companion C toolchain to PATH.")
    for program, expected in [(ghc, receipt["compiler-id"].removeprefix("ghc-")),
                              (cabal, receipt["cabal-version"])]:
        actual = subprocess.check_output([program, "--numeric-version"], text=True).strip()
        if actual != expected:
            raise SystemExit(f"{program} version {actual}; expected {expected}")

    # Reuse all flags, allow-newer rules and local patch directories captured by the producer.
    # Imported project paths resolve against the captured Pandoc tree, including sibling packages.
    lines = ["import: cabal.project"]
    if (project / "cabal.project.local").exists():
        original = (project / "cabal.project.local").read_text(encoding="utf-8")
        # The original map path refers to the builder's work directory; use a fresh path here.
        replacement = "-optl-Wl,-Map," + (output.parent / "pandoc-link.map").as_posix()
        original = re.sub(r'-optl-Wl,-Map,[^"\r\n]+?(?=["\r\n])', lambda _: replacement, original)
        (project / "release-native.local").write_text(original, encoding="utf-8")
        lines.append("import: release-native.local")
    lines.extend(["active-repositories: :none", "packages:"])
    # The producer can have several in-tree Cabal components. List directories only once.
    dirs = {kit / p for p in receipt["local"].values()}
    dirs.update(p for p in packages.iterdir() if p.is_dir())
    for path in sorted(dirs):
        lines.append("  " + json.dumps(path.as_posix(), ensure_ascii=False))
    # Local Hackage tarballs are pinned by version and Cabal revision. Reuse the
    # producing solver's automatic and manual flag choices as well.
    for name, flags in receipt.get("native-package-flags", {}).items():
        if flags:
            lines.extend(["package " + name, "  flags: " + " ".join(
                ("+" if enabled else "-") + flag for flag, enabled in sorted(flags.items()))])
    offline = project / "release-offline.project"
    offline.write_text("\n".join(lines) + "\n", encoding="utf-8")
    target = "pandoc-cli:exe:pandoc"
    opts = ["--project-file=" + str(offline), "--with-compiler=" + ghc,
            "--builddir=" + str(output.parent / "build"), *receipt["native-cabal-options"]]
    # Private empty cache and store ensure this build cannot consume old installed Hackage packages.
    env = os.environ.copy()
    env["CABAL_DIR"] = str(output.parent / "empty-cabal")
    subprocess.run([cabal, "build", "--offline", *opts, target], cwd=project, env=env, check=True)
    exe = Path(subprocess.check_output([cabal, "list-bin", *opts, target], cwd=project, env=env, text=True).strip())
    shutil.copyfile(exe, output)
    if "post-link" in receipt:
        post = receipt["post-link"]
        if post["tool"] != "build/native-builder/utf8-manifest.py":
            raise SystemExit("Unrecognized native post-link tool")
        tool = kit / post["tool"]
        subprocess.run([sys.executable, tool, "apply", output], check=True)
        subprocess.run([sys.executable, tool, "check", output], check=True)


if __name__ == "__main__":
    main(*(Path(a).resolve() for a in sys.argv[1:]))
