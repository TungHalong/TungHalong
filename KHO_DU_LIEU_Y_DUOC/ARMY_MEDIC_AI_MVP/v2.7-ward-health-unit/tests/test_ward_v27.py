import base64,concurrent.futures,sqlite3,struct,tempfile,unittest,zlib,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import ward_v27 as W,auth_v15,backup_v23
from app import DB,FLAGS
def png(w=2,h=2,extra=b'',bad_filter=False):
 raw=bytes([5 if bad_filter else 0])+b'\x11\x22\x33'*w
 return base64.b64encode(b'\x89PNG\r\n\x1a\n'+W.png_chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+extra+W.png_chunk(b'IDAT',zlib.compress(raw*h))+W.png_chunk(b'IEND',b'')).decode()
def cfg(rev=0,logo=None,**kw):return dict(expected=rev,app_name='Quân y số',unit='Ban CHQS phường X',parent='Cấp trên DEMO',place='Phường X',recipient='Nơi nhận DEMO',logo=logo)|kw
class Brand(unittest.TestCase):
 def setUp(self):
  self.c=sqlite3.connect(':memory:');self.c.row_factory=sqlite3.Row;W.setup(self.c)
 def tearDown(self):self.c.close()
 def test_default(self):self.assertEqual(W.brand(self.c),W.DEFAULT)
 def test_persist(self):
  j=W.process(self.c,'ward_brand_save_v27',cfg(logo=png(),unit='Ban CHQS phường Y'),'DEMO-A','admin')
  self.assertEqual(j['revision'],1);self.assertEqual(j['unit'],'Ban CHQS phường Y');self.assertTrue(j['logo'])
  self.assertEqual(W.save_brand(self.c,cfg(1, None),'DEMO-A')['logo'],j['logo'])
  self.assertEqual(W.save_brand(self.c,cfg(2,''),'DEMO-A')['logo'],'')
 def test_metadata_removed(self):
  j=W.normalize_logo(png(extra=W.png_chunk(b'tEXt',b'author\0DEMO')))
  self.assertNotIn(b'tEXt',base64.b64decode(j));self.assertEqual(W.normalize_logo(j),j)
 def test_png_reject(self):
  malformed=[base64.b64encode(b'<svg/>').decode(),'not base64',png(w=321),png(bad_filter=True),png(extra=W.png_chunk(b'acTL',b'bad')),png()[:-4],png()+'junk']
  for x in malformed:
   with self.subTest(x=x[:20]),self.assertRaises(ValueError):W.normalize_logo(x)
 def test_stale(self):
  W.save_brand(self.c,cfg(),'DEMO-A')
  with self.assertRaises(ValueError):W.save_brand(self.c,cfg(),'DEMO-B')
 def test_readonly(self):
  for r in ('medic','pharmacy','reviewer'):
   with self.assertRaises(PermissionError):W.process(self.c,'ward_brand_save_v27',cfg(),'DEMO-A',r)
 def test_invalid(self):
  for d in [cfg(unit='<script>'),cfg(unit='x\u202e'),cfg(unit='a'*81),cfg(expected=True),cfg(logo={'url':'bad'}),cfg(actor='DEMO-FORGE')]:
   with self.subTest(d=repr(d)[:100]),self.assertRaises(ValueError):W.save_brand(self.c,d,'DEMO-A')
 def test_immutable(self):
  W.save_brand(self.c,cfg(),'DEMO-A')
  with self.assertRaises(sqlite3.IntegrityError):self.c.execute("UPDATE ward_brand27 SET unit='bad'")
  with self.assertRaises(sqlite3.IntegrityError):self.c.execute('DELETE FROM ward_brand27')
