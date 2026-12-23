"""Run the exact extracted app code and seed using host Linux Python (not Mach-O)."""
import hashlib,json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VOL=Path(os.environ['V27_VOLUME'])
p=VOL/'Quan y so V2.7 DEMO.app'/'Contents'/'Resources'/'payload.tar.gz'
with tempfile.TemporaryDirectory() as t:
 dest=Path(t)
 with tarfile.open(p) as z:
  members=[m for m in z.getmembers() if m.name.split('/')[0] in ('app','seed')]
  z.extractall(dest,members=members,filter='data')
 for f in ['app.py','ward_v27.py','desktop_v27.py','app.js','index.html','linkage_v22.py','reports_v22.py','report_formats_v22.py','books_v23.py','book_formats_v23.py','backup_v23.py','care_v24.py','warehouse_v24.py','national_drugs_v26.py','ingredient_evidence_v26.py','quality_v26.py','camera_v26.js','data/quality_model_v26.json']:
  assert (dest/'app'/f).read_bytes()==(ROOT/f).read_bytes(),f
 script="""import sys,pathlib
p=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(p/'app'))
import desktop_v27 as d
q=d.private_dir(p/'profile')
db,fresh=d.prepare(q,p/'seed'/'seed.sqlite',(p/'seed'/'seed.sha256').read_text().strip())
assert fresh
db=d.DB(str(db))
assert d.counts(db)==d.CATALOG_EXPECT
for m in ('PH27','PH28','PH29','PH30','PH31','PH32','PH33','PH34','PH35','PH36','PH37','PH38','PH39'): assert db.get(m) is not None
with db.connect() as c:
 assert all(c.execute('SELECT count(*) FROM '+t).fetchone()[0]==0 for t in ('case_supply22','supply_history22','reports22','report_reviews22','books23','book_reviews23','period_closes23'))
assert db.get('PH38')['unit']=='Ban CHQS phường X'
assert len(db.get('PH39')['tasks'])==9
assert len(db.get('PH34')['sources'])==2
assert db.get('PH26')['ai_gate']=='BLOCKED_UNVALIDATED'
print('PASS actual payload app source with Linux Python:',d.counts(db))
"""
 subprocess.run([sys.executable,'-I','-B','-c',script,str(dest)],check=True)
