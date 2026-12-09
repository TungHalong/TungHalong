#!/usr/bin/env python3
"""Offline prototype. Synthetic data only. Python 3.10+ standard library."""
import argparse, json, sqlite3
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
MAX = 4 * 1024 * 1024
DB = None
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
            with connect() as con:
                rev,payload=con.execute("SELECT revision,payload FROM state WHERE id=1").fetchone()
            return self.send_json(200,{"revision":rev,"state":json.loads(payload) if payload else None})
        assets={"/":("index.html","text/html; charset=utf-8"),"/app.mjs":("app.mjs","text/javascript; charset=utf-8"),"/core.mjs":("core.mjs","text/javascript; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8"),"/forms.mjs":("forms.mjs","text/javascript; charset=utf-8"),"/forms-ui.mjs":("forms-ui.mjs","text/javascript; charset=utf-8"),"/kpi.mjs":("kpi.mjs","text/javascript; charset=utf-8"),"/kpi-ui.mjs":("kpi-ui.mjs","text/javascript; charset=utf-8")}
        for module in ("policy.mjs","policy-ui.mjs","review.mjs","workflow.mjs"):
            assets["/"+module]=(module,"text/javascript; charset=utf-8")
        if p not in assets:
            return self.send_json(404,{"error":"Not found"})
        name,mime=assets[p]
        self.send_bytes(200,(ROOT/name).read_bytes(),mime)
    def do_POST(self):
        if not self.host_ok() or self.headers.get("Origin")!=f"http://127.0.0.1:{self.server.server_port}":
            return self.send_json(403,{"error":"Origin denied"})
        if self.path!="/api/state" or self.headers.get("Content-Type","").split(";")[0]!="application/json":
            return self.send_json(400,{"error":"Bad request"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=MAX: raise ValueError("size")
            body=json.loads(self.rfile.read(n))
            rev=body["revision"]; state=body["state"]
            if type(rev) is not int or rev<0 or not isinstance(state,dict) or state.get("schema")!=1:
                raise ValueError("schema")
            if any(not isinstance(state.get(k),list) for k in ("tasks","events","snapshots","closed")):
                raise ValueError("schema")
            payload=json.dumps(state,ensure_ascii=False,allow_nan=False)
            with connect() as con:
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
    with connect(): pass
    print(f"Demo local only: http://127.0.0.1:{args.port}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",args.port),Handler).serve_forever()
