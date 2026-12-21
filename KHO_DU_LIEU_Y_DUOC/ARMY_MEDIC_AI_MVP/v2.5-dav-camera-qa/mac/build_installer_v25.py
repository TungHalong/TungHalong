"""Reproducible preparation of a self-contained Mac Apple Silicon installer.
Run build on any CPython Linux/macOS using exact downloaded runtime. DMG native finalization: hdiutil on Mac.
No runtime network action, no secrets or operation data included.
"""
import argparse,hashlib,json,os,plistlib,shutil,sqlite3,stat,struct,sys,tarfile,tempfile
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from desktop_v25 import counts,CATALOG_EXPECT,digest,validate_seed
from app import DB
from package_app import RUNTIME
# Package exact application runtime allow-list; prior medical data remains independent.
LOCK=json.loads((ROOT/'mac/runtime_lock_v21.json').read_text())
def contained(name):
 p=PurePosixPath(name)
 return not p.is_absolute() and '..' not in p.parts and bool(p.parts) and p.parts[0]=='python'
def runtime_validate(p):
 p=Path(p)
 expected=p.with_name('payload.sha256').read_text().strip()
 if digest(p)!=expected:raise ValueError('V2.1 source payload hash mismatch')
 with tarfile.open(p,'r:gz') as t:
  lock=json.load(t.extractfile('runtime/runtime_lock.json'))
  if lock!=LOCK:raise ValueError('Runtime lock mismatch')
  py=t.getmember('runtime/python/bin/python3.12')
  head=t.extractfile(py).read(12)
  if head[:4]!=b'\xcf\xfa\xed\xfe' or struct.unpack_from('<I',head,4)[0]!=0x0100000c:raise ValueError('Not Mach-O arm64')
  t.getmember('runtime/python/lib/python3.12/lib-dynload/_sqlite3.cpython-312-darwin.so')
  t.getmember('runtime/python/lib/python3.12/LICENSE.txt')
  for m in t.getmembers():
   if m.name.startswith('runtime/') and (not m.isfile() and not m.isdir() and not m.issym() and not m.islnk()):raise ValueError('Unexpected runtime type')
 return expected
def seed_make(dst):
 db=DB(str(dst))
 if counts(db)!=CATALOG_EXPECT:raise ValueError('Count mismatch')
 with db.connect() as c:
  if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('seed integrity')
  # V2.0 creates one fixed synthetic sample; keep seed empty. It is recreated at startup by the unchanged DEMO schema.
  assert [tuple(r) for r in c.execute('SELECT * FROM patients')]==[('DEMO-001','DEMO-A','Chưa xác định','Hồ sơ mô phỏng')]
  c.execute('DELETE FROM patients')
  c.commit()
  c.execute('PRAGMA journal_mode=DELETE')
 sha=digest(dst);validate_seed(dst,sha);return sha
def build(runtime,volume):
 runtime=Path(runtime).resolve();runtime_validate(runtime)
 volume=Path(volume).resolve();volume.mkdir(parents=True,exist_ok=False)
 app=volume/'ARMY MEDIC AI V2.5 DEMO.app'
 contents=app/'Contents';res=contents/'Resources';res.mkdir(parents=True);(contents/'MacOS').mkdir()
 with tempfile.TemporaryDirectory() as d:
  stage=Path(d);payload=stage/'payload';payload.mkdir();(payload/'app').mkdir();(payload/'runtime').mkdir();(payload/'seed').mkdir()
  with tarfile.open(runtime,'r:gz') as t:t.extractall(payload,members=[m for m in t.getmembers() if m.name.startswith('runtime/')],filter='data')
  for name in RUNTIME+['desktop_v25.py','README_V2_5.md']:
   src=ROOT/name;dst=payload/'app'/name
   if src.is_dir():shutil.copytree(src,dst,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.sqlite','*.db','*.onnx'))
   else:shutil.copy2(src,dst)
  seed=payload/'seed'/'seed.sqlite'
  sha=seed_make(seed);(payload/'seed'/'seed.sha256').write_text(sha+'\n')
  (payload/'runtime'/'runtime_lock.json').write_text(json.dumps(LOCK,indent=2)+'\n')
  with tarfile.open(res/'payload.tar.gz','x:gz',compresslevel=6) as t:
   for p in sorted(payload.iterdir()):t.add(p,arcname=p.name,recursive=True)
  (res/'payload.sha256').write_text(digest(res/'payload.tar.gz')+'\n')
 plist={'CFBundleDevelopmentRegion':'vi','CFBundleDisplayName':'ARMY MEDIC AI V2.5 DEMO','CFBundleName':'ARMY MEDIC AI','CFBundleIdentifier':'vn.halong.armymedic.v25.demo','CFBundleExecutable':'ArmyMedic','CFBundleInfoDictionaryVersion':'6.0','CFBundlePackageType':'APPL','CFBundleShortVersionString':'2.5','CFBundleVersion':'250','LSMinimumSystemVersion':'12.0','LSArchitecturePriority':['arm64'],'NSHighResolutionCapable':True}
 (contents/'Info.plist').write_bytes(plistlib.dumps(plist))
 exe=contents/'MacOS'/'ArmyMedic';shutil.copy2(ROOT/'mac/launcher_v25.sh',exe);exe.chmod(0o755)
 shutil.copy2(ROOT/'README_V2_5.md',volume/'HUONG_DAN_CAI_DAT.md')
 (volume/'Applications').symlink_to('/Applications',target_is_directory=True)
 return app
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--runtime',required=True);p.add_argument('--volume',required=True)
 a=p.parse_args();print(build(a.runtime,a.volume))
