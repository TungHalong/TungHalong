"""Out-of-generator stress scenarios, not clinical/reference-labelled data."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from quality_model import feature,classify
ROOT=Path(__file__).resolve().parents[1];m=json.loads((ROOT/'data/quality_model_v14.json').read_text())
cases={'flat_mid':[128]*4096,'dark':[0]*4096,'white':[255]*4096,'vertical_stripes':[80+96*(x%2) for y in range(64) for x in range(64)],'horizontal_stripes':[80+96*(y%2) for y in range(64) for x in range(64)],'checkerboard':[80+96*((x+y)%2) for y in range(64) for x in range(64)],'gradient':[4*x for y in range(64) for x in range(64)],'half_dark_half_bright':[0 if x<32 else 255 for y in range(64) for x in range(64)]}
results={k:classify(feature(v),m) for k,v in cases.items()}
print(json.dumps({'purpose':'synthetic technical stress only; no disease labels or clinical evidence','results':results,'orientation_consistency':results['vertical_stripes']['label']==results['horizontal_stripes']['label'],'clinical_enabled':False},indent=2))
