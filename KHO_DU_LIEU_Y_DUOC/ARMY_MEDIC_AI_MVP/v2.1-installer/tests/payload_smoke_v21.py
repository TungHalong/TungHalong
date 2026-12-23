"""Run the exact extracted app code and seed using host Linux Python (not Mach-O)."""
import hashlib,json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VOL=Path(os.environ['V21_VOLUME'])
p=VOL/'ARMY MEDIC AI V2.1 DEMO.app'/'Contents'/'Resources'/'payload.tar.gz'
with tempfile.TemporaryDirectory() as t:
 dest=Path(t)
 with tarfile.open(p) as z:
  members=[m for m in z.getmembers() if m.name.split('/')[0] in ('app','seed')]
  z.extractall(dest,members=members,filter='data')
 for f in ['app.py','desktop_v21.py','app.js','index.html']:
  assert (dest/'app'/f).read_bytes()==(ROOT/f).read_bytes(),f
 script="""import sys,pathlib
p=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(p/'app'))
import desktop_v21 as d
q=d.private_dir(p/'profile')
db,fresh=d.prepare(q,p/'seed'/'seed.sqlite',(p/'seed'/'seed.sha256').read_text().strip())
assert fresh
db=d.DB(str(db))
assert d.counts(db)==d.CATALOG_EXPECT
assert db.get('PH26')['ai_gate']=='BLOCKED_UNVALIDATED'
print('PASS actual payload app source with Linux Python:',d.counts(db))
"""
 subprocess.run([sys.executable,'-I','-B','-c',script,str(dest)],check=True)
