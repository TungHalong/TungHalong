"""Load synthetic 55,000 items only; not actual licensed drug data."""
import tempfile,sys,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB
with tempfile.TemporaryDirectory() as t:
 db=DB(t+'/scale.sqlite');start=time.perf_counter();n=55158
 for i in range(0,n,500):
  rows=[dict(reg=f'DEMO-SCALE-{j:06}',name=f'DEMO SYNTHETIC {j}',ingredients=[dict(name='DEMO ACTIVE',strength='DEMO UNIT')],form='DEMO',route='DEMO',release='DEMO',source_url='https://dav.gov.vn',decision='DEMO NOT REAL',expiry='2035-01-01') for j in range(i,min(i+500,n))]
  r=db.post('stage_import',dict(rows=rows,declared_count=len(rows),origin='LOAD TEST SYNTHETIC'));assert r['accepted']==len(rows)
 elapsed=time.perf_counter()-start
 qstart=time.perf_counter();r=db.get('PH05','DEMO-SCALE-055157');query=time.perf_counter()-qstart;assert len(r['products'])==1
 assert db.get('PH16')['coverage']['products']==n+13
 assert db.post('reconcile',{})['integrity']=='ok'
 print(json.dumps(dict(synthetic_rows=n,batches=(n+499)//500,source_observed_rows=13,ingest_seconds=round(elapsed,3),search_seconds=round(query,3),sqlite_bytes=Path(t+'/scale.sqlite').stat().st_size,integrity='ok'),indent=2))
