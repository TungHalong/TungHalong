import sys,tempfile,subprocess,unittest,socket,time,json,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class HTTP(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory()
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  cls.base=f'http://127.0.0.1:{port}';cls.proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--legacy-demo','--no-browser','--port',str(port),'--db',cls.tmp.name+'/demo.sqlite'],stdout=subprocess.DEVNULL)
  for _ in range(60):
   try:cls.token=json.load(urllib.request.urlopen(cls.base+'/api/session',timeout=.2))['token'];break
   except OSError:time.sleep(.1)
  else:raise RuntimeError('Server not ready')
 @classmethod
 def tearDownClass(cls):cls.proc.terminate();cls.proc.wait(timeout=5);cls.tmp.cleanup()
 def get(self,route,token=True):
  r=urllib.request.Request(self.base+route,headers={'X-Token':self.token} if token else {})
  return json.load(urllib.request.urlopen(r))
 def post(self,action,d,origin=None,token=None):
  h={'Content-Type':'application/json','Origin':self.base if origin is None else origin,'X-Token':self.token if token is None else token}
  return json.load(urllib.request.urlopen(urllib.request.Request(self.base+'/api/'+action,data=json.dumps(d).encode(),headers=h)))
 def test_get_overview(self):self.assertEqual(self.get('/api/PH16')['coverage']['clinical_approved'],0)
 def test_get_without_token(self):
  with self.assertRaises(urllib.error.HTTPError):self.get('/api/PH16',False)
 def test_origin_reject(self):
  with self.assertRaises(urllib.error.HTTPError) as e:self.post('reconcile',{},origin='https://example.invalid')
  self.assertEqual(e.exception.code,403)
 def test_wrong_token(self):
  with self.assertRaises(urllib.error.HTTPError) as e:self.post('reconcile',{},token='bad')
  self.assertEqual(e.exception.code,403)
 def test_api_reconcile(self):self.assertEqual(self.post('reconcile',{})['integrity'],'ok')
 def test_invalid_action(self):
  with self.assertRaises(urllib.error.HTTPError):self.post('unknown',{})
 def test_stage_bad_count(self):
  with self.assertRaises(urllib.error.HTTPError) as e:self.post('stage_import',dict(rows=[],declared_count=1,origin='DEMO'))
  self.assertEqual(e.exception.code,400)
 def test_static_boundary(self):
  with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(self.base+'/ui/../app.py')
 def test_ui_assets(self):
  for p in ('/','/app.js','/style.css','/ui/ui.js','/ui/themes.css'):
   with urllib.request.urlopen(self.base+p) as r:self.assertEqual(r.status,200)
 def test_camera_disabled(self):self.assertEqual(self.get('/api/PH09')['model'],'disabled')
if __name__=='__main__':unittest.main(verbosity=2)
