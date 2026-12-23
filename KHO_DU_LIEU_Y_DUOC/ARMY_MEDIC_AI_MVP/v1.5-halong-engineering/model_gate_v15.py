"""Offline audit for research manifests only; never enables dermatology inference."""
import argparse,json,re
from pathlib import Path
SHA=re.compile(r'^[0-9a-f]{64}$')
TOKEN=re.compile(r'^[A-Za-z0-9_-]{1,48}$')
SPLITS={'train','validation','test'}
def gate_status():
 return {'clinical_enabled':False,'mode':'research_manifest_only','requires':['license and data-use approval','independent patient-level external validation','label and skin-tone coverage','calibration and abstention analysis','clinical governance approval'],'reason':'No independently validated model; no disease prediction.'}
def audit_manifest(rows,labels):
 if not isinstance(labels,list) or not labels or any(not isinstance(x,str) or not TOKEN.fullmatch(x) for x in labels) or len(set(labels))!=len(labels):raise ValueError('Invalid label vocabulary')
 if not isinstance(rows,list) or not rows:raise ValueError('Empty manifest')
 patients={};images={};counts={s:{l:0 for l in labels} for s in sorted(SPLITS)};issues=set();valid=0
 for row in rows:
  if not isinstance(row,dict) or set(row)!={'subject_token','image_sha256','label','split'}:issues.add('invalid_fields');continue
  sub,sha,label,split=(row[k] for k in ('subject_token','image_sha256','label','split'))
  if not isinstance(sub,str) or not SHA.fullmatch(sub) or not isinstance(sha,str) or not SHA.fullmatch(sha) or not isinstance(label,str) or label not in labels or not isinstance(split,str) or split not in SPLITS:issues.add('invalid_value');continue
  valid+=1;counts[split][label]+=1
  patients.setdefault(sub,set()).add(split)
  if sha in images:
   issues.add('duplicate_image')
   if images[sha][0]!=split:issues.add('image_split_leakage')
   if images[sha][1]!=label:issues.add('image_label_conflict')
  else:images[sha]=(split,label)
 if any(len(x)>1 for x in patients.values()):issues.add('subject_split_leakage')
 if any(n==0 for c in counts.values() for n in c.values()):issues.add('missing_split_label')
 return {'rows':len(rows),'valid_rows':valid,'aggregate_counts':counts,'unique_subject_tokens':len(patients),'unique_image_hashes':len(images),'issues':sorted(issues),'manifest_checks_pass':not issues,'clinical_enabled':False,'limitations':'Hash/token checks cannot prove subject independence, label accuracy, license, de-identification, safety, or clinical performance.'}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('labels',type=Path);a=p.parse_args()
 print(json.dumps(audit_manifest(json.loads(a.manifest.read_text()),json.loads(a.labels.read_text())),indent=2))
