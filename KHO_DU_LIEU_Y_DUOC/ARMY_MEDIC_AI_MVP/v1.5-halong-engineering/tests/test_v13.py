import sys,tempfile,unittest,json,hashlib,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB
import registry_v13 as r
import vision_v13 as v
def row(reg='DEMO-1',name='Mẫu'):
 return dict(reg=reg,name=name,ingredient='Hoạt chất DEMO',strength='1 DEMO',form='DEMO')
class V13(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name);self.db=DB(str(self.p/'test.sqlite'))
 def tearDown(self):self.tmp.cleanup()
 def ingest(self,rows,expected=4,synthetic=True):
  with self.db.connect() as c:return r.ingest(c,rows,r.URL,'2026-12-21',expected,r.hashb(r.js(rows).encode()),synthetic)
 def test_seed(self):
  s=next(x for x in self.db.get('PH17')['snapshots'] if x['expected']==55158);self.assertEqual((s['received'],s['valid'],s['missing'],s['expected']),(10,9,1,55158))
 def test_dav_search(self):self.assertGreater(self.db.post('dav_page',{'query':'silymarin'})['total'],0)
 def test_no_synthetic_in_search(self):
  self.ingest([row()]);self.assertEqual(self.db.post('dav_page',{'query':'DEMO-1'})['total'],0)
 def test_reconciliation(self):
  a=row();b=row(name='khác');c=row('DEMO-2');del c['strength'];s=self.ingest([a,a,b,c]);self.assertEqual([s[x] for x in ('valid','duplicates','conflicts','missing')],[1,1,1,1])
 def test_idempotent(self):
  self.assertEqual(self.ingest([row()]),self.ingest([row()]))
 def test_rollback(self):
  with self.assertRaises(ValueError):self.ingest([row(),{'reg':1}])
  self.assertEqual(len(self.db.get('PH17')['snapshots']),2)
 def test_bad_source(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):r.ingest(c,[row()],'https://dav.gov.vn.evil.example','2026-12-21',1,'a'*64)
 def test_wrong_offset(self):
  with self.assertRaises(ValueError):self.db.post('dav_page',{'offset':-1})
 def test_missing_reg_held(self):
  a=row();a['reg']='';self.assertEqual(self.ingest([a])['missing'],1)
 def test_event(self):
  d=dict(reg='890100221626',event='recall',decision='DEMO decision',source=r.URL,observed='2026-12-21')
  self.assertEqual(self.db.post('dav_event',d)['state'],'hold_for_review')
  self.db.post('dav_event',d)
  self.assertEqual(len(self.db.get('PH17')['events']),1)
  self.assertTrue(self.db.get('PH16')['holds'])
 def test_invalid_event(self):
  with self.assertRaises(ValueError):self.db.post('dav_event',{'event':'release'})
 def test_csv(self):
  f=self.p/'source.csv';f.write_text('GPLH,Name,Active,Strength,Form\n00001,DEMO,Demo,1 mg,DEMO\n',encoding='utf-8')
  rows,h=r.file_rows(f,dict(zip(r.FIELDS[:5],['GPLH','Name','Active','Strength','Form'])));self.assertEqual(rows[0]['reg'],'00001');self.assertEqual(h,hashlib.sha256(f.read_bytes()).hexdigest())
 def test_csv_bad_header(self):
  f=self.p/'source.csv';f.write_text('A,A\n1,2\n')
  with self.assertRaises(ValueError):r.file_rows(f,{})
 def test_xlsx(self):
  import openpyxl
  w=openpyxl.Workbook();w.active.append(list(r.FIELDS[:5]));w.active.append(['00001','N','I','S','F']);f=self.p/'s.xlsx';w.save(f)
  rows,_=r.file_rows(f,{k:k for k in r.FIELDS[:5]});self.assertEqual(rows[0]['reg'],'00001')
 def test_cards(self):
  cards=self.db.get('PH16')['cards'];self.assertEqual(len(cards),33);self.assertTrue(all(x['source'].startswith('https://') for x in cards))
 def test_lock(self):self.assertEqual(self.db.get('PH09')['clinical'],'locked')
 def test_manifest(self):
  p=self.p/'synthetic.onnx';p.write_bytes(b'not a model');m=dict(purpose='synthetic_pipeline_only',labels=list(v.LABELS),input_shape=[1,3,64,64],output_shape=[1,2],license='DEMO',origin='DEMO',sha256=hashlib.sha256(p.read_bytes()).hexdigest())
  self.assertTrue(v.validate_manifest(m,p))
  with self.assertRaises(ValueError):v.validate_manifest({**m,'sha256':'bad'},p)
  with self.assertRaises(ValueError):v.validate_manifest({**m,'labels':['eczema','scabies']},p)
 def test_synthetic_tensor(self):
  self.assertEqual(v.synthetic_tensor(v.LABELS[0]).shape,(1,3,64,64))
  with self.assertRaises(ValueError):v.synthetic_tensor('patient')
 def test_dark(self):self.assertIn('dark',v.quality_metrics([0]*16,4,4)['flags'])
 def test_bright(self):self.assertIn('bright',v.quality_metrics([255]*16,4,4)['flags'])
 def test_detail(self):self.assertNotIn('low_detail',v.quality_metrics([0,255]*8,4,4)['flags'])
 def test_bad_pixels(self):
  with self.assertRaises(ValueError):v.quality_metrics([float('nan')]*4,2,2)
 def test_scale_55158(self):
  rows=[row('DEMO-%05d'%i) for i in range(55158)];s=self.ingest(rows,55158);self.assertEqual(s['valid'],55158)
  with self.db.connect() as c:
   a=r.page(c,'DEMO-',55000,200,True);self.assertEqual(a['total'],55158);self.assertEqual(len(a['rows']),158)
if __name__=='__main__':unittest.main()
