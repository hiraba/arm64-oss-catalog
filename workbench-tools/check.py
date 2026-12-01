"""Run an isolated operation using the executable extracted from a release ZIP."""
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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def check(project, exe, work):
    env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), APPDATA=str(work),
               LOCALAPPDATA=str(work), XDG_CONFIG_HOME=str(work), PACK_HOME=str(work / "pack"),
               NO_COLOR="1", AWS_EC2_METADATA_DISABLED="true")
    def write(name, content):
        path = work / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content, encoding="utf-8")
        return path

    def run(*args, stdin="", expect="", codes=(0,)):
        proc = subprocess.run([exe, *args], cwd=work, env=env, input=stdin, encoding="utf-8",
                              errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        if proc.returncode not in codes or expect.lower() not in proc.stdout.lower():
            raise RuntimeError(f"{args}: exit {proc.returncode}\n{proc.stdout[:3000]}")
        return proc.stdout

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=work, env=env, text=True).strip()

    if project == "aws-iam-authenticator":
        run("init", "-i", "catalog")
        assert "certificate-authority-data:" in (work / "aws-iam-authenticator.kubeconfig").read_text()
    elif project == "certigo":
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-keyout", "key.pem", "-out", "cert.pem", "-subj", "/CN=catalog.local"],
                       cwd=work, check=True, capture_output=True)
        run("dump", "cert.pem", expect="catalog.local")
    elif project == "certstrap":
        run("init", "--common-name", "Catalog", "--passphrase", "local-test")
        assert "BEGIN CERTIFICATE" in (work / "out/Catalog.crt").read_text()
    elif project == "cfv":
        write("fixture.json", '{"catalog": true}')
        run("format", "--fix", "fixture.json")
        run("check", "fixture.json")
        write("fixture.json", '{"bad": }')
        run("check", "fixture.json", expect="fixture.json", codes=(1,))
    elif project == "cheat":
        write("sheets/sample", "echo native catalog")
        conf = write("conf.yml", "editor: vi\ncolorize: false\ncheatpaths:\n  - name: test\n    path: " +
                     json.dumps((work / "sheets").as_posix()) + "\n    readonly: true\n")
        env["CHEAT_CONFIG_PATH"] = str(conf)
        run("sample", expect="echo native catalog")
    elif project == "coredns":
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        write("Corefile", f".:{port} {{\n bind 127.0.0.1\n hosts {{\n 192.0.2.17 catalog.test\n }}\n}}\n")
        proc = subprocess.Popen([exe, "-conf", "Corefile"], cwd=work, env=env)
        try:
            query = bytes.fromhex("cafe01000001000000000000") + b"\x07catalog\x04test\x00\x00\x01\x00\x01"
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
                client.settimeout(0.5)
                deadline = time.monotonic() + 30
                while time.monotonic() < deadline:
                    if proc.poll() is not None:
                        raise RuntimeError(f"CoreDNS exited during startup: {proc.returncode}")
                    client.sendto(query, ("127.0.0.1", port))
                    try:
                        reply = client.recv(4096)
                    except TimeoutError:
                        continue
                    except ConnectionResetError:
                        # Windows reports an ICMP port-unreachable immediately during startup.
                        time.sleep(0.2)
                        continue
                    assert reply[:2] == query[:2] and reply.endswith(socket.inet_aton("192.0.2.17"))
                    break
                else:
                    raise RuntimeError("No DNS answer from CoreDNS")
        finally:
            proc.terminate()
            proc.wait(timeout=10)
    elif project == "ctop":
        run("-s", "catalog-invalid", expect="invalid sort field", codes=(0, 1))
    elif project == "datree":
        run("config", "set", "token", "catalog-test")
        run("config", "get", "token", expect="catalog-test")
    elif project == "ethr":
        with ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                run("-x", f"127.0.0.1:{server.server_port}", "-p", "tcp", "-t", "pi", "-d", "2s", "-no", expect="127.0.0.1")
            finally:
                server.shutdown()
    elif project == "f2":
        write("sample-old.txt", "arm")
        run("-f", "old", "-r", "new", "-x")
        assert (work / "sample-new.txt").read_text() == "arm"
    elif project == "geoipupdate":
        write("input.conf", "AccountID not-a-number\n")
        run("-f", "input.conf", expect="invalid account ID", codes=(1,))
    elif project in ("git-sizer", "gitomatic"):
        git("init", "-q")
        write("sample.txt", "catalog")
        if project == "git-sizer":
            git("add", "sample.txt")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-qm", "sample")
            run("--json", "--json-version=2", expect="uniqueCommitCount")
        else:
            proc = subprocess.Popen([exe, "-username", "test", "-pull=false", "-interval", "1s", "."],
                                    cwd=work, env=env)
            try:
                for _ in range(100):
                    if subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=work,
                                      capture_output=True).returncode == 0:
                        break
                    if proc.poll() is not None:
                        raise RuntimeError("gitomatic terminated before committing")
                    time.sleep(0.1)
                assert git("show", "HEAD:sample.txt") == "catalog"
            finally:
                proc.terminate()
                proc.wait(timeout=10)
    elif project == "gotify-cli":
        messages = []
        class Receiver(BaseHTTPRequestHandler):
            def do_POST(self):
                messages.append(self.rfile.read(int(self.headers["Content-Length"])))
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"id":1,"message":"catalog"}')
        with ThreadingHTTPServer(("127.0.0.1", 0), Receiver) as server:
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                run("push", "--url", f"http://127.0.0.1:{server.server_port}", "--token", "fixture", "catalog")
                assert len(messages) == 1 and b"catalog" in messages[0]
            finally:
                server.shutdown()
    elif project == "ghz":
        write("example.proto", 'syntax="proto3"; package local; message Empty {} service Echo { rpc Ping(Empty) returns (Empty); }')
        run("--insecure", "--proto", "example.proto", "--call", "local.Echo.Missing", "-n", "1",
            "127.0.0.1:1", expect="Missing", codes=(1,))
    elif project == "kapp":
        run("deploy-config", expect="kapp.k14s.io")
    elif project == "kubent":
        write("ingress.yaml", "apiVersion: extensions/v1beta1\nkind: Ingress\nmetadata:\n  name: catalog-ingress\n")
        run("--cluster=false", "--helm3=false", "-t", "1.25.0", "-f", "ingress.yaml", "-o", "json", expect="catalog-ingress")
    elif project == "ls-lint":
        write(".ls-lint.yml", "ls:\n  .txt: snake_case\n")
        write("badName.txt", "invalid")
        run(expect="badName", codes=(1,))
    elif project == "mob":
        env["MOB_NEXT_STAY"] = "false"
        run("config", expect="MOB_NEXT_STAY=false")
    elif project == "opa":
        assert run("eval", "-f", "raw", "sum([20, 22])").strip() == "42"
    elif project == "pack":
        run("config", "pull-policy", "never")
        run("config", "pull-policy", expect="never")
    elif project == "pdfcpu":
        objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                   b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 300] /Resources << >> >>"]
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = []
        for number, obj in enumerate(objects, 1):
            offsets.append(len(pdf))
            pdf.extend(f"{number} 0 obj\n".encode() + obj + b"\nendobj\n")
        start = len(pdf)
        pdf.extend(b"xref\n0 4\n0000000000 65535 f \n")
        for offset in offsets:
            pdf.extend(f"{offset:010} 00000 n \n".encode())
        pdf.extend(f"trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n{start}\n%%EOF\n".encode())
        (work / "sample.pdf").write_bytes(pdf)
        run("validate", "-c", "disable", "sample.pdf")
        run("merge", "-c", "disable", "merged.pdf", "sample.pdf", "sample.pdf")
        run("info", "-c", "disable", "merged.pdf", expect="Page count: 2")
    elif project == "pgroll":
        write("migrate.sql", "CREATE TABLE catalog (id integer);")
        run("convert", "--json", "migrate.sql", expect="catalog")
    elif project == "pgstream":
        run("completion", "powershell", expect="Register-ArgumentCompleter")
    elif project == "rain":
        write("stack.yml", "Resources:\n  CatalogBucket:\n    Type: AWS::S3::Bucket\n")
        obj = json.loads(run("fmt", "-j", "stack.yml"))
        assert obj["Resources"]["CatalogBucket"]["Type"] == "AWS::S3::Bucket"
    elif project == "tflint":
        write("main.tf", 'terraform { required_version = ">= 1.0" }\n')
        assert json.loads(run("--format=json"))["errors"] == []
    elif project == "tfswitch":
        write(".terraform-version", "1.6.4\n")
        run("--show-required", expect="1.6.4")
    elif project == "velero":
        run("client", "config", "set", "namespace=catalog-backups")
        run("client", "config", "get", expect="catalog-backups")
    elif project == "wuzz":
        run("--help", expect="Load request")
    elif project == "xq":
        run("-x", "//city", stdin="<root><city>Tokyo</city></root>", expect="Tokyo")
    else:
        raise ValueError(project)


def main():
    project, directory = sys.argv[1:]
    exe = (Path(directory) / (project + ".exe")).resolve()
    if platform.system() != "Windows" or platform.machine().lower() not in ("arm64", "aarch64"):
        raise RuntimeError("Use a native Windows ARM64 runner")
    with exe.open("rb") as stream:
        header = stream.read(64)
        assert header[:2] == b"MZ"
        stream.seek(struct.unpack_from("<I", header, 60)[0])
        assert stream.read(6) == b"PE\0\0\x64\xaa"
    with tempfile.TemporaryDirectory() as tmp:
        check(project, exe, Path(tmp))


if __name__ == "__main__":
    main()
