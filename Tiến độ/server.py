#!/usr/bin/env python3
"""Offline prototype. Synthetic data only. Python 3.10+ standard library."""
from contextlib import closing
import argparse, base64, binascii, json, sqlite3, subprocess, sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
MAX = 4 * 1024 * 1024
DB = None
SCAN_MAX = 2 * 1024 * 1024
SCAN_WORKER = """
import json, sys
from template_import import scan_template
try:
    result = scan_template(sys.stdin.buffer.read(2 * 1024 * 1024 + 1), sys.argv[1], synthetic=True)
    print(json.dumps(result, ensure_ascii=True))
except ImportError:
    print(json.dumps({"error": "Missing optional local parser dependency (lxml or pypdf)"}))
except ValueError as e:
    print(json.dumps({"error": str(e)[:300]}))
except Exception:
    print(json.dumps({"error": "Unreadable or unsupported template"}))
"""

def scan_request(body):
    if not isinstance(body, dict) or set(body) != {"synthetic", "kind", "data"} or body["synthetic"] is not True:
        raise ValueError("Synthetic template consent required")
    kind = body["kind"]
    if kind not in ("docx", "xlsx", "pdf") or not isinstance(body["data"], str):
        raise ValueError("Unsupported template format")
    if len(body["data"]) > 4 * ((SCAN_MAX + 2) // 3):
        raise ValueError("Template too large")
    try:
        data = base64.b64decode(body["data"], validate=True)
    except (ValueError, binascii.Error):
        raise ValueError("Invalid encoded template") from None
    if not 0 < len(data) <= SCAN_MAX:
        raise ValueError("Template empty or larger than 2 MiB")
    # No path or command is supplied by the caller. Separate process and timeout.
    try:
        command = [sys.executable, "--scan-worker", kind] if getattr(sys, "frozen", False) else [sys.executable, "-c", SCAN_WORKER, kind]
        proc = subprocess.run(command,
                              input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              cwd=ROOT, timeout=15, check=False)
    except subprocess.TimeoutExpired:
        raise ValueError("Template scan exceeded time limit") from None
    if proc.returncode != 0 or len(proc.stdout) > MAX:
        raise ValueError("Template parser failed or report too large")
    try:
        report = json.loads(proc.stdout)
    except (ValueError, UnicodeError):
        raise ValueError("Invalid parser report") from None
    if not isinstance(report, dict):
        raise ValueError("Invalid parser report")
    if "error" in report:
        raise ValueError(str(report["error"])[:300])
    if report.get("status") != "draft_unverified":
        raise ValueError("Unexpected parser status")
    return report

def connect():
    con = sqlite3.connect(DB, timeout=5)
    con.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, payload TEXT)")
    con.execute("INSERT OR IGNORE INTO state VALUES (1,0,NULL)")
    con.commit()
    return con

