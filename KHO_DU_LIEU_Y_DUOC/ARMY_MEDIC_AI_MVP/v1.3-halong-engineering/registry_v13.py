"""Immutable raw DAV snapshots; never infer current authorization or interchangeability."""
import argparse,csv,hashlib,io,json,sqlite3,unicodedata,re
from pathlib import Path
from urllib.parse import urlsplit
from datetime import date
ROOT=Path(__file__).resolve().parent
FIELDS=('reg','name','ingredient','strength','form','decision','expiry','pack','manufacturer','country','display_status')
URL='https://dichvucong.dav.gov.vn/congbothuoc/index/'
def fold(v):return ''.join(c for c in unicodedata.normalize('NFD',str(v).casefold().replace('đ','d')) if unicodedata.category(c)!='Mn')
def check(ok,msg):
 if not ok:raise ValueError(msg)
def js(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def hashb(b):return hashlib.sha256(b).hexdigest()
SCHEMA="""
CREATE TABLE IF NOT EXISTS dav_snapshots(id TEXT PRIMARY KEY, source TEXT NOT NULL, observed TEXT NOT NULL, expected INTEGER NOT NULL, received INTEGER NOT NULL, valid INTEGER NOT NULL, missing INTEGER NOT NULL, duplicates INTEGER NOT NULL, conflicts INTEGER NOT NULL, synthetic INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS dav_raw(snapshot TEXT REFERENCES dav_snapshots(id), row_no INTEGER, reg TEXT, name TEXT, ingredient TEXT, strength TEXT, form TEXT, decision TEXT, expiry TEXT, pack TEXT, manufacturer TEXT, country TEXT, display_status TEXT, raw TEXT NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL, search_key TEXT NOT NULL, PRIMARY KEY(snapshot,row_no));
CREATE INDEX IF NOT EXISTS dav_raw_reg ON dav_raw(reg);
CREATE INDEX IF NOT EXISTS dav_raw_state ON dav_raw(snapshot,state);
CREATE TABLE IF NOT EXISTS dav_events(id INTEGER PRIMARY KEY,reg TEXT NOT NULL,event TEXT NOT NULL,decision TEXT NOT NULL,source TEXT NOT NULL,observed TEXT NOT NULL, UNIQUE(reg,event,decision,source));
"""
def official(url):
 u=urlsplit(url);return u.scheme=='https' and u.hostname in ('dav.gov.vn','dichvucong.dav.gov.vn','moh.gov.vn') and not u.username and not u.password
def ingest(c,rows,source,observed,expected,raw_hash,synthetic=False):
 check(official(source),'Nguồn chính thức HTTPS bắt buộc');date.fromisoformat(observed)
 check(type(expected)==int and 0<expected<=1000000,'Sai tổng nguồn')
 check(type(synthetic)==bool and re.fullmatch('[a-f0-9]{64}',raw_hash),'Sai hash/loại')
 check(isinstance(rows,list) and 0<len(rows)<=200000,'Giới hạn 200.000 dòng/lô')
 sid=hashb(js([raw_hash,source,observed,expected,synthetic]).encode())
 old=c.execute('SELECT * FROM dav_snapshots WHERE id=?',(sid,)).fetchone()
 if old:return dict(old)
 c.execute('INSERT INTO dav_snapshots VALUES(?,?,?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)',(sid,source,observed,expected,len(rows),0,0,0,0,int(synthetic)))
 counts=dict(valid=0,missing=0,duplicates=0,conflicts=0);seen={}
 for n,r in enumerate(rows,1):
  check(isinstance(r,dict) and all(isinstance(k,str) and isinstance(v,str) and len(v)<=20000 for k,v in r.items()),'Sai cấu trúc dòng')
  vals=[r.get(k,'').strip() for k in FIELDS];reg,name,ing,strength,form,*_=vals
  h=hashb(js(vals).encode())
  if not all((reg,name,ing,strength,form)) or len(reg)>80: state='missing'
  elif reg in seen:state='duplicates' if seen[reg]==h else 'conflicts'
  else:state='valid'
  if reg:seen.setdefault(reg,h)
  counts[state]+=1
  c.execute('INSERT INTO dav_raw VALUES('+','.join('?'*17)+')',(sid,n,*vals,js(r),h,state,fold(' '.join(vals[:5]))))
 c.execute('UPDATE dav_snapshots SET valid=?,missing=?,duplicates=?,conflicts=? WHERE id=?',(*counts.values(),sid))
 return dict(c.execute('SELECT * FROM dav_snapshots WHERE id=?',(sid,)).fetchone())
def setup(c):
 c.executescript(SCHEMA)
 p=ROOT/'data/dav_snapshot_sample_v13.json';raw=p.read_bytes()
 ingest(c,json.loads(raw),URL,'2026-12-21',55158,hashb(raw))
def page(c,q='',offset=0,limit=50,synthetic=False):
 check(isinstance(q,str) and len(q)<=200 and type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=200 and type(synthetic)==bool,'Sai tham số')
 wh=' FROM dav_raw r JOIN dav_snapshots s ON s.id=r.snapshot WHERE s.synthetic=? AND instr(r.search_key,?)>0'
 a=(int(synthetic),fold(q));total=c.execute('SELECT count(*)'+wh,a).fetchone()[0]
 rows=[dict(x) for x in c.execute('SELECT r.reg,r.name,r.ingredient,r.strength,r.form,r.decision,r.expiry,r.display_status,r.state,s.observed,s.source,r.snapshot,r.row_no,(SELECT count(*) FROM dav_events e WHERE e.reg=r.reg) AS events'+wh+' ORDER BY r.snapshot,r.row_no LIMIT ? OFFSET ?',(*a,limit,offset))]
 return {'total':total,'rows':rows,'notice':'Dữ liệu nguyên bản, chưa xác nhận hiệu lực hiện tại, không dùng để thay thuốc.'}
def overview(c):
 return {'snapshots':[dict(x) for x in c.execute('SELECT * FROM dav_snapshots ORDER BY created DESC LIMIT 100')],'events':[dict(x) for x in c.execute('SELECT * FROM dav_events ORDER BY id DESC LIMIT 100')],'official_target_observed':55158,'clinical_approved':0}
def event(c,d):
 check(d.get('event') in ('withdrawal','correction','renewal','recall','hold'),'Sai loại sự kiện')
 check(all(isinstance(d.get(k),str) and 0<len(d[k])<=1000 for k in ('reg','decision','source','observed')) and official(d['source']),'Thiếu nguồn');date.fromisoformat(d['observed'])
 c.execute('INSERT OR IGNORE INTO dav_events(reg,event,decision,source,observed) VALUES(?,?,?,?,?)',tuple(d[k] for k in ('reg','event','decision','source','observed')))
 # Conservatively isolate existing products on any reported lifecycle event; no automatic release.
 if c.execute('SELECT 1 FROM products WHERE reg=?',(d['reg'],)).fetchone():
  c.execute("INSERT INTO restrictions(reg,state,evidence,actor) VALUES(?,'hold',?,'DEMO-DAV') ON CONFLICT(reg) DO UPDATE SET state='hold',evidence=excluded.evidence,actor=excluded.actor",(d['reg'],d['decision']+' '+d['source']))
 return {'state':'hold_for_review','clinical_approved':False}
def file_rows(path,mapping,sheet=None,header=1):
 raw=path.read_bytes();check(len(raw)<=150_000_000,'Tệp quá lớn')
 if path.suffix.lower()=='.csv':
  lines=csv.reader(io.StringIO(raw.decode('utf-8-sig')));lines=list(lines)
 elif path.suffix.lower()=='.xlsx':
  from openpyxl import load_workbook
  import zipfile
  with zipfile.ZipFile(path) as z:check(sum(i.file_size for i in z.infolist())<=500_000_000,'XLSX mở rộng quá lớn')
  w=load_workbook(path,read_only=True,data_only=False);ws=w[sheet] if sheet else w.active
  lines=list(ws.values);w.close()
 else:raise ValueError('Chỉ CSV UTF-8 hoặc XLSX')
 check(type(header)==int and 1<=header<=len(lines),'Sai hàng tiêu đề')
 headers=[str(x or '').strip() for x in lines[header-1]]
 check(len(set(headers))==len(headers) and all(headers),'Tiêu đề trùng hoặc trống; chuẩn hóa bản sao trước')
 check(set(mapping)<=set(FIELDS) and set(FIELDS[:5])<=set(mapping) and set(mapping.values())<=set(headers),'Sai ánh xạ tiêu đề')
 out=[]
 for line in lines[header:]:
  check(len(line)<=len(headers),'Thừa cột')
  r={h:str(v) if v is not None else '' for h,v in zip(headers,line)}
  if not any(r.values()):continue
  out.append({**{'raw:'+k:v for k,v in r.items()},**{k:r.get(v,'') for k,v in mapping.items()}})
 return out,hashb(raw)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--mapping',type=Path,required=True);p.add_argument('--db',required=True);p.add_argument('--expected',type=int,required=True);p.add_argument('--observed',required=True);p.add_argument('--source',default=URL);p.add_argument('--sheet');p.add_argument('--header',type=int,default=1);p.add_argument('--synthetic',action='store_true');a=p.parse_args()
 from app import DB
 rows,h=file_rows(a.file,json.loads(a.mapping.read_text()),a.sheet,a.header)
 with DB(a.db).connect() as c:print(json.dumps(ingest(c,rows,a.source,a.observed,a.expected,h,a.synthetic),ensure_ascii=False))
