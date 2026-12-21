"""Construct a relocatable unsigned app bundle; no native binary or Python bundled."""
import argparse,plistlib,shutil,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=['app.py','auth_v15.py','workflows_v15.py','vault_v15.py','model_gate_v15.py','military_drugs_v16.py','market_drugs_v17.py','national_drugs_v18.py','national_drugs_v19.py','drug_evidence_v19.py','advanced.py','dav_v14.py','registry_v13.py','vision_v13.py','quality_model.py','app.js','quality_v14.js','index.html','style.css','schema.sql','README.md','README_V1_5.md','DATA_DAV_V16.md','BUILD_EVIDENCE_V16.md','README_V1_6.md','DATA_DAV_V17.md','BUILD_EVIDENCE_V17.md','README_V1_8.md','DATA_DAV_V18.md','BUILD_EVIDENCE_V18.md','README_V1_9.md','DATA_DAV_V19.md','BUILD_EVIDENCE_V19.md','data','ui']
def build(dst):
 dst=Path(dst)
 if dst.exists():raise FileExistsError(dst)
 c=dst/'Contents';res=c/'Resources'/'app';res.mkdir(parents=True);(c/'MacOS').mkdir()
 for n in RUNTIME:
  p=ROOT/n
  if p.is_dir():shutil.copytree(p,res/n,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.sqlite','*.db','*.onnx'))
  else:shutil.copy2(p,res/n)
 exe=c/'MacOS'/'ArmyMedic';shutil.copy2(ROOT/'mac/launcher.sh',exe);exe.chmod(0o755)
 info={'CFBundleDevelopmentRegion':'vi','CFBundleDisplayName':'ARMY MEDIC AI V1.9 DEMO','CFBundleName':'ARMY MEDIC AI','CFBundleIdentifier':'vn.halong.armymedic.v19.demo','CFBundleExecutable':'ArmyMedic','CFBundleInfoDictionaryVersion':'6.0','CFBundlePackageType':'APPL','CFBundleShortVersionString':'1.9','CFBundleVersion':'190','LSMinimumSystemVersion':'12.0','LSArchitecturePriority':['arm64'],'NSHighResolutionCapable':True}
 (c/'Info.plist').write_bytes(plistlib.dumps(info));return dst
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('destination');a=p.parse_args();print(build(a.destination))
