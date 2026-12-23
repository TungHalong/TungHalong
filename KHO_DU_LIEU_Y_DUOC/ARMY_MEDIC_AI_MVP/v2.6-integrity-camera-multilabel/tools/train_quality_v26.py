"""Generate non-skin textures, train offline multi-label forest; separated seeds, held-out stress."""
import pathlib,sys,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from quality_v26 import LABELS,FEATURES,features,assess,score
ROOT=pathlib.Path(__file__).resolve().parents[1]
def generate(seed,n,shift=False):
 r=np.random.default_rng(seed);out=[]
 for i in range(n):
  h,w=map(int,r.integers(48,83,size=2));y,x=np.indices((h,w));base=r.uniform(35,220)
  flags=[]
  # Synthetic test patterns deliberately independent of real skin tone.
  exp=r.choice(3,p=[.55,.225,.225]);blur=r.random()<.34;patch=r.random()<.38
  if blur:
   a=base+r.uniform(2,10)*np.sin(x*.06)+r.uniform(2,10)*np.cos(y*.08)+r.normal(0,.35 if not shift else .8,(h,w));flags.append('low_detail')
  else:a=base+r.uniform(10,24)*np.sin(x*r.uniform(.35,1.5))+r.uniform(10,24)*np.cos(y*r.uniform(.35,1.5))+r.normal(0,r.uniform(2,10),(h,w))
  if exp==1:a=a*r.uniform(.015,.15 if not shift else .24);flags.append('dark_clipping')
  if exp==2:a=255-(255-a)*r.uniform(.015,.15 if not shift else .24);flags.append('bright_clipping')
  if patch:
   # Saturate a local patch at opposite end if image globally clipped, ensuring distinct fault.
   side=0 if exp==2 else 255 if exp==1 else r.choice([0,255])
   tw=int(w*r.uniform(.25,.48));th=int(h*r.uniform(.25,.48));sx=int(r.integers(0,w-tw+1));sy=int(r.integers(0,h-th+1))
   a[sy:sy+th,sx:sx+tw]=side+(r.normal(0,2,(th,tw)) if shift else 0);flags.append('local_clipping')
  if shift:a+=r.normal(0,1.5,(h,w))
  f,t=features(np.clip(a,0,255).astype(int).ravel().tolist(),w,h)
  out.append((f,t,flags))
 return out
tr=generate(26001,1000)+generate(26005,1000,True);va=generate(26002,300)+generate(26006,300,True);te=generate(26007,600);stress=generate(26008,600,True)
X=np.array([x[0] for x in tr]);lo=np.maximum(0,X.min(axis=0)-(X.max(axis=0)-X.min(axis=0))*.05);hi=X.max(axis=0)+(X.max(axis=0)-X.min(axis=0))*.05
m={'version':'26.2','scope':'synthetic technical multi-label only','features':list(FEATURES),'labels':list(LABELS),'min':lo.tolist(),'max':hi.tolist(),'models':{}}
for k in LABELS:
 clf=RandomForestClassifier(n_estimators=12,max_depth=6,min_samples_leaf=10,random_state=260, n_jobs=1).fit(X,[int(k in a[2]) for a in tr])
 nodes=[]
 for tree in clf.estimators_:
  t=tree.tree_;ns=[]
  for i in range(t.node_count):
   if t.children_left[i]==-1:
    p=t.value[i][0];ns.append([float(p[1]/p.sum())])
   else:ns.append([int(t.feature[i]),float(t.threshold[i]),int(t.children_left[i]),int(t.children_right[i])])
  nodes.append(ns)
 # Choose threshold on validation only for F2 (recall-weighted), deterministic tie-break.
 p=clf.predict_proba(np.array([x[0] for x in va]))[:,1];truth=np.array([k in x[2] for x in va])
 def f2(t):
  pred=p>=t;tp=(pred&truth).sum();fp=(pred&~truth).sum();fn=(~pred&truth).sum();return 5*tp/max(1,5*tp+4*fn+fp)
 threshold=max([.25,.35,.45,.55,.65],key=f2)
 m['models'][k]={'threshold':threshold,'trees':nodes}
def eval(rows):
 stats={k:dict(tp=0,fp=0,fn=0,tn=0) for k in LABELS};exact=abstain=problem=unsafe=flagged_clean=clean=mixed=mixed_exact=0
 for f,t,y in rows:
  truth=set(y);r=assess(f,t,1280,720,m);p=set(r['flags']);abstain+=r['model_abstain'];exact+=p==truth
  if truth:problem+=1;unsafe+=not p and not r['model_abstain']
  else:clean+=1;flagged_clean+=bool(p) or r['model_abstain']
  if len(truth)>1:mixed+=1;mixed_exact+=p==truth
  for k in LABELS:
   stats[k]['tp' if k in p and k in truth else 'fp' if k in p else 'fn' if k in truth else 'tn']+=1
 for k,v in stats.items():v['recall']=v['tp']/max(1,v['tp']+v['fn']);v['precision']=v['tp']/max(1,v['tp']+v['fp'])
 return dict(n=len(rows),exact=exact,mixed=mixed,mixed_exact=mixed_exact,model_abstain=abstain,defective_samples=problem,defective_with_no_flag_or_abstain=unsafe,clean=clean,clean_flagged_or_abstain=flagged_clean,by_label=stats)
res={'training':len(tr),'threshold_validation':len(va),'test':eval(te),'shifted_stress':eval(stress),'seeds':[26001,26005,26002,26006,26007,26008],'clinical_validation':False,'scope':'synthetic quality faults only; mixed exact compares all artificial transformations; not diagnosis'}
(ROOT/'data/quality_model_v26.json').write_text(json.dumps(m,separators=(',',':'))+'\n')
(ROOT/'tests/quality_results_v26.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res,ensure_ascii=False))
