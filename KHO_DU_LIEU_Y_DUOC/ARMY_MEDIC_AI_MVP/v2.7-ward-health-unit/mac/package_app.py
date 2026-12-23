"""Construct a relocatable unsigned app bundle; no native binary or Python bundled."""
import argparse,plistlib,shutil,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=['ward_v27.py','national_drugs_v26.py','drug_evidence_v26.py','ingredient_evidence_v26.py','quality_v26.py','skin_library_v26.py','camera_v26.js','national_drugs_v25.py','drug_evidence_v25.py','skin_library_v25.py','quality_v25.py','camera_v25.js','care_v24.py','warehouse_v24.py','books_v23.py','book_formats_v23.py','backup_v23.py','linkage_v22.py','reports_v22.py','report_formats_v22.py','app.py','auth_v15.py','workflows_v15.py','vault_v15.py','model_gate_v15.py','military_drugs_v16.py','market_drugs_v17.py','national_drugs_v18.py','national_drugs_v19.py','drug_evidence_v19.py','national_drugs_v20.py','drug_evidence_v20.py','withdrawal_v20.py','company_v20.py','skin_review_v20.py','advanced.py','dav_v14.py','registry_v13.py','vision_v13.py','quality_model.py','app.js','quality_v14.js','index.html','style.css','schema.sql','README.md','README_V1_5.md','DATA_DAV_V16.md','BUILD_EVIDENCE_V16.md','README_V1_6.md','DATA_DAV_V17.md','BUILD_EVIDENCE_V17.md','README_V1_8.md','DATA_DAV_V18.md','BUILD_EVIDENCE_V18.md','README_V1_9.md','DATA_DAV_V19.md','BUILD_EVIDENCE_V19.md','README_V2_0.md','DATA_DAV_V20.md','BUILD_EVIDENCE_V20.md','data','ui']
def build(dst):
 dst=Path(dst)
 if dst.exists():raise FileExistsError(dst)
 c=dst/'Contents';res=c/'Resources'/'app';res.mkdir(parents=True);(c/'MacOS').mkdir()
 for n in RUNTIME:
  p=ROOT/n
  if p.is_dir():shutil.copytree(p,res/n,ignore=shutil.ignore_patterns('__pycache__','*.pyc','*.sqlite','*.db','*.onnx'))
  else:shutil.copy2(p,res/n)
 exe=c/'MacOS'/'ArmyMedic';shutil.copy2(ROOT/'mac/launcher.sh',exe);exe.chmod(0o755)
 info={'CFBundleDevelopmentRegion':'vi','CFBundleDisplayName':'ARMY MEDIC AI V2.0 DEMO','CFBundleName':'ARMY MEDIC AI','CFBundleIdentifier':'vn.halong.armymedic.v20.demo','CFBundleExecutable':'ArmyMedic','CFBundleInfoDictionaryVersion':'6.0','CFBundlePackageType':'APPL','CFBundleShortVersionString':'2.0','CFBundleVersion':'200','LSMinimumSystemVersion':'12.0','LSArchitecturePriority':['arm64'],'NSHighResolutionCapable':True}
 (c/'Info.plist').write_bytes(plistlib.dumps(info));return dst
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('destination');a=p.parse_args();print(build(a.destination))
