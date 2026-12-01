"""Native acceptance tests using temporary files and loopback services."""
from contextlib import closing, contextmanager
import email
import email.utils
import hashlib
import http.server
import json
import os
from pathlib import Path
import platform
import shutil
import socket
import socketserver
import sqlite3
import struct
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET
import zlib


def architecture(exe):
    assert platform.machine().lower() in {"arm64", "aarch64"}
    with exe.open("rb") as f:
        header = f.read(64)
        if os.name == "nt":
            assert header[:2] == b"MZ"
            f.seek(struct.unpack_from("<I", header, 60)[0])
            assert f.read(6) == b"PE\0\0\x64\xaa"
        else:
            assert header[:8] == bytes.fromhex("cffaedfe0c000001")


@contextmanager
def listener(server_class, handler):
    with server_class(("127.0.0.1", 0), handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def get_page(port, path="/"):
    for _ in range(100):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=1) as response:
                return response.read()
        except OSError:
            time.sleep(0.1)
    raise TimeoutError(f"Local service did not serve {path}")


def png():
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))
    rows = b"".join(b"\0" + bytes(v for x in range(64) for v in (x*4, y*4, (x^y)*4)) for y in range(64))
    return (bytes.fromhex("89504e470d0a1a0a") + chunk(b"IHDR", struct.pack(">IIBBBBB",64,64,8,2,0,0,0))
            + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


class SMTP(socketserver.StreamRequestHandler):
    def handle(self):
        send = lambda text: self.wfile.write((text+"\r\n").encode())
        send("220 local test mail")
        while line := self.rfile.readline():
            command = line.split(None, 1)[0].upper()
            if command == b"EHLO":
                send("250-local"); send("250 AUTH PLAIN LOGIN")
            elif command == b"AUTH":
                send("235 2.7.0 OK")
            elif command == b"DATA":
                send("354 ready")
                body = bytearray()
                while line := self.rfile.readline():
                    if line == b".\r\n":
                        break
                    body.extend(line)
                self.server.message = email.message_from_bytes(bytes(body))
                send("250 queued")
            elif command == b"QUIT":
                send("221 bye")
                return
            else:
                send("250 OK")


class H2Peer(socketserver.StreamRequestHandler):
    """Accept an HTTP/2 connection for grpcui's local proto-driven discovery."""
    def handle(self):
        if self.rfile.read(24) != b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n":
            return
        self.wfile.write(bytes.fromhex("000000040000000000"))
        while hdr := self.rfile.read(9):
            if len(hdr) != 9:
                return
            self.rfile.read(int.from_bytes(hdr[:3], "big"))
            if hdr[3:5] == bytes([4,0]):
                self.wfile.write(bytes.fromhex("000000040100000000"))


class Discovery(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        def pod(name, uid):
            return {"apiVersion":"v1","kind":"Pod","metadata":{"name":name,"namespace":"default","uid":uid}}
        parent = pod("parent", "a")
        child = pod("child", "b")
        child["metadata"]["ownerReferences"] = [{"apiVersion":"v1","kind":"Pod","name":"parent","uid":"a"}]
        endpoints = {
            "/api":{"kind":"APIVersions","versions":["v1"]},
            "/apis":{"kind":"APIGroupList","apiVersion":"v1","groups":[]},
            "/api/v1":{"kind":"APIResourceList","groupVersion":"v1","resources":[{
                "name":"pods","singularName":"pod","namespaced":True,"kind":"Pod","verbs":["list","get"]}]},
            "/api/v1/namespaces/default/pods/parent":parent,
            "/api/v1/namespaces/default/pods":{"kind":"PodList","apiVersion":"v1","items":[parent,child]},
            "/api/v1/pods":{"kind":"PodList","apiVersion":"v1","items":[parent,child]},
        }
        value = endpoints.get(self.path.split("?")[0])
        if value is None:
            self.send_error(404)
            return
        body = json.dumps(value).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def check(name, exe, work):
    scratch = work/"temp"
    scratch.mkdir()
    env = dict(os.environ, HOME=str(work), USERPROFILE=str(work), TMP=str(scratch), TEMP=str(scratch),
               TMPDIR=str(scratch), XDG_CONFIG_HOME=str(work/"config"), XDG_DATA_HOME=str(work/"data"),
               APPDATA=str(work/"AppData/Roaming"), LOCALAPPDATA=str(work/"AppData/Local"),
               KUBECONFIG=str(work/"kubeconfig"), GOTOOLCHAIN="local", GOWORK="off", GOPROXY="off",
               GIT_CONFIG_GLOBAL=os.devnull, NO_COLOR="1", NO_PROXY="127.0.0.1,localhost")
    for k in ("APPDATA","LOCALAPPDATA","XDG_CONFIG_HOME","XDG_DATA_HOME"):
        Path(env[k]).mkdir(parents=True, exist_ok=True)
    def put(path, data):
        out=work/path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(data, encoding="utf-8")
    def run(*args, stdin=None, tool=exe, status=0):
        proc=subprocess.run([str(tool), *map(str,args)],cwd=work,env=env,input=stdin,stdin=subprocess.DEVNULL if stdin is None else None,text=True,encoding="utf-8",
                            errors="replace",capture_output=True,timeout=100)
        output=proc.stdout+proc.stderr
        if proc.returncode != status:
            raise RuntimeError(f"{args} returned {proc.returncode}: {output}")
        return output
    @contextmanager
    def service(*args):
        with (work/"service.log").open("wb") as log:
            proc=subprocess.Popen([exe,*map(str,args)],cwd=work,env=env,stdout=log,stderr=log)
            try:
                yield
            except Exception:
                print((work/"service.log").read_text(errors="replace"),file=sys.stderr)
                raise
            finally:
                proc.terminate()
                proc.wait(timeout=10)
    if name in {"kind","kubectl-foreach"}:
        program="docker" if name=="kind" else "kubectl"
        put("provider.go", '''package main
import ("fmt";"os";"strings")
func main() {
 args := strings.Join(os.Args[1:], " ")
 switch {
 case strings.HasPrefix(args,"ps -a --filter label=io.x-k8s.kind.cluster"):
  fmt.Println("catalog-a\\ncatalog-a\\ncatalog-b")
 case args=="config get-contexts -o=name": fmt.Println("east\\nwest")
 case strings.Contains(args,"east"): fmt.Println("matched-east")
 default: fmt.Fprintln(os.Stderr,args); os.Exit(2)
 }
}
''')
        run("build","-o",str(work/(program+(".exe" if os.name=="nt" else ""))),"provider.go",tool="go")
        env["PATH"] = str(work)+os.pathsep+env["PATH"]
        if name=="kind":
            env["KIND_EXPERIMENTAL_PROVIDER"]="docker"
            out=run("get","clusters")
            assert out.count("catalog-a")==1 and "catalog-b" in out, out
        else:
            out=run("-q","east","--","get","pods")
            assert "matched-east" in out and "west" not in out, out
    elif name=="kubectl-tree":
        with listener(http.server.ThreadingHTTPServer, Discovery) as srv:
            endpoint=f"http://127.0.0.1:{srv.server_port}"
            put("kubeconfig",json.dumps({"apiVersion":"v1","kind":"Config","clusters":[{"name":"local","cluster":{"server":endpoint}}],
                "contexts":[{"name":"local","context":{"cluster":"local","namespace":"default"}}],"current-context":"local","users":[]}))
            out=run("pod","parent")
            assert "parent" in out and "child" in out,out
    elif name=="kompose":
        put("compose.yaml","services:\n  web:\n    image: nginx:alpine\n    ports: [\"8080:80\"]\n")
        out=run("-f","compose.yaml","convert","--stdout")
        assert "Deployment" in out and "nginx:alpine" in out and "Service" in out
    elif name=="krew":
        env["KREW_ROOT"]=str(work/"krew")
        (work/"krew/index/default").mkdir(parents=True)
        run("init","-q","krew/index/default",tool="git")
        put("krew/receipts/catalog.yaml","apiVersion: krew.googlecontainertools.github.com/v1alpha2\nkind: Plugin\nmetadata:\n  name: catalog\nspec:\n  version: v1.0.0\n")
        assert "catalog" in run("list")
    elif name=="kubeval":
        put("master-standalone/configmap-v1.json",'{"type":"object","required":["data"]}')
        put("map.yaml","apiVersion: v1\nkind: ConfigMap\nmetadata: {name: demo}\ndata: {a: b}\n")
        class Schema(http.server.SimpleHTTPRequestHandler):
            def __init__(self,*args,**kw):super().__init__(*args,directory=str(work),**kw)
            def log_message(self,*_):pass
        with listener(http.server.ThreadingHTTPServer, Schema) as srv:
            args=("--schema-location",f"http://127.0.0.1:{srv.server_port}","map.yaml")
            assert "PASS" in run(*args)
            put("map.yaml","apiVersion: v1\nkind: ConfigMap\nmetadata: {name: demo}\n")
            assert "data" in run(*args,status=1)
    elif name=="kubeseal":
        # Exercise key generation and certificate serialization without a cluster.
        key=work/"tls.key";cert=work/"tls.crt"
        run("req","-x509","-newkey","rsa:2048","-nodes","-keyout",key,"-out",cert,"-subj","/CN=catalog","-days","1",tool="openssl")
        secret='{"apiVersion":"v1","kind":"Secret","metadata":{"name":"demo","namespace":"default"},"data":{"sample":"aGVsbG8="}}'
        sealed=run("--cert",cert,"--format","json",stdin=secret)
        assert json.loads(sealed)["spec"]["encryptedData"]["sample"]!="aGVsbG8="
        plain=run("--recovery-unseal","--recovery-private-key",key,"--format","json",stdin=sealed)
        assert json.loads(plain)["data"]["sample"]=="aGVsbG8="
    elif name=="tk":
        put("data.jsonnet",'{ answer: 6*7 }')
        run("fmt","data.jsonnet")
        formatted=(work/"data.jsonnet").read_text()
        assert "6 * 7" in formatted,formatted
    elif name=="jb":
        run("init")
        d=json.loads((work/"jsonnetfile.json").read_text())
        assert d["version"]==1 and d["dependencies"]==[]
    elif name=="polaris":
        put("pod.yaml","apiVersion: v1\nkind: Pod\nmetadata: {name: catalog}\nspec:\n  containers:\n    - {name: app, image: nginx:latest}\n")
        run("audit","--audit-path","pod.yaml","--format","json","--output-file","audit.json")
        report=json.loads((work/"audit.json").read_text())
        assert "catalog" in json.dumps(report) and "Results" in report
    elif name in {"tbls","dbmate"}:
        (work/"database").mkdir()
        db=work/"database/catalog.sqlite3"
        if name=="dbmate":
            put("db/migrations/20260101000000_add.sql","-- migrate:up\nCREATE TABLE catalog_item(id integer);\n-- migrate:down\nDROP TABLE catalog_item;\n")
            env["DATABASE_URL"]="sqlite:database/catalog.sqlite3"
            run("--no-dump-schema","up")
        else:
            with closing(sqlite3.connect(db)) as c, c:c.execute("CREATE TABLE catalog_item(id integer)")
            assert "catalog_item" in run("ls","--dsn","sqlite://database/catalog.sqlite3")
        with closing(sqlite3.connect(db)) as c, c:
            assert c.execute("SELECT count(*) FROM sqlite_master WHERE name='catalog_item'").fetchone()==(1,)
    elif name=="trdsql":
        put("sales.csv","v\n17\n25\n")
        assert run("-ih","SELECT SUM(v) FROM sales.csv").strip()=="42"
    elif name=="s":
        out=run("-o","-p","google","catalog","sample")
        assert "google." in out and "catalog" in out and "sample" in out
    elif name=="triangle":
        (work/"image.png").write_bytes(png())
        run("-in","image.png","-out","image.svg")
        svg=ET.parse(work/"image.svg").getroot()
        assert svg.tag.endswith("svg") and len(list(svg.iter()))>5
    elif name=="tile38-server":
        port=free_port()
        with service("-h","127.0.0.1","-p",port,"-d","store"):
            for _ in range(100):
                try:
                    conn=socket.create_connection(("127.0.0.1",port),timeout=1);break
                except OSError:time.sleep(0.1)
            else:raise TimeoutError("Tile38 startup")
            with conn,conn.makefile("rb") as reader:
                conn.sendall(b"SET catalog one POINT 35 139\r\n")
                assert b"ok" in reader.readline().lower()
                conn.sendall(b"GET catalog one POINT\r\n")
                # GET POINT returns a RESP array of two bulk strings.
                assert reader.readline()==b"*2\r\n"
                coords=[]
                for _ in range(2):
                    size=reader.readline()
                    assert size.startswith(b"$"),size
                    coords.append(float(reader.read(int(size[1:]))))
                    assert reader.read(2)==b"\r\n"
                assert coords==[35,139],coords
    elif name=="gotestfmt":
        put("go.mod","module example.com/catalog\n\ngo 1.23\n")
        put("demo_test.go",'package catalog\nimport "testing"\nfunc TestCatalog(t *testing.T) { t.Log("catalog fixture") }\n')
        log=run("test","-json","-v",".",tool="go")
        rendered=run("-ci","github",stdin=log)
        assert "example.com/catalog" in rendered and "TestCatalog" in rendered,rendered
    elif name=="runn":
        put("plan.yml","desc: arithmetic\nsteps:\n  - test: 6 * 7 == 42\n")
        out=run("run","--format","json","plan.yml")
        assert json.loads(out)["total"]==1, out
    elif name=="pt":
        put("docs/sample.txt","hello catalog\n")
        assert "hello catalog" in run("catalog","docs")
    elif name=="pup":
        assert run("li:nth-child(2) text{}",stdin="<ul><li>one</li><li>two</li></ul>").strip()=="two"
    elif name=="modd":
        assert run("--exec","echo catalog-modified").strip()=="catalog-modified"
    elif name=="devd":
        put("note.txt","local dev server")
        port=free_port()
        with service("--address","127.0.0.1","--port",port,"."):
            assert get_page(port,"/note.txt")==b"local dev server"
    elif name=="melt":
        # This public upstream test key and BIP39 vector are shipped in the source archive.
        with tarfile.open(exe.parent/"source/upstream.tar.gz") as archive:
            fixture=archive.extractfile("cmd/melt/testdata/id_ed25519").read()
        (work/"sample").write_bytes(fixture)
        expected=("alter gap broom kitten orient over settle work honey rule coach system "
                  "wage effort mask void solid devote divert quarter quote broccoli jaguar lady")
        assert run("sample").strip()==expected
    elif name=="chamber":
        out=run("-b","null","exec","catalog","--",sys.executable,"-c","print(6*7)")
        assert "42" in out
    elif name=="soft":
        env["SOFT_SERVE_DATA_PATH"]=str(work/"soft-data")
        run("admin","migrate")
        files=[p for p in work.rglob("*") if p.is_file() and p.open("rb").read(16)==b"SQLite format 3\0"]
        assert files
        with closing(sqlite3.connect(files[0])) as c:assert c.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]>1
    elif name=="deck":
        out=run("doctor")
        assert "credentials" in out.lower() and "Setup Guide" in out
    elif name=="pop":
        with listener(socketserver.ThreadingTCPServer,SMTP) as smtp:
            env.update(POP_SMTP_HOST="127.0.0.1",POP_SMTP_PORT=str(smtp.server_address[1]),POP_SMTP_USERNAME="demo",
                       POP_SMTP_PASSWORD="fixture",POP_SMTP_ENCRYPTION="none",POP_FROM="sender@example.invalid")
            run("--from","sender@example.invalid","--to","recipient@example.invalid","--subject","catalog","--body","sample")
            assert smtp.message["Subject"]=="catalog" and email.utils.parseaddr(smtp.message["To"])[1]=="recipient@example.invalid"
    elif name=="grpcui":
        put("fixture.proto",'syntax="proto3"; package demo; message Box {string value=1;} service Catalog { rpc Echo(Box) returns (Box); }')
        with listener(socketserver.ThreadingTCPServer,H2Peer) as peer:
            port=free_port()
            with service("-plaintext","-proto","fixture.proto","-open-browser=false","-port",port,f"127.0.0.1:{peer.server_address[1]}"):
                page=get_page(port)
                assert b"demo.Catalog" in page and b"Echo" in page
    elif name=="container-structure-test":
        put("fixture.txt","native package\n")
        put("spec.yaml","schemaVersion: '2.0.0'\nfileContentTests:\n- name: catalog-content\n  path: "+json.dumps(str(work/"fixture.txt"))+"\n  expectedContents: ['native package']\n")
        put("image.json",'{"architecture":"arm64","config":{}}')
        out=run("test","--driver","host","--force","--metadata","image.json","--config","spec.yaml")
        assert "PASS" in out, out
    elif name=="helm-unittest":
        put("chart/Chart.yaml","apiVersion: v2\nname: catalog\nversion: 0.1.0\n")
        put("chart/templates/cm.yaml","apiVersion: v1\nkind: ConfigMap\nmetadata:\n  name: {{ .Chart.Name }}\n")
        put("chart/tests/cm_test.yaml","suite: deployment\ntemplates: [templates/cm.yaml]\ntests:\n  - it: renders the chart name\n    asserts:\n      - equal:\n          path: metadata.name\n          value: catalog\n")
        out=run("chart")
        assert "1 passed" in out and "1 total" in out,out
    else:
        raise ValueError(name)


if __name__=="__main__":
    name,folder=sys.argv[1:]
    exe=Path(folder).resolve()/(name+(".exe" if os.name=="nt" else ""))
    architecture(exe)
    with tempfile.TemporaryDirectory() as tmp:
        check(name,exe,Path(tmp))
    print(f"PASS {name} ({platform.system()} ARM64)")
