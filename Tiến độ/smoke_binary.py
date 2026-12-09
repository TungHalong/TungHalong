"""Start the packaged binary on a temporary database and exercise the local API."""
import base64
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from urllib.request import urlopen, Request
from docx import Document

with tempfile.TemporaryDirectory() as folder:
    process = subprocess.Popen([sys.argv[1],'--no-browser','--db',str(Path(folder)/'test.sqlite')],stdout=subprocess.PIPE,text=True)
    try:
        url = process.stdout.readline().strip()
        assert url.startswith('http://127.0.0.1:')
        with urlopen(url+'/api/state',timeout=15) as response:
            assert json.load(response)['state'] is None
        doc = Document()
        doc.add_paragraph('{{DEMO}}')
        raw = BytesIO()
        doc.save(raw)
        body = dict(synthetic=True,kind='docx',data=base64.b64encode(raw.getvalue()).decode())
        def post(path, content):
            req = Request(url+'/api/template/'+path,json.dumps(content).encode(),{'Content-Type':'application/json','Origin':url})
            with urlopen(req,timeout=30) as response:
                return response.read()
        scanned = json.loads(post('scan',body))
        output = post('render',dict(body,sha256=scanned['sha256'],values={'DEMO':'Da kiem tra'}))
        assert Document(BytesIO(output)).paragraphs[0].text == 'Da kiem tra'
        print('PASS packaged database, scan and render')
    finally:
        process.terminate()
        process.wait(timeout=15)
