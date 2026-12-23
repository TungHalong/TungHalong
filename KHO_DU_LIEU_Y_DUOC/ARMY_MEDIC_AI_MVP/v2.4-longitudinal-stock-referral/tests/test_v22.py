import sys,tempfile,unittest,sqlite3,json,base64,hashlib,io,zipfile,os,threading
from pathlib import Path
from datetime import datetime
from xml.etree import ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
import linkage_v22 as L,reports_v22 as R,report_formats_v22 as F
REG='890100221626';META={'parent':'DEMO CẤP TRÊN','agency':'DEMO ĐƠN VỊ QUÂN Y','place':'Hạ Long','number':'…/…','sign_role':'Người lập','recipient':'DEMO NƠI NHẬN'}
class V22(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.db=DB(str(Path(cls.tmp.name)/'test.sqlite'))
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def setUp(self):
  self.v=self.db.post('visit',dict(patient='DEMO-001',symptoms='DEMO <mô phỏng> & tiếng Việt',observations='DEMO',flags={k:'unknown' for k in FLAGS}))['id'];self.db.post('lot',dict(reg=REG,lot='DEMO-L'+str(self.v),expiry='2030-01-01',qty=10,unit='DEMO'))
  with self.db.connect() as c:self.lot=c.execute('SELECT max(id) FROM lots').fetchone()[0]
  self.d=dict(visit=self.v,reg=REG,qty=3,reason='DEMO logistics',op_key='request-demo-'+str(self.v))
 def p(self,a,d,actor='DEMO-MEDIC',role='medic'):return self.db.post(a,d,actor,role)
 def create(self,**kw):return self.p('case_supply_create_v22',{**self.d,**kw})['id']
 def review(self,i,lot=None,actor='DEMO-PHARM'):return self.p('case_supply_review_v22',dict(id=i,lot=lot or self.lot,note='DEMO rà soát'),actor,'pharmacy')
 def issue(self,i):return self.p('case_supply_issue_v22',dict(id=i,note='DEMO cấp phát'),'DEMO-PHARM','pharmacy')
 def qty(self):
  with self.db.connect() as c:return c.execute('SELECT qty FROM lots WHERE id=?',(self.lot,)).fetchone()[0]
 def report(self,k,ref=None,role='admin',meta=META,**kw):
  mode=R.TYPES[k][1];day=datetime.now(L.VN).date().isoformat()
  return self.p('report_create_v22',dict(kind=k,meta=meta,**(dict(start=day,end=day) if mode=='period' else {} if mode=='current' else {'ref':ref or self.v}),**kw),'DEMO-ADMIN',role)
 def export(self,i,fmt,role='admin'):return self.p('report_export_v22',dict(id=i,format=fmt),'DEMO-ADMIN',role)
 def test_01_modules(self):
  for m in ('PH27','PH28','PH29'):self.assertIsNotNone(self.db.get(m))
 def test_02_dossier(self):
  i=self.create();x=self.p('case_read_v22',{'visit':self.v});self.assertEqual(x['patient']['code'],'DEMO-001');self.assertEqual(x['supply'][0]['id'],i)
 def test_03_idempotent(self):
  x=self.create();r=self.p('case_supply_create_v22',self.d);self.assertEqual(x,r['id']);self.assertTrue(r['replay'])
 def test_04_key_conflict(self):
  self.create()
  with self.assertRaises(ValueError):self.create(qty=4)
 def test_05_forged_visit(self):
  with self.assertRaises(ValueError):self.create(visit=90000000)
 def test_06_non_demoreason(self):
  with self.assertRaises(ValueError):self.create(reason='real')
 def test_07_role(self):
  with self.assertRaises(PermissionError):self.p('case_read_v22',dict(visit=self.v),'DEMO-PHARM','pharmacy')
  with self.assertRaises(PermissionError):self.db.get('PH27',role='pharmacy')
  self.assertNotIn('visits',self.db.get('PH29',role='pharmacy'))
 def test_08_independent(self):
  i=self.create()
  with self.assertRaises(ValueError):self.review(i,actor='DEMO-MEDIC')
 def test_09_issue_before_review(self):
  i=self.create()
  with self.assertRaises(ValueError):self.issue(i)
  self.assertEqual(self.qty(),10)
 def test_10_success_replay(self):
  i=self.create();self.review(i);a=self.issue(i);b=self.issue(i);self.assertEqual(a['movement'],b['movement']);self.assertEqual(self.qty(),7)
  self.assertTrue(self.p('case_reconcile_v22',{},'DEMO-PHARM','pharmacy')['ok'])
 def test_11_hold_after_review(self):
  i=self.create();self.review(i)
  with self.db.connect() as c:c.execute('INSERT INTO lot_controls VALUES(?,?,?)',(self.lot,'hold','DEMO'))
  with self.assertRaises(ValueError):self.issue(i)
  self.assertEqual(self.qty(),10)
 def test_12_expired(self):
  i=self.create()
  with self.db.connect() as c:c.execute('UPDATE lots SET expiry=? WHERE id=?',('2000-01-01',self.lot))
  with self.assertRaises(ValueError):self.review(i)
 def test_13_insufficient(self):
  i=self.create(qty=11)
  with self.assertRaises(ValueError):self.review(i)
 def test_14_cancel(self):
  i=self.create();self.p('case_supply_cancel_v22',dict(id=i,note='DEMO hủy'))
  with self.assertRaises(ValueError):self.review(i)
 def test_15_reject(self):
  i=self.create();self.review(i);self.p('case_supply_reject_v22',dict(id=i,note='DEMO từ chối'),'DEMO-PHARM','pharmacy')
  with self.assertRaises(ValueError):self.issue(i)
 def test_16_append_only(self):
  i=self.create()
  with self.db.connect() as c:
   with self.assertRaises(sqlite3.IntegrityError):c.execute('DELETE FROM case_supply22 WHERE id=?',(i,))
 def test_17_concurrent_issue(self):
  i=self.create();self.review(i);out=[];errors=[]
  def work():
   try:out.append(self.issue(i))
   except Exception as e:errors.append(e)
  a,b=threading.Thread(target=work),threading.Thread(target=work);a.start();b.start();a.join();b.join()
  self.assertFalse(errors);self.assertEqual(len(out),2);self.assertEqual(out[0]['movement'],out[1]['movement']);self.assertEqual(self.qty(),7)
 def test_18_report_permissions(self):
  i=self.report('CASE')['id']
  with self.assertRaises(PermissionError):self.export(i,'docx','pharmacy')
  self.assertFalse(any(x['kind']=='CASE' for x in self.db.get('PH28',role='pharmacy')['reports']))
  with self.assertRaises(PermissionError):self.report('CASE',role='pharmacy')
 def test_19_snapshot_frozen(self):
  i=self.report('CASE')['id'];a=self.export(i,'docx');self.create();b=self.export(i,'docx');self.assertEqual(a['sha256'],b['sha256']);self.assertEqual(a['snapshot_sha256'],b['snapshot_sha256'])
 def test_20_review_independent(self):
  i=self.report('CASE')['id']
  with self.assertRaises(ValueError):self.p('report_review_v22',dict(id=i,note='DEMO'),'DEMO-ADMIN','admin')
  self.assertEqual(self.p('report_review_v22',dict(id=i,note='DEMO'),'DEMO-REVIEW','reviewer')['state'],'reviewed_draft')
  with self.assertRaises(sqlite3.IntegrityError):self.p('report_review_v22',dict(id=i,note='DEMO'),'DEMO-REVIEW','reviewer')
 def test_21_meta_strict(self):
  with self.assertRaises(ValueError):self.report('CASE',meta={**META,'number':'12/QĐ'})
 def test_22_period(self):
  with self.assertRaises(ValueError):self.p('report_create_v22',dict(kind='PERIOD',meta=META,start='2026-12-31',end='2026-01-01'),'DEMO-ADMIN','admin')
 def test_23_reports_8x3(self):
  v=self.v;self.db.post('referral',dict(visit=v,destination='DEMO-TUYEN',reason='DEMO'))
  with self.db.connect() as c:ref=c.execute('SELECT max(id) FROM referrals').fetchone()[0]
  hand=self.db.post('handover_draft_v15',dict(visit=v,destination='DEMO-TUYEN',situation='DEMO',background='DEMO',assessment='DEMO',recommendation='DEMO'))['id']
  request=self.create();self.review(request);self.issue(request)
  examples=os.environ.get('AM22_EXAMPLES')
  for kind in ('CASE','VISIT_LOG','REFERRAL','HANDOVER','STOCK','SUPPLY','ISSUE','PERIOD'): # V2.4 types covered in test_v24
   with self.subTest(kind=kind):
    i=self.report(kind,{'REFERRAL':ref,'HANDOVER':hand,'ISSUE':request}.get(kind,v))['id']
    for fmt in ('docx','xlsx','html'):
     r=self.export(i,fmt);raw=base64.b64decode(r['base64']);self.assertEqual(hashlib.sha256(raw).hexdigest(),r['sha256'])
     if fmt!='html':
      with zipfile.ZipFile(io.BytesIO(raw)) as z:
       self.assertIsNone(z.testzip())
       for path in z.namelist():ET.fromstring(z.read(path))
      if fmt=='docx':
       from docx import Document
       doc=Document(io.BytesIO(raw));self.assertGreater(len(doc.tables),1);self.assertTrue(any('DỰ THẢO' in x.text for x in doc.paragraphs));self.assertEqual(doc.sections[0].left_margin.mm,30.00375)
      else:
       from openpyxl import load_workbook
       wb=load_workbook(io.BytesIO(raw));self.assertTrue(wb.worksheets);self.assertTrue(all(c.data_type!='f' for s in wb for row in s for c in row));self.assertEqual(wb.active.freeze_panes,'A11')
     else:self.assertIn('DỰ THẢO',raw.decode());self.assertNotIn('<script',raw.decode())
     if examples:Path(examples,r['filename']).write_bytes(raw)
 def test_24_injection(self):
  p={'meta':META,'scope':{},'creator':'DEMO','created_vn':'2026-12-21T00:00:00+07:00','title':'DEMO','notice':'DEMO','sections':[dict(title='DEMO',headers=['Nội dung','Dữ liệu'],rows=[['=1+1','<script>alert(1)</script>']],widths=[1,1])]}
  from openpyxl import load_workbook
  wb=load_workbook(io.BytesIO(F.xlsx(p,1,'a'*64)));self.assertEqual(wb.active['A11'].data_type,'s');self.assertIn('&lt;script&gt;',F.html_report(p,1,'a'*64).decode())
 def test_25_report_append_only(self):
  i=self.report('CASE')['id']
  with self.db.connect() as c:
   with self.assertRaises(sqlite3.IntegrityError):c.execute('UPDATE reports22 SET digest=? WHERE id=?',('tamper',i))
 def test_26_no_issued_report_on_draft(self):
  i=self.create()
  with self.assertRaises(ValueError):self.report('ISSUE',i)
if __name__=='__main__':unittest.main(verbosity=2)
