import sys,tempfile,subprocess,sqlite3,hashlib,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from migrate_v25 import migrate
from app import DB
class Migration(unittest.TestCase):
 def test_legacy_copy(self):
  old=ROOT.parent/'V2_4'
  if not old.is_dir():self.skipTest('Cần source V2.4 gốc cạnh thư mục V2.5')
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);src=p/'old.sqlite';dst=p/'new.sqlite'
   code="""import sys
sys.path.insert(0,sys.argv[1])
from app import DB,FLAGS
db=DB(sys.argv[2])
v=db.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={x:'unknown' for x in FLAGS}))['id']
db.post('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'))
db.post('referral_state',dict(id=1))
"""
   subprocess.run([sys.executable,'-I','-c',code,str(old),str(src)],check=True)
   h=hashlib.sha256(src.read_bytes()).hexdigest()
   r=migrate(src,dst);self.assertTrue(r['source_untouched']);self.assertEqual(hashlib.sha256(src.read_bytes()).hexdigest(),h)
   db=DB(str(dst));x=db.post('referral_history_v24',dict(id=1));self.assertFalse(x['prior_history_unknown']);self.assertEqual(x['events'][-1]['state'],'simulated_sent')
   with self.assertRaises(ValueError):migrate(src,dst)
   with self.assertRaises(ValueError):migrate(dst,p/'next.sqlite')
if __name__=='__main__':unittest.main(verbosity=2)
