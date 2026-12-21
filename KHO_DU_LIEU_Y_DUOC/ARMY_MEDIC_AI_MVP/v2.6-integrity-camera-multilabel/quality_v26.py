"""Technical image quality only. Multi-label synthetic classifier, never a disease detector."""
import math,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
LABELS=('dark_clipping','bright_clipping','low_detail','local_clipping')
FEATURES=('mean','sd','dark','bright','dx','dy','lap','tile_dark','tile_bright','tile_lowdetail','p10','p90','axis_ratio','smooth_dx','smooth_dy')
NOTICE='Kết quả kỹ thuật trên ảnh mẫu; không đánh giá bệnh, màu da, mức độ tổn thương hoặc giá trị chẩn đoán.'
def model():return json.loads((ROOT/'data/quality_model_v26.json').read_text())
def features(a,w,h):
 if type(w)!=int or type(h)!=int or not 32<=w<=128 or not 32<=h<=128 or len(a)!=w*h or any(type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=255 for v in a):raise ValueError('Invalid pixels')
 n=len(a);m=sum(a)/n
 dx=sum(abs(a[y*w+x]-a[y*w+x-1]) for y in range(h) for x in range(1,w))/(h*(w-1))
 dy=sum(abs(a[y*w+x]-a[(y-1)*w+x]) for y in range(1,h) for x in range(w))/((h-1)*w)
 lap=sum(abs(4*a[y*w+x]-a[y*w+x-1]-a[y*w+x+1]-a[(y-1)*w+x]-a[(y+1)*w+x]) for y in range(1,h-1) for x in range(1,w-1))/((h-2)*(w-2))
 tiles=[]
 for ty in range(4):
  for tx in range(4):
   x0,x1=tx*w//4,(tx+1)*w//4;y0,y1=ty*h//4,(ty+1)*h//4
   vs=[a[y*w+x] for y in range(y0,y1) for x in range(x0,x1)]
   d=sum(v<=12 for v in vs)/len(vs);b=sum(v>=243 for v in vs)/len(vs)
   e=sum(abs(a[y*w+x]-a[y*w+x-1]) for y in range(y0,y1) for x in range(x0+1,x1))/((y1-y0)*(x1-x0-1))
   f=sum(abs(a[y*w+x]-a[(y-1)*w+x]) for y in range(y0+1,y1) for x in range(x0,x1))/((y1-y0-1)*(x1-x0))
   tiles.append([d,b,min(e,f)])
 sr=sorted(a)
 # 2x2 local averages; more robust to high-frequency sensor noise.
 bw,bh=w//2,h//2
 sm=[sum(a[(2*y+j)*w+2*x+i] for j in (0,1) for i in (0,1))/4 for y in range(bh) for x in range(bw)]
 sx=sum(abs(sm[y*bw+x]-sm[y*bw+x-1]) for y in range(bh) for x in range(1,bw))/(bh*(bw-1))
 sy=sum(abs(sm[y*bw+x]-sm[(y-1)*bw+x]) for y in range(1,bh) for x in range(bw))/((bh-1)*bw)
 return [m,math.sqrt(sum((v-m)**2 for v in a)/n),sum(v<=12 for v in a)/n,sum(v>=243 for v in a)/n,dx,dy,lap,max(t[0] for t in tiles),max(t[1] for t in tiles),sum(t[2]<1.5 for t in tiles)/16,sr[int(.1*(n-1))],sr[int(.9*(n-1))],min(dx,dy)/max(dx,dy,1e-9),sx,sy],tiles
def score(f,m):
 if type(f)!=list or len(f)!=len(FEATURES) or any(type(v) not in (float,int) or not math.isfinite(v) for v in f):return None
 try:
  if m['scope']!='synthetic technical multi-label only' or list(m['features'])!=list(FEATURES) or set(m['models'])!=set(LABELS) or len(m['min'])!=len(f) or len(m['max'])!=len(f) or any(not math.isfinite(lo) or not math.isfinite(hi) or not lo<=v<=hi for v,lo,hi in zip(f,m['min'],m['max'])):return None
  out={}
  for k in LABELS:
   trees=m['models'][k]['trees'];threshold=m['models'][k]['threshold']
   if not 1<=len(trees)<=16 or not 0<threshold<1:return None
   vals=[]
   for nodes in trees:
    if not 1<=len(nodes)<=127:return None
    i=0
    for _ in range(len(nodes)):
     if not 0<=i<len(nodes):return None
     node=nodes[i]
     if len(node)==1:
      if not math.isfinite(node[0]) or not 0<=node[0]<=1:return None
      vals.append(node[0]);break
     j,t,l,r=node
     if type(j)!=int or not 0<=j<len(f) or not math.isfinite(t) or type(l)!=int or type(r)!=int:return None
     i=l if f[j]<=t else r
    else:return None
   out[k]=sum(vals)/len(vals)
  return out
 except (TypeError,ValueError,KeyError,IndexError,OverflowError):return None
def assess(f,tiles,w,h,m):
 warnings=[]
 if min(w,h)<600:warnings.append('low_resolution')
 if f[2]>.35:warnings.append('dark_clipping')
 if f[3]>.35:warnings.append('bright_clipping')
 if f[4]<1.5 or f[5]<1.5 or f[6]<3 or min(f[13],f[14])<1.1:warnings.append('low_detail')
 if max(f[7],f[8])>.38 and max(f[7]-f[2],f[8]-f[3])>.18:warnings.append('local_clipping')
 s=score(f,m);prediction=[] if s is None else [k for k in LABELS if s[k]>=m['models'][k]['threshold']]
 merged=sorted(set(warnings)|set(prediction))
 return {'flags':merged,'model_flags':prediction,'rule_flags':warnings,'technical_state':'RETAKE_OR_REVIEW' if merged else 'MODEL_ABSTAIN' if s is None else 'NO_DETECTED_TECHNICAL_FLAG','model_abstain':s is None,'tiles':tiles,'clinical_clearance':False,'diagnosis':None,'notice':NOTICE}
