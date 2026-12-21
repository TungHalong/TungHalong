import sys,unittest,tempfile,sqlite3,json,uuid,base64,io,zipfile,hashlib,threading
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
import care_v24 as C,warehouse_v24 as W,backup_v23 as K
from datetime import timedelta
META=dict(parent='DEMO CẤP TRÊN',agency='DEMO QUÂN Y',place='Hạ Long',number='…/…',sign_role='Người lập',recipient='DEMO NƠI NHẬN')
REG='890100221626'
class V24(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name);cls.db=DB(str(cls.root/'demo.sqlite'))
  cls.db.post('patient',dict(code='DEMO-OTHER',group_code='DEMO-A',allergies='DEMO',history='DEMO'))
  with cls.db.connect() as c:
   for reg in ('893100414024','VD-32292-19','893110447024'):
    if not c.execute('SELECT 1 FROM products WHERE reg=?',(reg,)).fetchone():
     # Test fixture only; never distribute as drug evidence.
     c.execute("INSERT INTO products(reg,name,ingredients,form,route,release,source_url,source_status) VALUES(?,'DEMO FIXTURE ONLY','[]','DEMO','DEMO','DEMO','https://dav.gov.vn','pending')",(reg,))
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def p(self,a,d,actor='DEMO-MEDIC',role='medic'):
  return self.db.post(a,d,actor,role)
 def op(self,a,d,actor='DEMO-MEDIC',role='medic',key=None):return self.p(a,{'op_key':key or str(uuid.uuid4()),**d},actor,role)
 def visit(self,code='DEMO-001'):
  return self.p('visit',dict(patient=code,symptoms='DEMO mô phỏng <&>',observations='DEMO',flags={k:'unknown' for k in FLAGS}))['id']
 def episode(self):
  v=self.visit();e=self.op('episode_create_v24',dict(visit=v,title='DEMO đợt'))['id'];return e,v
 def read(self,i):return self.p('episode_read_v24',{'id':i})
 def attach(self,e,v):return self.op('episode_attach_v24',dict(id=e,visit=v))
 def follow(self,e):return self.op('followup_create_v24',dict(id=e,due=str(C.today()),note='DEMO lịch'))['followup']
 def resolve(self,f,v,state='recorded'):return self.op('followup_resolve_v24',dict(followup=f,state=state,visit=v,note='DEMO xác nhận'))
 def lot(self,reg=REG,batch=None,date=None,qty=10):
  b=batch or 'DEMO-'+uuid.uuid4().hex[:12].upper()
  self.db.post('lot',dict(reg=reg,lot=b,expiry=date or '2035-01-01',qty=qty,unit='DEMO'),role='pharmacy')
  with self.db.connect() as c:return c.execute('SELECT id FROM lots WHERE reg=? AND lot=?',(reg,b)).fetchone()[0]
 def count(self,i,n=9,k=None):return self.op('count_create_v24',dict(items=[dict(id=i,counted=n)],note='DEMO kiểm'),actor='DEMO-PHARM',role='pharmacy',key=k)
 def review(self,i,actor='DEMO-ADMIN'):return self.op('count_review_v24',dict(id=i,note='DEMO đối soát'),actor,'admin')
 def countread(self,i):return self.p('count_read_v24',dict(id=i),'DEMO-PHARM','pharmacy')
 def test_01_roles(self):
  for mod,role in [('PH33','pharmacy'),('PH34','medic'),('PH35','pharmacy')]:
   with self.assertRaises(PermissionError):self.db.get(mod,role=role)
  self.assertIn('episodes',self.db.get('PH33',role='reviewer'))
  self.assertIn('sources',self.db.get('PH34',role='reviewer'))
 def test_02_create_idempotency(self):
  v=self.visit();d=dict(visit=v,title='DEMO đợt');k='same-key-episode-0001';x=self.op('episode_create_v24',d,key=k);y=self.op('episode_create_v24',d,key=k);self.assertEqual(x['id'],y['id']);self.assertTrue(y['replay'])
  with self.assertRaises(ValueError):self.op('episode_create_v24',{**d,'title':'DEMO khác'},key=k)
 def test_03_single_assignment(self):
  e,v=self.episode()
  with self.assertRaises(ValueError):self.op('episode_create_v24',dict(visit=v,title='DEMO khác'))
  with self.assertRaises(ValueError):self.attach(e,v)
 def test_04_wrong_patient(self):
  e,_=self.episode()
  with self.assertRaises(ValueError):self.attach(e,self.visit('DEMO-OTHER'))
  self.assertEqual(len(self.read(e)['visits']),1)
 def test_05_attach_timeline(self):
  e,v=self.episode();v2=self.visit();self.attach(e,v2);self.assertEqual([x['id'] for x in self.read(e)['visits']],[v,v2])
 def test_06_followup_past(self):
  e,_=self.episode()
  with self.assertRaises(ValueError):self.op('followup_create_v24',dict(id=e,due=str(C.today()-timedelta(days=1)),note='DEMO'))
 def test_07_followup_same_day(self):
  e,_=self.episode();f=self.follow(e);self.assertEqual(self.read(e)['followups'][0]['status'],'due_today')
  v=self.visit();self.attach(e,v);self.resolve(f,v);self.assertEqual(self.read(e)['followups'][0]['status'],'recorded')
 def test_08_followup_old_visit(self):
  e,v=self.episode();v2=self.visit();self.attach(e,v2);f=self.follow(e)
  for old in (v,v2):
   with self.assertRaises(ValueError):self.resolve(f,old)
 def test_09_followup_cross_episode(self):
  e,_=self.episode();f=self.follow(e);_,v=self.episode()
  with self.assertRaises(ValueError):self.resolve(f,v)
 def test_10_close_pending(self):
  e,_=self.episode();f=self.follow(e)
  with self.assertRaises(ValueError):self.op('episode_close_v24',dict(id=e,note='DEMO đóng'))
  self.resolve(f,None,'cancelled');self.op('episode_close_v24',dict(id=e,note='DEMO đóng'));self.assertIsNotNone(self.read(e)['episode']['closed'])
  with self.assertRaises(ValueError):self.attach(e,self.visit())
 def test_11_reuse_followup_visit(self):
  e,_=self.episode();f=self.follow(e);g=self.follow(e);v=self.visit();self.attach(e,v);self.resolve(f,v)
  with self.assertRaises(ValueError):self.resolve(g,v)
 def test_12_append_only(self):
  e,v=self.episode()
  with self.db.connect() as c:
   for sql in ('DELETE FROM episodes24 WHERE id=?','UPDATE episode_visits24 SET actor=\'DEMO-X\' WHERE episode=?'):
    with self.assertRaises(sqlite3.IntegrityError):c.execute(sql,(e,))
 def test_13_no_review_write(self):
  with self.assertRaises(PermissionError):self.op('episode_create_v24',dict(visit=self.visit(),title='DEMO'),role='reviewer')
 def test_14_referral_history(self):
  v=self.visit();i=self.p('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'))['id'];k='referral-transition-0001'
  self.op('referral_advance_v24',dict(id=i,expected='draft'),key=k);self.assertTrue(self.op('referral_advance_v24',dict(id=i,expected='draft'),key=k)['replay'])
  with self.assertRaises(ValueError):self.op('referral_advance_v24',dict(id=i,expected='draft'))
  self.op('referral_advance_v24',dict(id=i,expected='simulated_sent'));r=self.p('referral_history_v24',dict(id=i))
  self.assertEqual([z['state'] for z in r['events']],['draft','simulated_sent','simulated_received']);self.assertFalse(r['prior_history_unknown'])
 def test_15_migration_baseline(self):
  v=self.visit()
  with self.db.connect() as c:
   i=c.execute("INSERT INTO referrals(visit,destination,reason,state) VALUES(?,'DEMO-UP','DEMO','simulated_received')",(v,)).lastrowid;C.setup(c);C.setup(c)
  r=self.p('referral_history_v24',dict(id=i));self.assertTrue(r['prior_history_unknown']);self.assertEqual(len(r['events']),1);self.assertEqual(r['events'][0]['kind'],'migration_baseline')
 def test_16_detect_ref_drift(self):
  i=self.p('referral',dict(visit=self.visit(),destination='DEMO-UP',reason='DEMO'))['id']
  with self.db.connect() as c:c.execute("UPDATE referrals SET state='simulated_sent' WHERE id=?",(i,))
  self.assertFalse(self.p('referral_history_v24',dict(id=i))['consistent'])
  with self.assertRaises(ValueError):self.op('referral_advance_v24',dict(id=i,expected='simulated_sent'))
 def test_17_source_exact(self):
  with self.db.connect() as c:
   self.assertEqual(len(W.sources(c)),2)
   self.assertEqual(len(W.matches(c,'893110447024','DEMO-0125')),1);self.assertEqual(W.matches(c,'893110447024','DEMO-125'),[])
   self.assertEqual(len(W.matches(c,'VD-32292-19','DEMO-110224')),1);self.assertEqual(W.matches(c,'VD-32292-19','DEMO-110225'),[])
 def test_18_expiry(self):
  i=self.lot(date=str(W.today()));j=self.db.get('PH34',role='pharmacy',q=REG);r=next(z for z in j['lots'] if z['id']==i);self.assertEqual(r['expiry_flag'],'expired_or_due');self.assertFalse(r['release_allowed'])
 def test_19_guard_legacy(self):
  i=self.lot('893110447024','DEMO-0125')
  with self.assertRaises(ValueError):self.db.post('adjust',dict(id=i,delta=-1,reason='DEMO'))
  with self.assertRaises(ValueError):self.db.post('stock_adjust_once',dict(id=i,delta=-1,reason='DEMO',key='DEMO-RECALL1'))
  j=self.db.post('stock_plan',dict(reg='893110447024',unit='DEMO',qty=1,asof=str(W.today())));self.assertIn({'id':i,'reason':'batch_source_match'},j['excluded'])
 def test_20_linked_guard(self):
  i=self.lot('893100414024','DEMO-110224');v=self.visit()
  r=self.db.post('case_supply_create_v22',dict(op_key='test-recall-link1',visit=v,reg='893100414024',qty=1,reason='DEMO'),actor='DEMO-MEDIC',role='medic')['id']
  with self.assertRaises(ValueError):self.db.post('case_supply_review_v22',dict(id=r,lot=i,note='DEMO'),actor='DEMO-PHARM',role='pharmacy')
 def test_21_counts_no_adjust(self):
  i=self.lot();r=self.count(i,7);p=self.countread(r['id']);self.assertEqual(p['payload']['rows'][0]['difference'],-3)
  with self.db.connect() as c:self.assertEqual(W.snapshot(c,i)['qty'],10)
  self.review(r['id']);self.assertTrue(self.countread(r['id'])['review'])
 def test_22_count_same_actor(self):
  r=self.count(self.lot())
  with self.assertRaises(ValueError):self.review(r['id'],'DEMO-PHARM')
 def test_23_count_drift_even_same_qty(self):
  i=self.lot();r=self.count(i)
  for d in (1,-1):self.db.post('adjust',dict(id=i,delta=d,reason='DEMO'))
  self.assertFalse(self.countread(r['id'])['source_current'])
  with self.assertRaises(ValueError):self.review(r['id'])
 def test_24_count_invalid_duplicate(self):
  i=self.lot()
  for a in ([dict(id=i,counted=1),dict(id=i,counted=1)],[dict(id=i,counted=True)],[dict(id=i,counted=-1)]):
   with self.assertRaises(ValueError):self.op('count_create_v24',dict(items=a,note='DEMO'),role='pharmacy')
 def test_25_count_replay(self):
  i=self.lot();a=self.count(i,k='count-identical-00001');b=self.count(i,k='count-identical-00001');self.assertEqual(a['id'],b['id']);self.assertTrue(b['replay'])
 def test_26_page_bounds(self):
  with self.assertRaises(ValueError):self.p('warehouse_page_v24',dict(query='',offset=0,limit=201,near=90),'DEMO-PHARM','pharmacy')
  r=self.p('warehouse_page_v24',dict(query='',offset=0,limit=1,near=90),'DEMO-PHARM','pharmacy');self.assertLessEqual(len(r['lots']),1)
 def test_27_reports(self):
  e,v=self.episode();i=self.p('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'))['id'];a=self.count(self.lot())['id'];self.review(a)
  for k,ref in [('EPISODE',e),('REFERRAL_HISTORY',i),('STOCK_COUNT',a)]:
   x=self.db.post('report_create_v22',dict(kind=k,ref=ref,meta=META))['id']
   for fmt in ('docx','xlsx','html'):
    p=self.db.post('report_export_v22',dict(id=x,format=fmt));raw=base64.b64decode(p['base64']);self.assertEqual(hashlib.sha256(raw).hexdigest(),p['sha256']);self.assertTrue(p['filename'].startswith('AM24-'))
    if fmt!='html':
     with zipfile.ZipFile(io.BytesIO(raw)) as z:self.assertIsNone(z.testzip())
    else:self.assertIn(b'AM24-',raw)
    out=__import__('os').environ.get('AM24_EXAMPLES')
    if out:Path(out,p['filename']).write_bytes(raw)
 def test_28_backup(self):
  r=K.create(self.db,self.root);self.assertIn('episodes24',r['counts']);self.assertIn('stock_counts24',r['counts']);self.assertEqual(r['counts']['recall_batches24'],2);self.assertFalse(K.restore(self.root,r['id'])['live_replaced'])
 def test_29_race(self):
  v=self.visit();out=[];err=[]
  def f():
   try:out.append(self.op('episode_create_v24',dict(visit=v,title='DEMO'),key='same-race-key-00001'))
   except Exception as e:err.append(str(e))
  a=threading.Thread(target=f);b=threading.Thread(target=f);a.start();b.start();a.join();b.join();self.assertFalse(err);self.assertEqual(out[0]['id'],out[1]['id'])
if __name__=='__main__':unittest.main(verbosity=2)
