import csv,hashlib,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB
import dav_v14 as d,registry_v13 as r,quality_model as q
M={k:k for k in r.FIELDS[:5]}
def row(reg,name='DEMO'):return [reg,name,'DEMO ACTIVE','1 DEMO UNIT','DEMO FORM']
class V14(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.db=DB(str(self.root/'db.sqlite'))
 def tearDown(self):self.tmp.cleanup()
 def file(self,name,rows,headers=None):
  p=self.root/name
  with p.open('w',newline='',encoding='utf8') as f:
   w=csv.writer(f);w.writerow(headers or list(M));w.writerows(rows)
  return p
 def imp(self,p,expected=3,scope='national',synthetic=True,mapping=M):
  with self.db.connect() as c:return d.import_export(c,p,mapping,scope,r.URL,'2026-12-21',expected,synthetic)
 def test_source_scope(self):
  c=self.db.get('PH17')
  self.assertEqual({x['scope']:x['raw_rows'] for x in c['coverage']},{'national':10,'otc':10});self.assertFalse(c['verified_complete'])
 def test_observed_new(self):self.assertEqual(self.db.post('dav_page',{'query':'Cetirizine Tablets BP'})['total'],1)
 def test_manifest_hash(self):
  p=self.file('x.csv',[row('00001')]);s=self.imp(p);self.assertEqual(s['file_sha'],hashlib.sha256(p.read_bytes()).hexdigest());self.assertEqual(s['coverage_claim'],'not_verified')
 def test_scope_hash(self):
  p=self.file('x.csv',[row('00001')]);self.assertNotEqual(self.imp(p)['id'],self.imp(p,scope='otc')['id'])
 def test_mapping_hash(self):
  p=self.file('x.csv',[row('00001')]);a=self.imp(p);m={**M,'ingredient':'strength','strength':'ingredient'};b=self.imp(p,mapping=m);self.assertNotEqual(a['id'],b['id'])
 def test_idempotence(self):
  p=self.file('x.csv',[row('00001')]);self.assertEqual(self.imp(p)['id'],self.imp(p)['id'])
 def test_empty_rows(self):
  p=self.file('x.csv',[row('00001'),[],row('00002')]);s=self.imp(p);self.assertEqual((s['received'],s['physical_rows'],s['blank_rows']),(2,3,1))
 def test_wrong_header(self):
  p=self.file('x.csv',[row('1')],['reg','name','name','strength','form'])
  with self.assertRaises(ValueError):self.imp(p)
 def test_formula_csv(self):
  p=self.file('x.csv',[row('1','=1+1')])
  with self.assertRaises(ValueError):self.imp(p)
 def test_xlsx_numeric_reg(self):
  import openpyxl
  p=self.root/'x.xlsx';w=openpyxl.Workbook();w.active.append(list(M));w.active.append(row(123));w.save(p)
  with self.assertRaises(ValueError):self.imp(p)
 def test_xlsx_text_reg(self):
  import openpyxl
  p=self.root/'x.xlsx';w=openpyxl.Workbook();w.active.append(list(M));w.active.append(row('000123'));w.save(p)
  rows,_=d.parse_export(p,M);self.assertEqual(rows[0]['reg'],'000123')
 def test_xlsx_formula(self):
  import openpyxl
  p=self.root/'x.xlsx';w=openpyxl.Workbook();w.active.append(list(M));w.active.append(row('1','=1+1'));w.save(p)
  with self.assertRaises(ValueError):self.imp(p)
 def test_rollback(self):
  p=self.file('x.csv',[row('1'),row('2','=1+1')])
  with self.assertRaises(ValueError):self.imp(p)
  self.assertEqual(len(self.db.get('PH17')['manifest_rows']),2)
 def test_comparison(self):
  a=self.imp(self.file('a.csv',[row('1'),row('2'),row('3'),row('4'),row('4','conflict')]))
  b=self.imp(self.file('b.csv',[row('1'),row('2','changed'),row('4'),row('5')]))
  delta=self.db.post('dav_compare',{'left':a['id'],'right':b['id']})
  self.assertEqual(delta['counts'],{'changed':1,'conflict':1,'only_left':1,'only_right':1,'same':1})
 def test_compare_scope_guard(self):
  p=self.file('x.csv',[row('1')]);a=self.imp(p);b=self.imp(p,scope='otc')
  with self.assertRaises(ValueError):self.db.post('dav_compare',{'left':a['id'],'right':b['id']})
 def test_compare_synthetic_guard(self):
  p=self.file('x.csv',[row('1')]);a=self.imp(p);b=self.imp(p,synthetic=False)
  with self.assertRaises(ValueError):self.db.post('dav_compare',{'left':a['id'],'right':b['id']})
 def test_full_csv_scale(self):
  # Two different complete synthetic source files. No real drug entries.
  n=55158;p=self.file('all.csv',(row('DEMO-%06d'%i) for i in range(n)));a=self.imp(p,n)
  self.assertEqual((a['received'],a['valid'],a['missing']),(n,n,0))
  p=self.file('all2.csv',(row('DEMO-%06d'%i,'CHANGED' if i==n-1 else 'DEMO') for i in range(n)));b=self.imp(p,n)
  self.assertEqual(self.db.post('dav_compare',{'left':a['id'],'right':b['id']})['counts'],{'same':n-1,'changed':1})
  self.assertEqual(self.db.post('dav_page',{'query':'DEMO-055157'})['total'],0)
 def test_biology_cards(self):
  self.assertEqual(len(self.db.get('PH10')['cards']),28);self.assertTrue(self.db.get('PH10','uốn ván')['cards'])
 def test_clinical_lock(self):
  x=self.db.get('PH09');self.assertEqual((x['clinical'],x['model']),('locked','disabled'))
 def test_model_perf(self):
  m=json.loads((q.ROOT/'data/quality_model_v14.json').read_text())
  a=[(l,q.classify(f,m)['label']) for l,f in q.synthetic(14002,100)]
  self.assertEqual(len(a),400);self.assertEqual(sum(x==y for x,y in a),400)
 def test_model_ood(self):
  m=json.loads((q.ROOT/'data/quality_model_v14.json').read_text())
  self.assertEqual(q.classify([.5,.5,1,.5,.5],m)['label'],'abstain')
 def test_model_no_disease(self):
  m=json.loads((q.ROOT/'data/quality_model_v14.json').read_text())
  self.assertFalse(q.classify(q.feature([0]*4096),m)['clinical'])
 def test_model_invalid(self):
  with self.assertRaises(ValueError):q.feature([float('nan')]*4096)
if __name__=='__main__':unittest.main()