class Ward(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.db=DB(cls.tmp.name+'/test.sqlite');cls.today=str(W.care_v24.today())
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def test_domains(self):
  for role,n in [('admin',9),('medic',5),('pharmacy',4),('reviewer',8)]:
   j=self.db.get('PH39',role=role);self.assertEqual(len(j['tasks']),n);self.assertEqual(j['editable'],role!='reviewer')
  j=self.db.get('PH39',role='pharmacy');self.assertFalse(any(t['domain']=='clinical' for t in j['tasks']));self.assertFalse(any(x['module']=='PH03' for x in j['metrics']))
  self.assertFalse(any(x['module']=='PH34' for x in self.db.get('PH39',role='medic')['metrics']))
 def test_role_action(self):
  for role in auth_v15.ROLES:self.assertTrue({'PH38','PH39'}<=auth_v15.MODULES[role])
  self.assertNotIn('ward_task_v27',auth_v15.ACTIONS['reviewer'])
 def test_task_state_history(self):
  j=self.db.post('ward_task_v27',dict(day='2020-01-01',task='visit_log',expected=0,state='done'),'DEMO-M','medic')
  x=next(x for x in j['tasks'] if x['key']=='visit_log');self.assertEqual((x['revision'],x['actor'],x['state']),(1,'DEMO-M','done'))
  self.db.post('ward_task_v27',dict(day='2020-01-01',task='visit_log',expected=1,state='blocked'),'DEMO-M','medic')
  with self.db.connect() as c:
   self.assertEqual(c.execute("SELECT count(*) FROM ward_tasks27 WHERE day='2020-01-01'").fetchone()[0],2)
   with self.assertRaises(sqlite3.IntegrityError):c.execute("DELETE FROM ward_tasks27")
  self.assertEqual(next(x for x in self.db.get('PH39', '2020-01-02')['tasks'] if x['key']=='visit_log')['state'],'pending')
 def test_task_denied(self):
  d=dict(day=self.today,task='visit_log',expected=0,state='done')
  for role in ('reviewer','pharmacy'):
   with self.assertRaises(PermissionError):self.db.post('ward_task_v27',d,'DEMO-X',role)
 def test_invalid_day(self):
  for d in ('2026-02-30','2026-1-1','1900-01-01','9999-01-01',None):
   with self.subTest(d=d),self.assertRaises(ValueError):self.db.post('ward_day_v27',{'day':d})
 def test_bad_task(self):
  for bad in [dict(task='unknown'),dict(expected=True),dict(state='pending'),dict(state='INVALID'),dict(actor='DEMO-FORGE')]:
   d=dict(day='2020-01-03',task='count',expected=0,state='done')|bad
   with self.assertRaises(ValueError):self.db.post('ward_task_v27',d,'DEMO-A','admin')
 def test_concurrency(self):
  d=dict(day='2020-01-04',task='backup',expected=0,state='done')
  def work(n):
   try:self.db.post('ward_task_v27',d,'DEMO-A','admin');return True
   except ValueError:return False
  with concurrent.futures.ThreadPoolExecutor(2) as ex:self.assertEqual(sorted(ex.map(work,range(2))),[False,True])
 def test_actual_counts(self):
  j=self.db.get('PH39');before=next(x['count'] for x in j['metrics'] if x['module']=='PH03')
  v=self.db.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={k:'unknown' for k in FLAGS}))['id']
  self.db.post('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'))
  j=self.db.get('PH39');self.assertEqual(next(x['count'] for x in j['metrics'] if x['module']=='PH03'),before+1)
  self.assertGreaterEqual(next(x['count'] for x in j['metrics'] if x['module']=='PH35'),1)
 def test_dashboard_role_scope(self):
  j=self.db.get('PH01',role='pharmacy');self.assertNotIn('patients',j['counts']);self.assertFalse(j['recent']);self.assertEqual(j['catalog_summary']['documentary_observations'],13337)
  j=self.db.get('PH01',role='medic');self.assertNotIn('lots',j['counts']);self.assertEqual(j['catalog_summary']['reference_cards'],54)
 def test_catalog_preserved(self):
  self.assertEqual(self.db.get('PH23')['stats']['documentary_observations'],13337)
  self.assertEqual(self.db.get('PH10')['cards'].__len__(),54)
  self.assertEqual(self.db.get('PH26')['ai_gate'],'BLOCKED_UNVALIDATED')
 def test_backup_new_tables(self):
  with tempfile.TemporaryDirectory() as p:
   j=backup_v23.create(self.db,Path(p));self.assertIn('ward_tasks27',j['counts']);self.assertIn('ward_brand27',j['counts']);self.assertEqual(backup_v23.verify(Path(p)/'Backups23',j['id'])['sha256'],j['sha256'])
 def test_integrity(self):
  with self.db.connect() as c:
   self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok');self.assertFalse(c.execute('PRAGMA foreign_key_check').fetchall())
if __name__=='__main__':unittest.main(verbosity=2)
