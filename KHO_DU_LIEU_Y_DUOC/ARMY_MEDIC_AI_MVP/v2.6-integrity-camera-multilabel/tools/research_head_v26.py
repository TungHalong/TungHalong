"""Prototype for testing a future embedding classifier, synthetic-only, no real clinical activation.
Offline train/validation/test separation; aggregate metrics only. No model weights/patient images shipped."""
import json,re,hashlib,math,argparse
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import normalize
from tools.evaluate_skin_v25 import wilson
def run(d):
 if type(d)!=dict or set(d)!={'mode','encoder_sha256','classes','rows'} or d['mode']!='SYNTHETIC_ONLY' or not re.fullmatch('[0-9a-f]{64}',str(d['encoder_sha256'])):raise ValueError('Synthetic-only manifest')
 classes=d['classes'];rows=d['rows']
 if type(classes)!=list or not 2<=len(classes)<=12 or any(type(k)!=str or not re.fullmatch(r'SYN-[A-Z0-9-]{1,20}',k) for k in classes) or len(set(classes))!=len(classes):raise ValueError('Synthetic labels')
 if type(rows)!=list or not 60<=len(rows)<=10000:raise ValueError('Rows')
 seen=set();seen_hash=set();splits={k:[] for k in ('train','validation','test')};dim=None
 for r in rows:
  if type(r)!=dict or set(r)!={'subject','split','group','truth','embedding'}:raise ValueError('Row schema')
  if type(r['subject'])!=str or not re.fullmatch('SYN-S[0-9]{1,9}',r['subject']) or r['subject'] in seen:raise ValueError('Subject leakage or invalid token')
  seen.add(r['subject']);p=r['embedding']
  if type(p)!=list or not 8<=len(p)<=8192 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>1e6 for v in p):raise ValueError('Embedding')
  if dim is None:dim=len(p)
  if len(p)!=dim or not any(p):raise ValueError('Embedding dimension/zero')
  a=np.asarray(p,dtype='<f8');h=hashlib.sha256(a.tobytes()).hexdigest()
  if h in seen_hash:raise ValueError('Exact vector duplication')
  seen_hash.add(h)
  if r['split'] not in splits or not isinstance(r['group'],str) or not re.fullmatch(r'SYN-G[0-9]{1,3}',r['group']) or r['truth'] not in classes+['SYN-OOD']:raise ValueError('Split/label')
  if r['split']=='train' and r['truth']=='SYN-OOD':raise ValueError('No OOD training labels')
  splits[r['split']].append((r['truth'],r['group'],a))
 for key,items in splits.items():
  if any(sum(t==cl for t,_,_ in items)<5 for cl in classes):raise ValueError('Insufficient class coverage per split')
  if key!='train' and sum(t=='SYN-OOD' for t,_,_ in items)<5:raise ValueError('OOD coverage')
 def arrays(k):
  x=splits[k];return normalize(np.array([v for _,_,v in x])),np.array([t for t,_,_ in x]),[g for _,g,_ in x]
 tr,ty,_=arrays('train');va,vy,_=arrays('validation');te,ey,groups=arrays('test')
 clf=LogisticRegression(max_iter=500,random_state=26).fit(tr,ty)
 cent=normalize(np.array([tr[ty==cl].mean(axis=0) for cl in clf.classes_]))
 def pred(x,conf,sim):
  p=clf.predict_proba(x);ii=p.argmax(axis=1);a=clf.classes_[ii];o=(p.max(axis=1)<conf)|((x@cent.T).max(axis=1)<sim)
  return np.where(o,'ABSTAIN',a),p
 # Lock threshold on validation, no evaluation set threshold tuning. Reward correct OOD abstentions.
 def metric(conf,sim):
  a,_=pred(va,conf,sim);return sum(((a==vy)&(vy!='SYN-OOD'))|((a=='ABSTAIN')&(vy=='SYN-OOD')))/len(vy)
 conf,sim=max(((c,s) for c in (.5,.6,.7,.8,.9) for s in (.2,.35,.5,.65,.8)),key=lambda x:(metric(*x),x[0],x[1]))
 a,p=pred(te,conf,sim);known=ey!='SYN-OOD';correct=(a==ey)&known;answered=a!='ABSTAIN';ood=~known
 matrix={k:{p:int(np.sum((ey==k)&(a==p))) for p in list(classes)+['ABSTAIN']} for k in list(classes)+['SYN-OOD']}
 def group(mask):
  n=int(mask.sum());ok=int((correct&mask).sum());return {'n':n,'coverage':float((answered&mask).sum()/n),'correct_all':ok/n,'wilson_95':wilson(ok,n)}
 return {'scope':'synthetic embeddings only','clinical_gate':'BLOCKED_UNVALIDATED','encoder_sha256':d['encoder_sha256'],'dimension':dim,'split_counts':{k:len(v) for k,v in splits.items()},'locked_thresholds':{'max_score':conf,'cosine':sim},'known_accuracy_including_abstention':float(correct.sum()/known.sum()),'known_coverage':float((answered&known).sum()/known.sum()),'ood_rejected':int((ood&~answered).sum()),'ood_total':int(ood.sum()),'matrix':matrix,'groups_known_only':{g:group(known & np.array([q==g for q in groups])) for g in sorted(set(groups)) if any(k and q==g for k,q in zip(known,groups))}}
def synthetic():
 rng=np.random.default_rng(26091);cl=['SYN-A','SYN-B','SYN-C'];rows=[];i=0
 for split,n in [('train',40),('validation',25),('test',30)]:
  for j,k in enumerate(cl+([] if split=='train' else ['SYN-OOD'])):
   for u in range(n if j<3 else 20):
    a=rng.normal(0,.22,64);a[j*12:(j+1)*12]+=1.4
    rows.append({'subject':f'SYN-S{i}','split':split,'group':f'SYN-G{u%3}','truth':k,'embedding':a.tolist()});i+=1
 return {'mode':'SYNTHETIC_ONLY','encoder_sha256':hashlib.sha256(b'SYNTHETIC GENERATOR v26').hexdigest(),'classes':cl,'rows':rows}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--synthetic',action='store_true');p.add_argument('--input',type=Path);a=p.parse_args()
 if bool(a.synthetic)==bool(a.input):p.error('Choose exactly one input')
 print(json.dumps(run(synthetic() if a.synthetic else json.loads(a.input.read_text())),indent=2))
