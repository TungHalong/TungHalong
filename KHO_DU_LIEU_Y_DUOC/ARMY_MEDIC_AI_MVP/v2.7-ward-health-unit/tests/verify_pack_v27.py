"""Validate exact previous and new runtime file bytes, new app ZIP, seed and no operational data."""
import tarfile,hashlib,zipfile,os,stat,sqlite3,tempfile,plistlib,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def read_runtime(tar):
 with tarfile.open(tar) as t:
  return {m.name:('regular',sha(t.extractfile(m).read())) if m.isfile() else ('link',m.linkname) if m.issym() or m.islnk() else ('directory','') for m in t.getmembers() if m.name.startswith('runtime/')}
old,new,z=map(Path,sys.argv[1:])
p=new/'Quan y so V2.7 DEMO.app';res=p/'Contents/Resources';payload=res/'payload.tar.gz'
assert sha(payload.read_bytes())==(res/'payload.sha256').read_text().strip()
assert read_runtime(old)==read_runtime(payload)
with tarfile.open(payload) as t:
 for name in ('app/linkage_v22.py','app/reports_v22.py','app/report_formats_v22.py','app/books_v23.py','app/book_formats_v23.py','app/backup_v23.py','app/desktop_v27.py','app/care_v24.py','app/warehouse_v24.py','app/national_drugs_v26.py','app/ingredient_evidence_v26.py','app/quality_v26.py','app/camera_v26.js','app/app.py','app/app.js','app/ward_v27.py','app/auth_v15.py','app/index.html','app/style.css'):
  assert t.extractfile(name).read()==(Path(__file__).resolve().parents[1]/Path(name).name).read_bytes(),name
 with tempfile.TemporaryDirectory() as d:
  t.extract('seed/seed.sqlite',d,filter='data')
  with sqlite3.connect(Path(d)/'seed/seed.sqlite') as c:
   assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
   for tab in ('patients','visits','referrals','local_users','case_supply22','reports22','report_reviews22','supply_history22','movements','lots','books23','book_reviews23','period_closes23','episodes24','episode_visits24','followups24','referral_events24','stock_counts24','local_users','ward_brand27','ward_tasks27'):
    assert c.execute('SELECT count(*) FROM '+tab).fetchone()[0]==0,tab
with zipfile.ZipFile(z) as a:
 assert a.testzip() is None
 for f in new.rglob('*'):
  if f.is_file() and not f.is_symlink():assert a.read(str(f.relative_to(new)))==f.read_bytes()
 launcher=a.getinfo('Quan y so V2.7 DEMO.app/Contents/MacOS/ArmyMedic')
 assert (launcher.external_attr>>16)&stat.S_IXUSR
 assert plistlib.loads(a.read('Quan y so V2.7 DEMO.app/Contents/Info.plist'))['CFBundleShortVersionString']=='2.7'
print('PASS pinned inherited runtime exact file hashes, current code, clean SQLite seed, zip CRC/bytes/permissions, version 2.7')
