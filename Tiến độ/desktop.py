from contextlib import closing
import argparse
import os
import sys
import webbrowser
from pathlib import Path
import server


def main():
    if sys.argv[1:2] == ['--scan-worker']:
        from template_import import scan_template
        import json
        report = scan_template(sys.stdin.buffer.read(server.SCAN_MAX+1),sys.argv[2],synthetic=True)
        print(json.dumps(report))
        return
    parser = argparse.ArgumentParser()
    parser.add_argument('--db',type=Path)
    parser.add_argument('--no-browser',action='store_true')
    parser.add_argument('--port',type=int,default=0)
    args = parser.parse_args()
    base = Path(os.environ['LOCALAPPDATA']) if os.name == 'nt' else Path.home()/'Library'/'Application Support'
    server.DB = args.db or base/'ARMY KPI'/'demo.sqlite3'
    server.DB.parent.mkdir(parents=True,exist_ok=True)
    with closing(server.connect()): pass
    with server.ThreadingHTTPServer(('127.0.0.1',args.port),server.Handler) as httpd:
        url = f'http://127.0.0.1:{httpd.server_port}'
        print(url,flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        httpd.serve_forever()


if __name__ == '__main__':
    main()
