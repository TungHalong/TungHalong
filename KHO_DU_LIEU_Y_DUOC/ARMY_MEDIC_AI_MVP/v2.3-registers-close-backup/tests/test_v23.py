import sys,unittest,tempfile,sqlite3,json,base64,hashlib,io,zipfile,os,time
from pathlib import Path
from datetime import datetime
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
import books_v23 as B,backup_v23 as K,linkage_v22 as L
from xml.etree import ElementTree as ET
META={'parent':'DEMO CẤP TRÊN','agency':'DEMO QUÂN Y','place':'Hạ Long','number':'…/…','sign_role':'Người lập','recipient':'DEMO NƠI NHẬN'}
REG='890100221626'
class V23(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.db=DB(str(cls.root/'demo.sqlite'))
  cls.day=datetime.now(L.VN).date().isoformat()
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def p(self,a,d,actor='DEMO-ADMIN',role='admin'):return self.db.post(a,d,actor,role)
 def visit(self,flags=None):
  return self.p('visit',dict(patient='DEMO-001',symptoms='DEMO <mô phỏng> & tiếng Việt',observations='DEMO',flags=flags or {k:'unknown' for k in FLAGS}))['id']
 def create(self,k='VISITS',a=None,b=None,prev=None,actor='DEMO-ADMIN',role='admin',**extra):
  a=a or self.day;b=b or a
  with self.db.connect() as c:
   if prev=='latest':
    r=c.execute('SELECT id FROM books23 WHERE kind=? AND start=? AND end=? ORDER BY id DESC LIMIT 1',(k,a,b)).fetchone();prev=r[0] if r else None
  d={'kind':k,'start':a,'end':b,'meta':META,'op_key':'op-'+os.urandom(12).hex(),'supersedes':prev,'note':'DEMO thử nghiệm',**extra}
  return self.p('book_create_v23',d,actor,role)
 def review(self,i,actor='DEMO-REVIEWER',role='admin'):return self.p('book_review_v23',{'id':i,'note':'DEMO đối soát'},actor,role)
 def read(self,i,role='admin'):return self.p('book_read_v23',{'id':i},role=role)
 def close(self,prev=None,**extra):return self.p('period_close_v23',{'start':self.day,'end':self.day,'op_key':'cl-'+os.urandom(12).hex(),'supersedes':prev,'note':'DEMO chốt kỳ',**extra})
 def test_01_roles(self):
  self.assertEqual(len(self.db.get('PH30')['types']),8);self.assertEqual(len(self.db.get('PH30',role='pharmacy')['types']),3)
  with self.assertRaises(PermissionError):self.db.get('PH31',role='medic')
  with self.assertRaises(PermissionError):self.db.get('PH32',role='reviewer')
 def test_02_template_hash(self):
  a=B.template('VISITS');self.assertEqual(a.pop('sha256'),L.sha(a))
 def test_03_period_boundary(self):
  with self.db.connect() as c:
   for ts in ('2025-05-01 16:59:59','2025-05-01 17:00:00','2025-05-02 16:59:59','2025-05-02 17:00:00'):
    c.execute('INSERT INTO visits(patient,symptoms,observations,flags,created) VALUES(?,?,?,?,?)',('DEMO-001','DEMO','DEMO','{}',ts))
   a=B.source(c,'VISITS','2025-05-02','2025-05-02')['rows'];self.assertEqual(len(a),2);self.assertEqual(a[0][2],'2025-05-01 17:00:00')
 def test_04_historical_balance(self):
  with self.db.connect() as c:
   lot=c.execute('INSERT INTO lots(reg,lot,expiry,qty,unit) VALUES(?,?,?,?,?)',(REG,'DEMO-HIST','2030-01-01',6,'viên')).lastrowid
   for qty,ts in [(10,'2025-04-01 00:00:00'),(4,'2025-05-01 17:00:00'),(-3,'2025-05-02 01:00:00'),(-5,'2025-05-02 17:00:00')]:
    c.execute('INSERT INTO movements(lot_id,delta,reason,at) VALUES(?,?,?,?)',(lot,qty,'DEMO',ts))
   r=next(x for x in B.source(c,'BALANCE','2025-05-02','2025-05-02')['rows'] if x[0]==lot)
   self.assertEqual(r[4:],[10,4,3,11]);self.assertEqual(r[4]+r[5]-r[6],r[7])
 def test_05_zero_empty(self):
  i=self.create(a='2020-01-01')['id'];r=self.read(i);self.assertEqual(r['payload']['book']['row_count'],0);self.assertEqual(len(r['payload']['sections']),2)
 def test_06_replay(self):
  key='same-op-key-00001';a=self.create(a='2020-01-02',op_key=key);b=self.create(a='2020-01-02',op_key=key);self.assertEqual(a['id'],b['id']);self.assertTrue(b['replay'])
  with self.assertRaises(ValueError):self.create(a='2020-01-03',op_key=key)
 def test_07_revision(self):
  a=self.create(a='2020-01-04');b=self.create(a='2020-01-04',prev=a['id']);self.assertEqual(b['version'],2)
  with self.assertRaises(ValueError):self.create(a='2020-01-04',prev=a['id'])
  self.assertEqual(self.read(a['id'])['digest'],a['digest'])
 def test_08_invalid_scope(self):
  with self.assertRaises(ValueError):self.create(a='2020-01-05',b='2019-01-01')
  with self.assertRaises(ValueError):self.create(a='2020-01-05',b='2024-01-01')
 def test_09_official_meta_block(self):
  with self.assertRaises(ValueError):self.create(a='2020-01-05',meta={**META,'number':'15/QĐ'})
 def test_10_domain(self):
  with self.assertRaises(PermissionError):self.create('VISITS',role='pharmacy')
  with self.assertRaises(PermissionError):self.create('BALANCE',role='medic')
  i=self.create('VISITS',a='2020-01-06')['id']
  with self.assertRaises(PermissionError):self.read(i,'pharmacy')
  self.assertNotIn(i,[x['id'] for x in self.db.get('PH30',role='pharmacy')['books']])
 def test_11_review(self):
  i=self.create(a='2020-01-07')['id']
  with self.assertRaises(ValueError):self.review(i,actor='DEMO-ADMIN')
  self.assertEqual(self.review(i)['state'],'reviewed')
  with self.assertRaises(sqlite3.IntegrityError):self.review(i)
 def test_12_immutable(self):
  i=self.create(a='2020-01-08')['id']
  with self.db.connect() as c:
   with self.assertRaises(sqlite3.IntegrityError):c.execute('UPDATE books23 SET digest=? WHERE id=?',('wrong',i))
   with self.assertRaises(sqlite3.IntegrityError):c.execute('DELETE FROM books23 WHERE id=?',(i,))
 def test_13_drift(self):
  self.visit();i=self.create(prev='latest')['id'];self.assertTrue(self.read(i)['current_source_matches']);self.visit();self.assertFalse(self.read(i)['current_source_matches'])
  with self.assertRaises(ValueError):self.review(i)
 def test_14_large_paging(self):
  with self.db.connect() as c:
   for _ in range(121):c.execute("INSERT INTO visits(patient,symptoms,observations,flags,created) VALUES('DEMO-001','DEMO','DEMO','{}','2024-01-01 00:00:00')")
  i=self.create(a='2024-01-01')['id'];p=self.read(i)['payload'];self.assertEqual(p['book']['row_count'],121);self.assertEqual([len(x['rows']) for x in p['sections'][1:]],[40,40,40,1])
 def test_15_limit(self):
  with self.db.connect() as c:
   c.executemany("INSERT INTO visits(patient,symptoms,observations,flags,created) VALUES('DEMO-001','DEMO','DEMO','{}','2024-02-01 00:00:00')",[() for _ in range(2401)])
  with self.assertRaises(ValueError):self.create(a='2024-02-01')
 def test_16_flags(self):
  with self.db.connect() as c:
   for f in ({k:'yes' for k in FLAGS},{k:'unknown' for k in FLAGS},{k:'no' for k in FLAGS},{}):
    c.execute('INSERT INTO visits(patient,symptoms,observations,flags,created) VALUES(?,?,?,?,?)',('DEMO-001','DEMO','DEMO',json.dumps(f),'2024-03-01 00:00:00'))
   self.assertEqual(B.source(c,'FLAGS','2024-03-01','2024-03-01')['rows'],[['2024-03-01',4,1,1,1,1]])
 def test_17_close_missing(self):
  with self.assertRaises(ValueError):self.close()
 def test_18_complete_close_exports_and_drift(self):
  v=self.visit();self.p('lot',dict(reg=REG,lot='DEMO-CLOSE',expiry='2030-01-01',qty=10,unit='DEMO'))
  with self.db.connect() as c:lot=c.execute('SELECT max(id) FROM lots').fetchone()[0]
  req=self.p('case_supply_create_v22',{'visit':v,'reg':REG,'qty':3,'reason':'DEMO kho','op_key':'close-req-0001'},'DEMO-MEDIC','medic')['id']
  self.p('case_supply_review_v22',{'id':req,'lot':lot,'note':'DEMO'},'DEMO-PHARM','pharmacy')
  self.p('case_supply_issue_v22',{'id':req,'note':'DEMO'},'DEMO-PHARM','pharmacy')
  self.p('referral',{'visit':v,'destination':'DEMO-TUYEN-TREN','reason':'DEMO lý do'})
  self.p('handover_draft_v15',dict(visit=v,destination='DEMO-TUYEN',situation='DEMO',background='DEMO',assessment='DEMO',recommendation='DEMO'))
  self.p('measurement_v15',dict(visit=v,observed=datetime.now(L.VN).isoformat(timespec='seconds'),code='spo2',value=None,unit='%',status='not_measured',method='DEMO'))
  ids=[]
  for k in B.TYPES:
   a=self.create(k,prev='latest');ids.append(a['id']);self.review(a['id'])
  z=self.p('period_check_v23',{'start':self.day,'end':self.day});self.assertTrue(z['ready'],z)
  h=self.close();self.assertTrue(self.p('period_read_v23',{'id':h['id']})['current_matches'])
  with tempfile.TemporaryDirectory() as t:
   for i in ids:
    for fmt in ('docx','xlsx','html'):
     r=self.p('book_export_v23',{'id':i,'format':fmt});data=base64.b64decode(r['base64']);self.assertEqual(hashlib.sha256(data).hexdigest(),r['sha256'])
     r2=self.p('book_export_v23',{'id':i,'format':fmt});self.assertEqual(r['sha256'],r2['sha256'])
     if fmt!='html':
      with zipfile.ZipFile(io.BytesIO(data)) as zf:
       self.assertIsNone(zf.testzip())
       for n in zf.namelist():ET.fromstring(zf.read(n))
       if fmt=='docx':self.assertIn(b'w:type="page"',zf.read('word/document.xml'))
     else:self.assertIn(b'break-after:page',data)
     output=os.environ.get('AM23_EXAMPLES')
     if output:Path(output,r['filename']).write_bytes(data)
  self.visit();self.assertFalse(self.p('period_read_v23',{'id':h['id']})['current_matches'])
  with self.assertRaises(ValueError):self.close(prev=h['id'])
 def test_19_backup(self):
  m=K.create(self.db,self.root);r=K.verify(self.root/'Backups23',m['id']);self.assertEqual(r,m)
  live=Path(self.db.path).read_bytes();p=K.restore(self.root,m['id']);self.assertFalse(p['live_replaced']);self.assertEqual(Path(self.db.path).read_bytes(),live)
  self.assertEqual(K.digest(self.root/'Restored23'/p['restored_file']),m['sha256'])
 def test_20_backup_corruption(self):
  m=K.create(self.db,self.root);p=self.root/'Backups23'/(m['id']+'.sqlite')
  with p.open('ab') as f:f.write(b'bad')
  with self.assertRaises(ValueError):K.verify(self.root/'Backups23',m['id'])
 def test_21_path_traversal(self):
  with self.assertRaises(ValueError):K.verify(self.root/'Backups23','../demo')
 def test_22_backup_roles(self):
  with self.assertRaises(PermissionError):K.process(self.db,self.root,'backup_list_v23',{},'medic')
 def test_23_backup_symlink(self):
  m=K.create(self.db,self.root);p=self.root/'Backups23'/(m['id']+'.sqlite');p.unlink();p.symlink_to(self.db.path)
  with self.assertRaises(ValueError):K.verify(self.root/'Backups23',m['id'])
if __name__=='__main__':unittest.main(verbosity=2)
