import sys,tempfile,unittest,sqlite3,subprocess,time,urllib.request,json,os,socket
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS,triage,signature,ROOT
class Tests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.db=DB(self.t.name+'/demo.sqlite')
 def tearDown(self):self.t.cleanup()
 def flags(self,val='unknown'):return dict.fromkeys(FLAGS,val)
 def product(self,reg='TEST-01',release='standard'):
  return dict(reg=reg,name='DEMO PRODUCT',ingredients=[{'name':'Test active','strength':'1 test unit'}],form='DEMO',route='DEMO',release=release,source_url='https://dav.gov.vn',expiry='2030-01-01')
 def lot(self):return self.db.post('lot',dict(reg='890100221626',lot='DEMO-L1',expiry='2030-01-01',qty=20,unit='DEMO'))
 def visit(self):return self.db.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags=self.flags()))
 def test_seed(self):self.assertEqual(self.db.get('PH01')['counts']['knowledge'],167)
 def test_all_modules(self):
  for i in range(1,17):self.assertIsNotNone(self.db.get(f'PH{i:02}'))
 def test_unaccented(self):self.assertTrue(self.db.get('PH05','paracetamol')['ingredients'])
 def test_source_observed(self):self.assertEqual(self.db.get('PH05')['products'][0]['source_status'],'source_observed')
 def test_no_real_code(self):
  with self.assertRaises(ValueError):self.db.post('patient',dict(code='REAL',group_code='DEMO-A',allergies='unknown',history='unknown'))
 def test_patient(self):
  self.db.post('patient',dict(code='DEMO-02',group_code='DEMO-A',allergies='unknown',history='unknown'));self.assertEqual(len(self.db.get('PH02')),2)
 def test_urgent(self):
  f=self.flags();f['breathing']='yes';self.assertEqual(triage(f),'urgent_review')
 def test_unknown(self):self.assertEqual(triage(self.flags()),'incomplete')
 def test_no_safe_result(self):self.assertEqual(triage(self.flags('no')),'clinical_review')
 def test_bad_flags(self):
  with self.assertRaises(ValueError):triage({})
 def test_visit(self):self.assertEqual(self.visit()['level'],'incomplete');self.assertEqual(len(self.db.get('PH03')),1)
 def test_retrieve(self):self.assertTrue(self.db.post('retrieve',dict(symptom_ids=['S001']))['items'])
 def test_import_pending(self):
  self.db.post('import_products',{'rows':[self.product()]});r=next(x for x in self.db.get('PH05')['products'] if x['reg']=='TEST-01');self.assertEqual(r['review_status'],'pending')
 def test_import_atomic(self):
  b=self.product('TEST-02');b['source_url']='https://example.org'
  with self.assertRaises(ValueError):self.db.post('import_products',{'rows':[self.product(),b]})
  self.assertEqual(self.db.get('PH01')['counts']['products'],13)
 def test_duplicate_reg(self):
  with self.assertRaises(sqlite3.IntegrityError):self.db.post('import_products',{'rows':[self.product(),self.product()]})
 def test_lot(self):self.lot();self.assertEqual(self.db.get('PH06')[0]['qty'],20)
 def test_negative_stock(self):
  self.lot()
  with self.assertRaises(ValueError):self.db.post('adjust',dict(id=1,delta=-21,reason='DEMO'))
  self.assertEqual(self.db.get('PH06')[0]['qty'],20)
 def test_adjust(self):self.lot();self.db.post('adjust',dict(id=1,delta=-5,reason='DEMO'));self.assertEqual(self.db.get('PH06')[0]['qty'],15)
 def test_compare_unknown(self):self.assertEqual(self.db.post('compare',dict(reg='890100221626'))['candidates'],[])
 def test_compare_exact(self):
  self.db.post('import_products',{'rows':[self.product(),self.product('TEST-02'),self.product('TEST-03','different')]});self.assertEqual(len(self.db.post('compare',dict(reg='TEST-01'))['candidates']),2)
 def test_duplicate(self):
  self.db.post('import_products',{'rows':[self.product(),self.product('TEST-02')]});j=self.db.post('duplicate',{'regs':['TEST-01','TEST-02']});self.assertEqual(len(j['duplicate_ingredients']),1);self.assertEqual(j['interaction_status'],'unknown')
 def test_request(self):self.db.post('request',dict(reg='890100221626',qty=2,reason='DEMO'));self.assertEqual(len(self.db.get('PH14')['requests']),1)
 def test_referral(self):
  v=self.visit()['id'];self.db.post('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'));self.db.post('referral_state',dict(id=1));self.db.post('referral_state',dict(id=1));self.assertEqual(self.db.get('PH12')[0]['state'],'simulated_received')
 def test_statistics(self):self.visit();self.assertEqual(self.db.get('PH13')[0]['visits'],1)
 def test_vision_closed(self):self.assertEqual(self.db.get('PH09')['model'],'disabled')
 def test_backup(self):
  self.visit();path=self.t.name+'/backup.sqlite';self.db.backup(path);c=sqlite3.connect(path);self.assertEqual(c.execute('select count(*) from visits').fetchone()[0],1);c.close()
  with self.assertRaises(ValueError):self.db.backup(path)
 def test_csv_import(self):
  import csv
  from import_dav import convert
  p=self.t.name+"/source.csv"; x=self.product();x["decision"]="DEMO";x["ingredients_json"]=json.dumps(x.pop("ingredients"))
  with open(p,"w",newline="") as f:
   w=csv.DictWriter(f,fieldnames=list(x));w.writeheader();w.writerow(x)
  r=convert(p);self.assertEqual(len(r),1);self.assertEqual(r[0]["reg"],"TEST-01")
 def test_csv_missing_columns(self):
  from import_dav import convert
  p=self.t.name+"/bad.csv";Path(p).write_text("reg,name\nA,B\n")
  with self.assertRaises(ValueError):convert(p)
 def test_http(self):
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--legacy-demo','--no-browser','--port',str(port),'--db',self.t.name+'/http.sqlite'],stdout=subprocess.DEVNULL)
  base=f'http://127.0.0.1:{port}'
  try:
   for _ in range(400):
    try: token=json.load(urllib.request.urlopen(base+'/api/session',timeout=.2))['token'];break
    except OSError:time.sleep(.1)
   else:self.fail('server not started')
   req=urllib.request.Request(base+'/api/PH01',headers={'X-Token':token});self.assertEqual(json.load(urllib.request.urlopen(req))['counts']['knowledge'],167)
   with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(base+'/api/PH01')
   with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(urllib.request.Request(base+'/api/triage',data=b'{}',headers={'X-Token':token}))
   self.assertIn(b'ARMY MEDIC AI',urllib.request.urlopen(base).read())
  finally:proc.terminate();proc.wait(timeout=5)
if __name__=='__main__':unittest.main(verbosity=2)