class Handler(BaseHTTPRequestHandler):
    def host_ok(self):
        return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"
    def send_bytes(self, status, body, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        self.wfile.write(body)
    def send_json(self, status, data):
        self.send_bytes(status,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_GET(self):
        if not self.host_ok():
            return self.send_json(403,{"error":"Host denied"})
        p = urlsplit(self.path).path
        if p == "/api/state":
            with closing(connect()) as con, con:
                rev,payload=con.execute("SELECT revision,payload FROM state WHERE id=1").fetchone()
            return self.send_json(200,{"revision":rev,"state":json.loads(payload) if payload else None})
        assets={"/":("index.html","text/html; charset=utf-8"),"/app.mjs":("app.mjs","text/javascript; charset=utf-8"),"/core.mjs":("core.mjs","text/javascript; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8"),"/forms.mjs":("forms.mjs","text/javascript; charset=utf-8"),"/forms-ui.mjs":("forms-ui.mjs","text/javascript; charset=utf-8"),"/kpi.mjs":("kpi.mjs","text/javascript; charset=utf-8"),"/kpi-ui.mjs":("kpi-ui.mjs","text/javascript; charset=utf-8")}
        for module in ("assistant.mjs","field-ribbon.mjs","bank.mjs","assign.mjs","seats.mjs","dashboard.mjs","registration.mjs","registration-template.mjs","role-suggestions.mjs","migration.mjs","template-preview.mjs","policy.mjs","policy-ui.mjs","review.mjs","workflow.mjs","calendar-model.mjs","calendar-ui.mjs","quick-registration.mjs","source-registry.mjs","source-ui.mjs","registration-modes.mjs","task-projection.mjs","knowledge.mjs","knowledge-ui.mjs","wording-review.mjs","draft-session.mjs"):
            assets["/"+module]=(module,"text/javascript; charset=utf-8")
        if p not in assets:
            return self.send_json(404,{"error":"Not found"})
        name,mime=assets[p]
        self.send_bytes(200,(ROOT/name).read_bytes(),mime)
    def do_POST(self):
        if not self.host_ok() or self.headers.get("Origin")!=f"http://127.0.0.1:{self.server.server_port}":
            return self.send_json(403,{"error":"Origin denied"})
        if self.path not in ("/api/state", "/api/assistant/rank", "/api/template/scan", "/api/template/render") or self.headers.get("Content-Type","").split(";")[0]!="application/json":
            return self.send_json(400,{"error":"Bad request"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX: raise ValueError("size")
            body=json.loads(self.rfile.read(n))
            if self.path == "/api/assistant/rank":
                from local_assistant import rank_selection
                return self.send_json(200, rank_selection(body))
            if self.path == "/api/template/scan":
                try:
                    report = scan_request(body)
                except ValueError as e:
                    return self.send_json(400, {"error": str(e)})
                except OSError:
                    return self.send_json(503, {"error": "Local parser unavailable"})
                return self.send_json(200, report)
            if self.path == "/api/template/render":
                from studio.office_templates import render
                if body.get("synthetic") is not True or body.get("kind") not in ("docx","xlsx"):
                    raise ValueError("Unsupported template")
                raw = base64.b64decode(body["data"], validate=True)
                if len(raw) > SCAN_MAX:
                    raise ValueError("Template too large")
                try:
                    result = render(raw, body["kind"], body["sha256"], body["values"])
                except Exception:
                    return self.send_json(400, {"error":"Kiểm tra lại mẫu, mã trường và giá trị cần điền."})
                return self.send_bytes(200, result, "application/octet-stream")
            rev=body["revision"]; state=body["state"]
            if type(rev) is not int or rev<0 or not isinstance(state,dict) or state.get("schema")!=1:
                raise ValueError("schema")
            if any(not isinstance(state.get(k),list) for k in ("tasks","events","snapshots","closed")):
                raise ValueError("schema")
            payload=json.dumps(state,ensure_ascii=False,allow_nan=False)
            with closing(connect()) as con, con:
                con.execute("BEGIN IMMEDIATE")
                cur=con.execute("UPDATE state SET revision=revision+1,payload=? WHERE id=1 AND revision=?",(payload,rev))
                if cur.rowcount!=1:
                    con.rollback()
                    return self.send_json(409,{"error":"Dữ liệu đã đổi; tải lại trước khi lưu"})
            return self.send_json(200,{"revision":rev+1})
        except (ValueError,TypeError,KeyError,OverflowError):
            return self.send_json(400,{"error":"Dữ liệu không hợp lệ"})
        except sqlite3.Error:
            return self.send_json(503,{"error":"Không thể lưu dữ liệu"})

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--db",type=Path,default=ROOT/"data"/"demo.sqlite3")
    args=parser.parse_args()
    DB=args.db.resolve(); DB.parent.mkdir(parents=True,exist_ok=True)
    with closing(connect()): pass
    print(f"Demo local only: http://127.0.0.1:{args.port}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
