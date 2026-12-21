"""Linux installer, seed, offline HTTP, desktop controls, and archive tests.
The bundled Mach-O is only inspected here; not executed on Linux."""
import hashlib,io,json,os,plistlib,queue,sqlite3,stat,struct,subprocess,sys,tarfile,tempfile,threading,time,unittest,urllib.error,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'mac')]
from app import DB,serve
import desktop_v21 as d
from build_installer_v21 import runtime_validate,LOCK
VOL=Path(os.environ.get('V21_VOLUME', str(ROOT.parent/'MAC_V2_1_RELEASE_VOLUME')))
RUNTIME=Path(os.environ.get('V21_RUNTIME','/tmp/v21_download/python-arm64.tar.gz'))
APP=VOL/'ARMY MEDIC AI V2.1 DEMO.app'/'Contents';PAY=APP/'Resources'/'payload.tar.gz'
class Package(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();cls.root=Path(cls.tmp.name)
  with tarfile.open(PAY) as t:
   for name in ('seed/seed.sqlite','seed/seed.sha256'):t.extract(t.getmember(name),cls.root,filter='data')
  cls.seed=cls.root/'seed'/'seed.sqlite';cls.sha=(cls.root/'seed'/'seed.sha256').read_text().strip()
 @classmethod
 def tearDownClass(cls):cls.tmp.cleanup()
 def test_plist(self):
  j=plistlib.loads((APP/'Info.plist').read_bytes());self.assertEqual(j['CFBundleShortVersionString'],'2.1');self.assertEqual(j['LSArchitecturePriority'],['arm64']);self.assertEqual(j['CFBundleExecutable'],'ArmyMedic')
 def test_launcher_mode(self):
  self.assertTrue(os.access(APP/'MacOS'/'ArmyMedic',os.X_OK));subprocess.run(['bash','-n',str(APP/'MacOS'/'ArmyMedic')],check=True)
 def test_no_runtime_network(self):
  s=(APP/'MacOS'/'ArmyMedic').read_text();self.assertNotIn('curl ',s);self.assertNotIn('pip install',s);self.assertIn('runtime/python/bin/python3.12',s);self.assertIn('-I -B',s)
 def test_release_sha(self):runtime_validate(RUNTIME)
 def test_payload_sha(self):self.assertEqual(d.digest(PAY),(APP/'Resources'/'payload.sha256').read_text().strip())
 def test_real_mach_o(self):
  with tarfile.open(PAY) as t:
   for n in ('runtime/python/bin/python3.12','runtime/python/lib/python3.12/lib-dynload/_sqlite3.cpython-312-darwin.so','runtime/python/lib/libpython3.12.dylib'):
    head=t.extractfile(n).read(8);self.assertEqual(head[:4],b'\xcf\xfa\xed\xfe');self.assertEqual(struct.unpack_from('<I',head,4)[0],0x100000c)
 def test_payload_catalog_and_license(self):
  with tarfile.open(PAY) as t:
   names=set(t.getnames());self.assertIn('runtime/python/lib/python3.12/LICENSE.txt',names);self.assertIn('app/data/national_v20/records_01.json',names);self.assertIn('app/desktop_v21.py',names);self.assertFalse(any(n.endswith(('.onnx','.sqlite-wal','.sqlite-shm')) for n in names))
   self.assertEqual([n for n in names if n.endswith('.sqlite')],['seed/seed.sqlite'])
 def test_seed_clean(self):d.validate_seed(self.seed,self.sha)
 def test_seed_tamper(self):
  with self.assertRaises(ValueError):d.validate_seed(self.seed,'0'*64)
 def test_first_launch_and_no_overwrite(self):
  with tempfile.TemporaryDirectory() as temp:
   root=d.private_dir(Path(temp)/'profile');p,fresh=d.prepare(root,self.seed,self.sha);self.assertTrue(fresh);self.assertEqual(d.digest(p),self.sha)
   db=DB(str(p));self.assertEqual(d.counts(db),d.CATALOG_EXPECT)
   with db.connect() as c:c.execute("INSERT INTO patients VALUES('DEMO-TEST','DEMO-G','unknown','synthetic')")
   before=d.digest(p);p2,fresh2=d.prepare(root,self.seed,'0'*64);self.assertEqual((p,False),(p2,fresh2));self.assertEqual(d.digest(p),before);self.assertEqual(p.stat().st_mode&0o777,0o600)
 def test_symlink_rejected(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);(root/'link').symlink_to(self.seed);self.assertRaises(ValueError,d.private_file,root/'link')
   (root/'dir_link').symlink_to(root,target_is_directory=True);self.assertRaises(ValueError,d.private_dir,root/'dir_link')
 def test_lease(self):
  with tempfile.TemporaryDirectory() as temp:
   root=d.private_dir(Path(temp)/'profile')
   with d.lease(root) as first:
    self.assertTrue(first)
    with d.lease(root) as second:self.assertFalse(second)
   with d.lease(root) as first:self.assertTrue(first)
 def test_local_url(self):
  self.assertEqual(d.local_url('http://127.0.0.1:1000'),'http://127.0.0.1:1000')
  for u in ('https://127.0.0.1:1','http://example.org:80','http://127.0.0.1:99999','http://127.0.0.1:2/path','http://127.0.0.1:0'):self.assertRaises(ValueError,d.local_url,u)
 def test_backup_restore_separate(self):
  with tempfile.TemporaryDirectory() as temp:
   root=d.private_dir(Path(temp)/'profile');p,_=d.prepare(root,self.seed,self.sha);db=DB(str(p))
   b=d.backup(root,db);self.assertEqual(b.stat().st_mode&0o777,0o600)
   before=d.digest(p);r=d.restore_demo(root,b);self.assertNotEqual(r,p);self.assertEqual(d.digest(p),before)
   with sqlite3.connect(r) as c:self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
 def test_live_setup_roles_dynamic_port_backup_stop(self):
  with tempfile.TemporaryDirectory() as temp:
   root=d.private_dir(Path(temp)/'profile');p,_=d.prepare(root,self.seed,self.sha);db=DB(str(p));q=queue.Queue()
   th=threading.Thread(target=serve,args=(db,0,False),kwargs={'on_ready':lambda url,secret:q.put((url,secret)),'desktop_controls':lambda a:d.backup(root,db).name},daemon=True);th.start()
   url,secret=q.get(timeout=15);self.assertNotIn(secret,url)
   def req(path,data=None,token=None,origin=url,code=200):
    headers={}
    if token:headers['X-Token']=token
    if data is not None:headers.update({'Content-Type':'application/json','Origin':origin})
    req=urllib.request.Request(url+'/api/'+path,data=json.dumps(data).encode() if data is not None else None,headers=headers)
    try:
     with urllib.request.urlopen(req,timeout=10) as r:self.assertEqual(r.status,code);return json.load(r)
    except urllib.error.HTTPError as e:self.assertEqual(e.code,code);return json.load(e)
   try:
    self.assertTrue(req('session')['needs_setup']);req('desktop_backup_v21',{},code=401)
    req('setup',{'setup':secret,'code':'DEMO-ADMIN','password':'TEST-ONLY-V21-2026!'})
    tok=req('login',{'code':'DEMO-ADMIN','password':'TEST-ONLY-V21-2026!'})['token']
    self.assertTrue(req('PH20',token=tok)['desktop_controls'])
    req('desktop_backup_v21',{'path':'/tmp/x'},tok,code=400)
    req('desktop_backup_v21',{},tok,origin='https://evil.invalid',code=403)
    req('user_create',{'code':'DEMO-MEDIC','role':'medic','password':'TEST-ONLY-MEDIC-V21!'},tok)
    med=req('login',{'code':'DEMO-MEDIC','password':'TEST-ONLY-MEDIC-V21!'})['token']
    req('desktop_backup_v21',{},med,code=403);req('desktop_stop_v21',{},med,code=403)
    b=req('desktop_backup_v21',{},tok)['backup'];self.assertTrue((root/'Backups'/b).is_file())
    self.assertEqual(req('PH23',token=tok)['stats']['documentary_observations'],9168)
    self.assertTrue(req('desktop_stop_v21',{},tok)['ok']);th.join(4);self.assertFalse(th.is_alive())
   finally:pass
if __name__=='__main__':unittest.main()
