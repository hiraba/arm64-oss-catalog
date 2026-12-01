"""Run a native, isolated acceptance test against an extracted catalog binary."""
import json
import os
from pathlib import Path
import platform
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import xml.etree.ElementTree as ET


def architecture(exe):
    if platform.machine().lower() not in {"arm64", "aarch64"}:
        raise RuntimeError("ARM64 hardware required")
    with exe.open("rb") as f:
        header = f.read(64)
        if os.name == "nt":
            assert header[:2] == b"MZ"
            f.seek(struct.unpack_from("<I", header, 60)[0])
            assert f.read(6) == b"PE\0\0\x64\xaa"
        else:
            assert header[:8] == bytes.fromhex("cffaedfe0c000001")


def dns_reply(sock):
    question, peer = sock.recvfrom(4096)
    end = question.index(b"\0", 12) + 5
    answer = bytes.fromhex("c00c000100010000003c0004c000022a")
    sock.sendto(question[:2] + bytes.fromhex("81800001000100000000") + question[12:end] + answer, peer)


def check(name, exe, work):
    env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), XDG_CONFIG_HOME=str(work),
               XDG_RUNTIME_DIR=str(work), XDG_DATA_HOME=str(work), TEMP=str(work), TMP=str(work),
               APPDATA=str(work), LOCALAPPDATA=str(work), TERM="xterm", NO_COLOR="1", GOWORK="off",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
               GOPROXY="off", GOTOOLCHAIN="local", SKATE_STORE=str(work / "store"))
    # Windows resolves known folders relative to the active profile.
    if os.name == "nt":
        for key, subdir in [("APPDATA", "Roaming"), ("LOCALAPPDATA", "Local")]:
            folder = work / "AppData" / subdir
            folder.mkdir(parents=True, exist_ok=True)
            env[key] = str(folder)
        if name != "lf":
            scratch = work / "temp"
            scratch.mkdir()
            env.update(TEMP=str(scratch), TMP=str(scratch))
    def run(*args, stdin="", tool=exe, status=0):
        result = subprocess.run([str(tool), *map(str, args)], cwd=work, env=env, input=stdin,
                                creationflags=subprocess.CREATE_NEW_CONSOLE if name == "peco" and os.name == "nt" else 0,
                                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=150)
        if result.returncode != status:
            raise RuntimeError(f"{args}: exit {result.returncode}: {result.stdout} {result.stderr}")
        return result.stdout + (result.stderr if status else "")

    def put(file, contents):
        (work / file).write_text(contents, encoding="utf-8")

    if name in {"hub", "bit", "git-wt"}:
        run("init", "-q", "-b", "main", tool="git")
        run("-c", "user.name=Catalog", "-c", "user.email=test@example.invalid",
            "commit", "--allow-empty", "-qm", "fixture", tool="git")
        if name == "hub":
            run("remote", "add", "origin", "https://github.com/example/catalog.git", tool="git")
            assert run("browse", "-u", "--", "issues").strip() == "https://github.com/example/catalog/issues"
        elif name == "bit":
            assert run("rev-parse", "HEAD").strip() == run("rev-parse", "HEAD", tool="git").strip()
        else:
            run("feature-catalog")
            assert "refs/heads/feature-catalog" in run("worktree", "list", "--porcelain", tool="git")
    elif name == "envsubst":
        env["CATALOG_CITY"] = "Tokyo"
        assert run(stdin="${CATALOG_CITY}/${CATALOG_MISSING:-ok}") == "Tokyo/ok"
    elif name == "glow":
        assert "Catalog heading" in run("-", stdin="# Catalog heading\n\nText\n")
    elif name == "gum":
        assert run("join", "--horizontal", "left", "right").strip() == "leftright"
    elif name == "freeze":
        run("--language", "go", "-o", "code.svg", stdin="package main\nfunc main() {}\n")
        svg = ET.parse(work / "code.svg").getroot()
        assert svg.tag.endswith("}svg") and svg.get("width") and len(svg) > 0
    elif name == "goawk":
        assert run("{s += $2} END {print s}", stdin="x 13\ny 29\n").strip() == "42"
    elif name == "shfmt":
        assert run("-i", "2", stdin="if true;then\necho ok\nfi\n") == "if true; then\n  echo ok\nfi\n"
    elif name in {"gofumpt", "goimports-reviser", "staticcheck", "mockgen"}:
        put("go.mod", "module example.com/catalog\n\ngo 1.23\n")
        if name == "gofumpt":
            assert "func Answer() int { return 42 }" in run(stdin="package demo\nfunc Answer()int{return 42}\n")
        elif name == "goimports-reviser":
            put("sample.go", 'package demo\nimport ("os";"fmt")\nfunc Show(){fmt.Fprintln(os.Stdout, 42)}\n')
            run("-format", "sample.go")
            assert '"fmt"\n\t"os"' in (work / "sample.go").read_text()
        elif name == "mockgen":
            put("source.go", "package demo\ntype Reader interface { Read() int }\n")
            run("-source=source.go", "-destination=mock.go", "-package=demo")
            mock = (work / "mock.go").read_text()
            assert "func (m *MockReader) Read() int" in mock and "EXPECT()" in mock
        else:
            put("demo.go", "package demo\nfunc unused() {}\n")
            diagnostic = run("-checks=U1000", "./...", status=1)
            assert "U1000" in diagnostic, diagnostic
            put("demo.go", "package demo\nfunc Answer() int { return 42 }\n")
            run("-checks=U1000", "./...")
    elif name in {"jp", "jj", "dasel"}:
        args = {"jp": ["rows[1].n"], "jj": ["rows.1.n"], "dasel": ["-i", "yaml", "-o", "json", "rows[1].n"]}
        assert json.loads(run(*args[name], stdin='{"rows":[{"n":1},{"n":42}]}\n')) == 42
    elif name == "minify":
        assert run("--type", "css", stdin="p { color: red; }").strip() == "p{color:red}"
    elif name == "restic":
        env.update(RESTIC_REPOSITORY=str(work / "repo"), RESTIC_PASSWORD="catalog-fixture")
        run("init")
        put("fixture.txt", "native backup\n")
        run("backup", "fixture.txt")
        run("restore", "latest", "--target", "restored")
        restored, = (work / "restored").rglob("fixture.txt")
        assert restored.read_text() == "native backup\n"
    elif name == "lf":
        process = subprocess.Popen([exe, "-server"], env=env, cwd=work, stdin=subprocess.DEVNULL)
        try:
            for _ in range(80):
                if (work / "lf.sock").exists():
                    break
                time.sleep(0.1)
            assert run("-remote", "list").strip() == ""
            run("-remote", "quit!")
            assert process.wait(timeout=10) == 0
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
    elif name == "horcrux":
        payload = bytes(range(256)) * 4
        (work / "sample.bin").write_bytes(payload)
        run("-n", "3", "-t", "2", "split", "sample.bin")
        parts = sorted(work.glob("*.horcrux"))
        assert len(parts) == 3
        parts[0].unlink()
        (work / "sample.bin").unlink()
        run("bind")
        assert (work / "sample.bin").read_bytes() == payload
        (work / "sample.bin").unlink()
        (work / "pieces").mkdir()
        for fragment in parts[1:]:
            fragment.rename(work / "pieces" / fragment.name)
        run("bind", "pieces")
        assert (work / "sample.bin").read_bytes() == payload
    elif name == "go-junit-report":
        root = ET.fromstring(run(stdin="=== RUN   TestCatalog\n--- PASS: TestCatalog (0.00s)\nPASS\nok  \texample.com/demo\t0.001s\n"))
        assert root.find(".//testcase[@name='TestCatalog']") is not None
    elif name == "peco":
        assert run("--select-all", stdin="alpha\nbeta\n").splitlines() == ["alpha", "beta"]
    elif name == "sequin":
        decoded = run(stdin="\x1b[31mred\x1b[0m")
        assert "foreground color: Red" in decoded and "Text red" in decoded
    elif name == "skate":
        run("set", "catalog", "native")
        assert run("get", "catalog").strip() == "native"
        run("delete", "catalog")
        assert "catalog" not in run("list")
    elif name == "mani":
        put("mani.yaml", "projects:\n  catalog-demo:\n    path: .\n    desc: ARM fixture\n")
        assert "catalog-demo" in run("-c", "mani.yaml", "list", "projects")
    elif name == "k3d":
        run("config", "init", "-o", "cluster.yaml")
        config = (work / "cluster.yaml").read_text()
        assert "kind: Simple" in config and "servers: 1" in config and "image:" in config
    elif name == "gomplate":
        put("fixture.json", '{"name":"Catalog"}')
        assert run("-d", "data=fixture.json", "-i", '{{ (ds "data").name }}').strip() == "Catalog"
    elif name == "vhs":
        run("new", "demo.tape")
        assert "Type" in (work / "demo.tape").read_text()
        run("validate", "demo.tape")
    elif name == "doggo":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(("127.0.0.1", 0))
            sock.settimeout(15)
            thread = threading.Thread(target=dns_reply, args=(sock,), daemon=True)
            thread.start()
            out = run("catalog.test", "A", f"@127.0.0.1:{sock.getsockname()[1]}")
            thread.join(5)
            assert "192.0.2.42" in out
    elif name == "mc":
        put("in.txt", "local copy\n")
        run("--config-dir", "config", "cp", "in.txt", "out.txt")
        assert (work / "out.txt").read_text() == "local copy\n"
    else:
        raise ValueError(name)


if __name__ == "__main__":
    name, folder = sys.argv[1:]
    exe = Path(folder).resolve() / (name + (".exe" if os.name == "nt" else ""))
    architecture(exe)
    with tempfile.TemporaryDirectory() as temp:
        check(name, exe, Path(temp))
    print(f"PASS {name} ({platform.system()} ARM64)")
