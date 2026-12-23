"""Source-scoped manifest, acquisition ledger and cross-snapshot reconciliation.
No clinical approval, no live web scraping, no inferred equivalence.
"""
import argparse,csv,hashlib,json,io,re,sqlite3,zipfile
from datetime import date
from pathlib import Path
import registry_v13 as old
ROOT=Path(__file__).resolve().parent
SCHEMA="""
CREATE TABLE IF NOT EXISTS dav14_manifests(snapshot TEXT PRIMARY KEY REFERENCES dav_snapshots(id), scope TEXT NOT NULL CHECK(scope IN ('national','otc','other')), acquisition TEXT NOT NULL CHECK(acquisition IN ('sample','file_export','test')), file_sha TEXT NOT NULL, mapping_sha TEXT NOT NULL, physical_rows INTEGER NOT NULL, blank_rows INTEGER NOT NULL, expected INTEGER NOT NULL, origin_name TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_dav14_scope ON dav14_manifests(scope,acquisition);
CREATE TABLE IF NOT EXISTS dav14_review(id INTEGER PRIMARY KEY, snapshot TEXT NOT NULL REFERENCES dav_snapshots(id), reg TEXT NOT NULL, reviewer TEXT NOT NULL, note TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(snapshot,reg,reviewer,note));
"""
def require(x,m):
 if not x:raise ValueError(m)
def hashj(x):return old.hashb(old.js(x).encode())
def setup(c):
 c.executescript(SCHEMA)
 p=ROOT/'data/dav_otc_observed_v14.json';raw=p.read_bytes()
 snap=old.ingest(c,json.loads(raw),'https://dichvucong.dav.gov.vn/congbothuockhongkedon/index','2026-12-21',5248,old.hashb(raw))
 c.execute('INSERT OR IGNORE INTO dav14_manifests VALUES(?,?,?,?,?,?,?,?,?)',(snap['id'],'otc','sample',old.hashb(raw),hashj('manual source observation'),10,0,5248,p.name))
 # Existing national sample is explicitly not a full export.
 p=ROOT/'data/dav_snapshot_sample_v13.json';raw=p.read_bytes()
 s=old.ingest(c,json.loads(raw),old.URL,'2026-12-21',55158,old.hashb(raw))
 c.execute('INSERT OR IGNORE INTO dav14_manifests VALUES(?,?,?,?,?,?,?,?,?)',(s['id'],'national','sample',old.hashb(raw),hashj('manual source observation'),10,0,55158,p.name))
def parse_export(path,mapping,sheet=None,header=1):
 """Strict workbook reader; refuses formula cells and numeric registration identifiers."""
 path=Path(path);require(path.is_file() and path.stat().st_size<=150_000_000,'Tệp không hợp lệ hoặc quá lớn')
 raw=path.read_bytes();require(type(header)==int and 1<=header<=100,'Sai hàng tiêu đề')
 require(isinstance(mapping,dict) and set(old.FIELDS[:5])<=set(mapping)<=set(old.FIELDS),'Sai ánh xạ')
 require(all(isinstance(x,str) and x.strip() for x in mapping.values()) and len(set(mapping.values()))==len(mapping),'Cột ánh xạ trùng/sai')
 if path.suffix.lower()=='.csv':
  stream=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True);workbook=None
 elif path.suffix.lower()=='.xlsx':
  from openpyxl import load_workbook
  with zipfile.ZipFile(io.BytesIO(raw)) as z:require(sum(x.file_size for x in z.infolist())<=500_000_000,'XLSX giải nén quá lớn')
  workbook=load_workbook(io.BytesIO(raw),read_only=True,data_only=False,keep_links=False)
  stream=iter((workbook[sheet] if sheet else workbook.active).values)
 else:raise ValueError('Chỉ CSV hoặc XLSX')
 try:
  hdr=None
  for _ in range(header):hdr=next(stream,None)
  require(hdr is not None,'Thiếu tiêu đề')
  columns=[str(v or '').strip() for v in hdr];require(all(columns) and len(set(columns))==len(columns),'Tiêu đề trùng/trống: cần làm phẳng bản sao')
  require(set(mapping.values())<=set(columns),'Không tìm đủ cột')
  regidx=columns.index(mapping['reg']);rows=[];blank=0;physical=0
  for row in stream:
   physical+=1
   require(physical<=200000,'Quá 200.000 dòng')
   require(len(row)<=len(columns),'Dòng thừa cột')
   row=list(row)+[None]*(len(columns)-len(row))
   if all(x is None or x=='' for x in row):blank+=1;continue
   require(row[regidx] is None or isinstance(row[regidx],str),'GPLH dạng số: cần xuất nguyên bản text, không đoán số 0')
   require(not any(isinstance(v,str) and v.lstrip().startswith('=') for v in row),'Không chấp nhận công thức bảng tính')
   r={k:('' if v is None else str(v)) for k,v in zip(columns,row)}
   rows.append({**{'raw:'+k:v for k,v in r.items()},**{k:r[col] for k,col in mapping.items()}})
  require(rows,'Tệp không có bản ghi')
  return rows,{'file_sha':old.hashb(raw),'mapping_sha':hashj({'mapping':mapping,'sheet':sheet,'header':header}),'physical_rows':physical,'blank_rows':blank,'origin_name':path.name}
 finally:
  if workbook:workbook.close()
