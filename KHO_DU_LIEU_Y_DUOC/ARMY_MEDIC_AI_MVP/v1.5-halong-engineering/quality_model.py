"""Train and run a lightweight image-quality ML model, NOT a disease classifier.
All training/test images are procedural arrays, never photos.
"""
import json,math,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LABELS=('too_dark','too_bright','low_detail','textured')
def feature(p):
 if len(p)!=4096 or any(not isinstance(x,(int,float)) or not math.isfinite(x) or not 0<=x<=255 for x in p):raise ValueError('Invalid 64x64 luminance')
 m=sum(p)/4096/255
 sd=math.sqrt(sum((v/255-m)**2 for v in p)/4096)
 edge=sum(abs(p[y*64+x]-p[y*64+x-1]) for y in range(64) for x in range(1,64))/(64*63*255)
 return [m,sd,edge,sum(v<20 for v in p)/4096,sum(v>235 for v in p)/4096]
def classify(f,m):
 if len(f)!=5 or any(not math.isfinite(x) or not 0<=x<=1 for x in f):raise ValueError('Invalid features')
 if m.get('purpose')!='synthetic_image_quality_only' or m.get('labels')!=list(LABELS):raise ValueError('Invalid model')
 d=sorted((sum(((x-c)/s)**2 for x,c,s in zip(f,cent,m['scale'])),label) for label,cent in zip(m['labels'],m['centroids']))
 best,label=d[0];margin=d[1][0]-best
 return {'label':label if best<=m['max_distance'] and margin>=m['min_margin'] else 'abstain','distance':round(best,6),'margin':round(margin,6),'clinical':False}
def synthetic(seed,n):
 import numpy as np
 rng=np.random.default_rng(seed)
 for label in LABELS:
  for _ in range(n):
   if label=='too_dark':a=rng.normal(rng.uniform(2,18),rng.uniform(1,8),(64,64))
   elif label=='too_bright':a=rng.normal(rng.uniform(237,253),rng.uniform(1,8),(64,64))
   elif label=='low_detail':a=rng.normal(rng.uniform(60,195),rng.uniform(1,6),(64,64))
   else:a=rng.normal(rng.uniform(80,175),rng.uniform(35,60),(64,64))
   yield label,feature(np.clip(a,0,255).flatten().tolist())
def train():
 import numpy as np
 rows=list(synthetic(14001,200));test=list(synthetic(14002,100))
 x=np.array([v for _,v in rows]);scale=np.maximum(x.std(axis=0),.01)
 cents=[np.array([v for l,v in rows if l==label]).mean(axis=0).tolist() for label in LABELS]
 model={'purpose':'synthetic_image_quality_only','labels':list(LABELS),'scale':scale.tolist(),'centroids':cents,'max_distance':5.0,'min_margin':.25,'version':'1.4','training_seed':14001,'training_rows':len(rows)}
 predictions=[(l,classify(v,model)['label']) for l,v in test]
 results={'test_seed':14002,'synthetic_test_rows':len(test),'correct':sum(a==b for a,b in predictions),'abstain':sum(b=='abstain' for a,b in predictions),'incorrect':sum(a!=b and b!='abstain' for a,b in predictions),'clinical':False,'matrix':{a:{b:sum(x==a and y==b for x,y in predictions) for b in (*LABELS,'abstain')} for a in LABELS}}
 (ROOT/'data/quality_model_v14.json').write_text(json.dumps(model,indent=2))
 (ROOT/'tests/quality_model_v14_results.json').write_text(json.dumps(results,indent=2));print(json.dumps(results))
if __name__=='__main__':train()
