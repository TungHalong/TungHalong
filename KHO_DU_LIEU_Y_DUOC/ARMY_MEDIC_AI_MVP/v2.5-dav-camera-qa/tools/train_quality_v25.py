"""Reproducible synthetic-only ML; separated seeds; no disease labels, images or patients."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from quality_v25 import features,infer,LABELS,FEATURES
ROOT=Path(__file__).resolve().parents[1]
def generate(seed,n,stress=False):
 r=np.random.default_rng(seed);out=[]
 for k,label in enumerate(LABELS):
  for i in range(n):
   w,h=map(int,r.integers(40,85,size=2));y,x=np.indices((h,w));base=r.uniform(62,192)
   a=base+r.uniform(10,26)*np.sin(x*r.uniform(.4,1.5))+r.uniform(10,30)*np.cos(y*r.uniform(.4,1.5))+r.normal(0,r.uniform(3,11),(h,w))
   if label=='dark':a=a*r.uniform(.015,.16)
   elif label=='bright':a=255-(255-a)*r.uniform(.015,.16)
   elif label=='blurred':a=base+r.uniform(1,9)*np.sin(x*.065)+r.uniform(1,9)*np.cos(y*.08)+r.normal(0,.25,(h,w))
   elif label=='local_clipping':
    sx,sy=int(r.integers(0,3)),int(r.integers(0,3));a[sy*h//4:(sy+2)*h//4,sx*w//4:(sx+2)*w//4]=r.choice([0,255])
   if stress:
    # Mixed defects or non-skin patterns: ideally reject/abstain rather than interpret clinically.
    a[:,w//3:2*w//3]=r.choice([0,255]);a+=r.normal(0,8,a.shape)
   pix=np.clip(a,0,255).astype(int).ravel().tolist();out.append((features(pix,w,h),label))
 return out
tr=generate(25001,180);te=generate(25002,90);st=generate(25003,30,True)
X=np.array([x for x,y in tr]);clf=DecisionTreeClassifier(max_depth=6,min_samples_leaf=12,random_state=25).fit(X,[y for x,y in tr])
t=clf.tree_;nodes=[]
for i in range(t.node_count):
 if t.children_left[i]==-1:
  v=t.value[i][0];nodes.append({'label':str(clf.classes_[v.argmax()]),'purity':float(v.max()/v.sum())})
 else:nodes.append({'feature':int(t.feature[i]),'threshold':float(t.threshold[i]),'left':int(t.children_left[i]),'right':int(t.children_right[i])})
# For extrapolation reject beyond measured training support (with small tolerance for numeric stability).
lo=np.maximum(0,X.min(axis=0)-(X.max(axis=0)-X.min(axis=0))*.03);hi=X.max(axis=0)+(X.max(axis=0)-X.min(axis=0))*.03
m={'version':'25.1','scope':'synthetic technical quality only','features':FEATURES,'labels':LABELS,'min':lo.tolist(),'max':hi.tolist(),'nodes':nodes}
def evaluate(rows):
 c={l:{p:0 for p in LABELS+['abstain']} for l in LABELS}
 for f,y in rows:c[y][infer(f,m)]+=1
 return {'n':len(rows),'matrix':c,'correct':sum(c[l][l] for l in LABELS),'abstain':sum(c[l]['abstain'] for l in LABELS)}
res={'training':len(tr),'test':evaluate(te),'mixed_defects_stress':evaluate(st),'seeds':[25001,25002,25003],'clinical_validation':False,'warning':'Synthetic categories; not representative of skin, cameras or patients. Mixed stress labels describe primary synthetic transformation only.'}
(ROOT/'data/quality_model_v25.json').write_text(json.dumps(m,indent=2)+'\n')
(ROOT/'tests/quality_results_v25.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps(res))
