"""Exercise each extracted executable on native Windows ARM64 or Apple Silicon."""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import struct
import subprocess
import tempfile


def check(name, directory):
    windows = platform.system() == "Windows"
    assert platform.machine().lower() in {"aarch64", "arm64"}, platform.machine()
    exe = (directory / (name + (".exe" if windows else ""))).resolve()
    if windows:
        with exe.open("rb") as f:
            assert f.read(2) == b"MZ"
            f.seek(60)
            off, = struct.unpack("<I", f.read(4))
            f.seek(off)
            assert f.read(6) == b"PE\0\0\x64\xaa"
    else:
        assert platform.system() == "Darwin"
        subprocess.run(["lipo", exe, "-verify_arch", "arm64"], check=True)
    env = dict(os.environ, NO_COLOR="1", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "作業 folder"
        root.mkdir()

        def run(*args, data=None, program=exe):
            p = subprocess.run([program, *args], input=data, capture_output=True, cwd=root, env=env, timeout=90)
            if p.returncode:
                raise RuntimeError(f"{args}: {p.returncode}: {(p.stdout + p.stderr)[-2500:]!r}")
            return p.stdout.decode("utf-8").replace("\r\n", "\n")

        if name == "b3sum":
            (root / "検査.txt").write_bytes(b"abc")
            output = run("検査.txt")
            assert output.split()[0] == "6437b3ac38465133ffb63b75273a8db548c558465d79db03fd359c6cd5bd9d85"
            (root / "checks.txt").write_text(output, encoding="utf-8")
            assert "OK" in run("--check", "checks.txt")
        elif name == "git-absorb":
            def git(*args):
                return run(*args, program="git").strip()
            git("init", "-q")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "test@example.invalid")
            git("config", "core.autocrlf", "false")
            git("commit", "--allow-empty", "-qm", "base")
            base = git("rev-parse", "HEAD")
            path = root / "note.txt"
            path.write_bytes(b"blue\n")
            git("add", "note.txt")
            git("commit", "-qm", "add colour")
            path.write_bytes(b"green\n")
            git("add", "note.txt")
            run("--base", base)
            assert git("log", "-1", "--format=%s") == "fixup! add colour"
            assert git("show", "HEAD:note.txt") == "green"
        elif name == "stylua":
            code = 'local  greeting:string="hello"\n'.encode()
            formatted = run("--syntax", "Luau", "-", data=code)
            assert formatted.strip() == 'local greeting: string = "hello"', formatted
            assert run("--syntax", "Luau", "-", data=formatted.encode()) == formatted
        elif name == "fselect":
            (root / "small.txt").write_bytes(b"a")
            (root / "資料.bin").write_bytes(b"abcde")
            assert run("name", "from", ".", "where", "size", "=", "5").strip() == "資料.bin"
        elif name == "topgrade":
            env["TOPGRADE_SKIP_BRKC_NOTIFY"] = "true"
            (root / "test.toml").write_text('[commands]\n"catalog-fixture" = "echo catalog-command"\n', encoding="utf-8")
            out = run("--config", "test.toml", "--only", "custom_commands", "--dry-run")
            assert "catalog-fixture" in out and "catalog-command" in out, out
        elif name == "presenterm":
            (root / "slides.md").write_text("# Sunrise\n\nBlue sky\n\n<!-- end_slide -->\n\n# Sunset\n\nRed sky\n", encoding="utf-8")
            (root / "config.yaml").write_text("export:\n  dimensions:\n    columns: 90\n    rows: 30\n", encoding="utf-8")
            run("--config-file", "config.yaml", "--image-protocol", "ascii-blocks", "--theme", "dark", "--export-html", "--output", "slides.html", "slides.md")
            html = (root / "slides.html").read_text(encoding="utf-8")
            assert "Sunrise" in html and "Sunset" in html, html[:500]
        elif name == "numbat":
            out = run("--no-config", "--no-init", "--color", "never", "-e", "120 km / (2 h) -> m/s")
            assert re.search(r"16\.666[0-9]*|16\.667", out) and "m/s" in out.replace(" ", ""), out
        elif name == "cargo-insta":
            (root / "src/snapshots").mkdir(parents=True)
            (root / "src/lib.rs").touch()
            (root / "Cargo.toml").write_text('[package]\nname="fixture"\nversion="0.1.0"\nedition="2021"\n', encoding="utf-8")
            new = root / "src/snapshots/fixture__record.snap.new"
            new.write_text('---\nsource: src/lib.rs\nexpression: value\n---\ncatalog data\n', encoding="utf-8")
            assert "fixture__record" in run("pending-snapshots")
            run("accept")
            assert not new.exists() and new.with_suffix("").read_text(encoding="utf-8").strip().endswith("catalog data")
        elif name == "vivid":
            out = run("generate", "molokai").strip()
            assert re.search(r"(?:^|:)di=[0-9;]+", out) and "*.rs=" in out, out[:300]
        elif name == "sk":
            output = run("--filter", "grape", data=b"apple\ngrape\nmelon\n")
            assert output.strip() == "grape", output
        else:
            raise ValueError(name)
    print(f"PASS {name}: ARM64 architecture and functional test")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    check(args.project, args.directory)