def import_export(c,path,mapping,scope,source,observed,expected,synthetic=False,sheet=None,header=1):
 require(scope in ('national','otc','other'),'Sai phạm vi')
 require(old.official(source),'Nguồn không hợp lệ')
 require(type(expected)==int and 1<=expected<=1000000,'Sai số dòng nguồn')
 date.fromisoformat(observed)
 require(type(synthetic)==bool,'Sai loại dữ liệu')
 rows,e=parse_export(path,mapping,sheet,header)
 # Bind mapping and scope to snapshot identity rather than reusing raw hash under changed mapping.
 token=hashj([e['file_sha'],e['mapping_sha'],scope])
 s=old.ingest(c,rows,source,observed,expected,token,synthetic)
 c.execute('INSERT OR IGNORE INTO dav14_manifests VALUES(?,?,?,?,?,?,?,?,?)',(s['id'],scope,'test' if synthetic else 'file_export',e['file_sha'],e['mapping_sha'],e['physical_rows'],e['blank_rows'],expected,e['origin_name']))
 return {**s,**e,'scope':scope,'coverage_claim':'not_verified'}
def coverage(c):
 # No sum across overlapping national/OTC subsets. Separate raw and unique.
 rr=[dict(r) for r in c.execute("""SELECT m.scope,m.acquisition,s.synthetic,count(DISTINCT s.id) AS snapshots,count(r.row_no) AS raw_rows,count(DISTINCT NULLIF(r.reg,'')) AS distinct_reg FROM dav14_manifests m JOIN dav_snapshots s ON s.id=m.snapshot JOIN dav_raw r ON r.snapshot=s.id GROUP BY m.scope,m.acquisition,s.synthetic ORDER BY m.scope,m.acquisition""")]
 return {'coverage':rr,'source_target_national':55158,'source_target_otc':5248,'verified_complete':False,'clinical_approved':0,'manifest_rows':[dict(r) for r in c.execute('SELECT m.*,s.received,s.valid,s.missing,s.duplicates,s.conflicts,s.observed,s.synthetic,(m.expected-s.received) AS net_row_gap FROM dav14_manifests m JOIN dav_snapshots s ON m.snapshot=s.id ORDER BY s.created DESC LIMIT 100')]}
def compare(c,a,b,limit=100,offset=0):
 require(isinstance(a,str) and isinstance(b,str) and a!=b,'Chọn hai snapshot khác nhau')
 require(type(limit)==int and 1<=limit<=200 and type(offset)==int and 0<=offset<=1000000,'Sai phân trang')
 ra=c.execute('SELECT m.scope,s.synthetic FROM dav14_manifests m JOIN dav_snapshots s ON s.id=m.snapshot WHERE m.snapshot=?',(a,)).fetchone()
 rb=c.execute('SELECT m.scope,s.synthetic FROM dav14_manifests m JOIN dav_snapshots s ON s.id=m.snapshot WHERE m.snapshot=?',(b,)).fetchone()
 require(ra and rb and tuple(ra)==tuple(rb),'Chỉ đối chiếu cùng phạm vi và loại dữ liệu')
 sql="""WITH aa AS (SELECT reg,min(digest) AS h,count(DISTINCT digest) AS n FROM dav_raw WHERE snapshot=? AND reg<>'' GROUP BY reg),bb AS (SELECT reg,min(digest) AS h,count(DISTINCT digest) AS n FROM dav_raw WHERE snapshot=? AND reg<>'' GROUP BY reg), ids AS (SELECT reg FROM aa UNION SELECT reg FROM bb),delta AS (SELECT ids.reg,CASE WHEN aa.n>1 OR bb.n>1 THEN 'conflict' WHEN aa.reg IS NULL THEN 'only_right' WHEN bb.reg IS NULL THEN 'only_left' WHEN aa.h<>bb.h THEN 'changed' ELSE 'same' END AS state FROM ids LEFT JOIN aa USING(reg) LEFT JOIN bb USING(reg)) """
 counts={r[0]:r[1] for r in c.execute(sql+'SELECT state,count(*) FROM delta GROUP BY state',(a,b))}
 rows=[dict(r) for r in c.execute(sql+"SELECT * FROM delta WHERE state<>'same' ORDER BY reg LIMIT ? OFFSET ?",(a,b,limit,offset))]
 return {'counts':counts,'rows':rows,'notice':'Chênh lệch giữa ảnh chụp; không phải quyết định thu hồi/gia hạn hay hiệu lực.'}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('file');p.add_argument('--mapping',required=True);p.add_argument('--scope',choices=['national','otc','other'],required=True);p.add_argument('--source',default=old.URL);p.add_argument('--observed',required=True);p.add_argument('--expected',required=True,type=int);p.add_argument('--db',required=True);p.add_argument('--sheet');p.add_argument('--header',type=int,default=1);p.add_argument('--synthetic',action='store_true');a=p.parse_args()
 from app import DB
 with DB(a.db).connect() as c:print(json.dumps(import_export(c,a.file,json.loads(Path(a.mapping).read_text()),a.scope,a.source,a.observed,a.expected,a.synthetic,a.sheet,a.header),ensure_ascii=False))
