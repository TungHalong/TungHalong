"""Offline synthetic image-quality classifier. Not a clinical skin model."""
import json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LABELS=['dark','bright','blurred','local_clipping','texture_sample']
FEATURES=['mean','sd','dark','bright','dx','dy','tile_clip','lap']
def features(a,w,h):
 if type(w)!=int or type(h)!=int or not 32<=w<=128 or not 32<=h<=128 or len(a)!=w*h or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=255 for v in a):raise ValueError('Invalid pixels')
 n=len(a);m=sum(a)/n
 dx=sum(abs(a[y*w+x]-a[y*w+x-1]) for y in range(h) for x in range(1,w))/(h*(w-1))
 dy=sum(abs(a[y*w+x]-a[(y-1)*w+x]) for y in range(1,h) for x in range(w))/((h-1)*w)
 lap=sum(abs(4*a[y*w+x]-a[y*w+x-1]-a[y*w+x+1]-a[(y-1)*w+x]-a[(y+1)*w+x]) for y in range(1,h-1) for x in range(1,w-1))/((h-2)*(w-2))
 tiles=[]
 for ty in range(4):
  for tx in range(4):
   vs=[a[y*w+x] for y in range(ty*h//4,(ty+1)*h//4) for x in range(tx*w//4,(tx+1)*w//4)]
   tiles.append(sum(v<=12 or v>=243 for v in vs)/len(vs))
 return [m,math.sqrt(sum((v-m)**2 for v in a)/n),sum(v<=12 for v in a)/n,sum(v>=243 for v in a)/n,dx,dy,max(tiles),lap]
def infer(f,model):
 if not isinstance(f,list) or len(f)!=8 or any(type(v) not in (float,int) or not math.isfinite(v) for v in f):return 'abstain'
 if any(not lo<=v<=hi for v,lo,hi in zip(f,model['min'],model['max'])):return 'abstain'
 i=0
 for _ in range(len(model['nodes'])):
  node=model['nodes'][i]
  if 'label' in node:return node['label'] if node['purity']>=.90 else 'abstain'
  i=node['left'] if f[node['feature']]<=node['threshold'] else node['right']
 return 'abstain'
def model():
 return json.loads((ROOT/'data/quality_model_v25.json').read_text())
