"""Aggregate-only evaluator for externally authorized predictions; no patient data bundled.
No model activation; all inputs assumed synthetic unless independently reviewed outside this tool.
"""
import json,math,re,argparse
ABSTAIN='ABSTAIN'
def wilson(k,n):
 if n==0:return None
 z=1.96;p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;w=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [max(0,c-w),min(1,c+w)]
def evaluate(data):
 if type(data)!=dict or set(data)!={'classes','rows','training_subject_tokens','validation_subject_tokens','model_sha256','dataset_sha256','mode'}:raise ValueError('Schema')
 if data['mode']!='SYNTHETIC_ONLY':raise ValueError('Clinical input not accepted by this DEMO tool')
 for k in ('model_sha256','dataset_sha256'):
  if not isinstance(data[k],str) or not re.fullmatch('[0-9a-f]{64}',data[k]):raise ValueError('Manifest hash')
 cls=data['classes'];rows=data['rows']
 if type(cls)!=list or not 2<=len(cls)<=100 or any(type(x)!=str or not re.fullmatch('SYN-[A-Z0-9-]{1,30}',x) for x in cls) or len(set(cls))!=len(cls):raise ValueError('Synthetic classes only')
 def tokens(x):
  if type(x)!=list or any(type(y)!=str or not re.fullmatch('SYN-[A-Z0-9-]{1,40}',y) for y in x) or len(set(x))!=len(x):raise ValueError('Synthetic tokens only')
  return set(x)
 train=tokens(data['training_subject_tokens']);val=tokens(data['validation_subject_tokens'])
 if train&val:raise ValueError('Split leakage')
 if type(rows)!=list or not 1<=len(rows)<=100000:raise ValueError('No evaluation rows')
 seen=set();groups={};matrix={c:{p:0 for p in cls+[ABSTAIN]} for c in cls};brier=0
 for r in rows:
  if type(r)!=dict or set(r)!={'subject','group','truth','prediction','probabilities'}:raise ValueError('Rows')
  subj=next(iter(tokens([r['subject']])));g=r['group'];t=r['truth'];p=r['prediction'];v=r['probabilities']
  if subj in seen|train|val:raise ValueError('Subject leakage or duplicate')
  if not isinstance(g,str) or not re.fullmatch('SYN-G[0-9]{1,3}',g) or t not in cls or p not in cls+[ABSTAIN] or type(v)!=dict or set(v)!=set(cls) or any(type(x) not in (float,int) or not math.isfinite(x) or not 0<=x<=1 for x in v.values()) or abs(sum(v.values())-1)>1e-6:raise ValueError('Invalid prediction')
  if p!=ABSTAIN and v[p]!=max(v.values()):raise ValueError('Prediction mismatch')
  seen.add(subj);matrix[t][p]+=1;brier+=sum((v[c]-(c==t))**2 for c in cls)
  a=groups.setdefault(g,[0,0,0]);a[0]+=1;a[1]+=p!=ABSTAIN;a[2]+=p==t
 n=len(rows);correct=sum(matrix[c][c] for c in cls);abstain=sum(matrix[c][ABSTAIN] for c in cls)
 return {'clinical_gate':'BLOCKED_UNVALIDATED','synthetic_only':True,'n':n,'coverage':(n-abstain)/n,'accuracy_all':correct/n,'accuracy_answered':correct/(n-abstain) if n>abstain else None,'multiclass_brier':brier/n,'matrix':matrix,'per_class':{c:{'n':sum(matrix[c].values()),'recall_including_abstention':matrix[c][c]/sum(matrix[c].values()) if sum(matrix[c].values()) else None,'wilson_95':wilson(matrix[c][c],sum(matrix[c].values()))} for c in cls},'groups':{g:{'n':a[0],'coverage':a[1]/a[0],'accuracy_all':a[2]/a[0],'wilson_95':wilson(a[2],a[0])} for g,a in groups.items()}}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input');a=p.parse_args()
 with open(a.input) as f:print(json.dumps(evaluate(json.load(f)),indent=2))
