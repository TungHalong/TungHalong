import base64
import http.client
import json
import tempfile
import threading
import unittest
from io import BytesIO
from pathlib import Path

from docx import Document
from openpyxl import Workbook, load_workbook
import server


class Integration(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        server.DB = Path(self.temp.name) / 'demo.db'
        httpd = server.ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        self.addCleanup(httpd.server_close)
        self.addCleanup(httpd.shutdown)
        self.port = httpd.server_port

    def request(self, path, body):
        conn = http.client.HTTPConnection('127.0.0.1', self.port)
        try:
            conn.request('POST', path, json.dumps(body), {'Content-Type':'application/json','Origin':f'http://127.0.0.1:{self.port}'})
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    def test_scan_fill_reopen(self):
        word = Document()
        word.add_table(rows=1, cols=1).cell(0,0).text = '{{TEN}}'
        excel = Workbook()
        excel.active['B2'] = '{{TEN}}'
        excel.active.merge_cells('B2:C2')
        for kind, template in [('docx',word),('xlsx',excel)]:
            buffer = BytesIO()
            template.save(buffer)
            body = dict(synthetic=True,kind=kind,data=base64.b64encode(buffer.getvalue()).decode())
            code, raw = self.request('/api/template/scan', body)
            self.assertEqual(code,200,raw)
            report = json.loads(raw)
            marker = report['candidates'][0]['marker']
            code, rendered = self.request('/api/template/render',dict(body,sha256=report['sha256'],values={marker:'DEMO'}))
            self.assertEqual(code,200,rendered[:100])
            if kind == 'docx':
                self.assertEqual(Document(BytesIO(rendered)).tables[0].cell(0,0).text,'DEMO')
            else:
                sheet = load_workbook(BytesIO(rendered)).active
                self.assertEqual(sheet['B2'].value,'DEMO')
                self.assertIn('B2:C2',str(sheet.merged_cells))

    def test_concurrent_save(self):
        body = dict(revision=0,state=dict(schema=1,tasks=[],closed=[],events=[],snapshots=[]))
        self.assertEqual(self.request('/api/state',body)[0],200)
        self.assertEqual(self.request('/api/state',body)[0],409)
