"""Public DAV documentary evidence, separate from simulated dispensing inventory.
No prescription, current authorization or military supply/capability claim.
"""
import hashlib,json,re,sqlite3,unicodedata
from pathlib import Path
from urllib.parse import urlsplit
from datetime import date
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'data/military_dav_v16.json'
ORG={
 'APHARMA120':{'label':'120 Armephaco / APHARMA','aliases':['Công ty TNHH MTV 120 Armephaco','Chi nhánh Công ty TNHH MTV 120 Armephaco - Xí nghiệp Dược phẩm 120'],'evidence':'https://armephaco.com.vn/gioi-thieu/','historical_reference':'https://www.qdnd.vn/ban-doc/tin-buon/dong-chi-dai-ta-thay-thuoc-uu-tu-nguyen-ba-chinh-tu-tran-651965'},
 'COPHAVINA150':{'label':'150 Cophavina / COPHAVINA','aliases':['Công ty TNHH MTV Dược phẩm 150 Cophavina','Chi nhánh Công ty Cổ phần Armephaco - Xí nghiệp Dược phẩm 150'],'evidence':'https://armephaco.com.vn/gioi-thieu/','historical_reference':'https://www.qdnd.vn/tap-chi-hau-can-quan-doi/khoa-hoc-hau-can/xi-nghiep-150-cong-ty-co-phan-armephaco-nang-cao-chat-luong-thuoc-la-uu-tien-hang-dau-463619'}
}
FIELDS=('evidence_id','document','document_year','event','source_url','source_locator','source_row','registration','previous_registration','name','active_strength','form','pack','quality_standard','shelf_life_months','manufacturer','registrant','org_code','observed_on','current_status','supply_status')
REG=re.compile(r'(?:[0-9]{12}|VD[0-9]?-[0-9]+-[0-9]{2}|GC-[0-9]+-[0-9]{2}|VN-[0-9]+-[0-9]{2})')
NOTICE='Dữ liệu quyết định/danh mục DAV đã quan sát, không xác nhận lưu hành hiện tại, không phải danh mục biên chế quân y; không kê đơn, tự thay thế hoặc cấp thuốc.'
def req(b,m):
 if not b:raise ValueError(m)
def norm(x):
 return ' '.join(''.join(c for c in unicodedata.normalize('NFD',str(x).lower().replace('đ','d')) if unicodedata.category(c)!='Mn').split())
def digest(d):return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def validate(row):
 req(type(row)==dict and set(row)==set(FIELDS),'Sai cấu trúc dòng')
 for k in FIELDS:
  if k in ('document_year','source_row','shelf_life_months'):req(type(row[k]) is int and row[k]>0,'Sai số: '+k)
  else:req(isinstance(row[k],str) and len(row[k])<=5000 and (row[k].strip() or k=='previous_registration'),'Thiếu trường: '+k)
 req(2000<=row['document_year']<=2026 and row['source_row']<=1000000 and row['shelf_life_months']<=120,'Sai miền dữ liệu')
 req(row['event'] in ('grant','renewal','registration_listed'),'Sai loại sự kiện')
 req(REG.fullmatch(row['registration']) is not None,'Sai số đăng ký, phải là text')
 req(not row['previous_registration'] or REG.fullmatch(row['previous_registration']) is not None,'Sai số đăng ký trước')
 req((row['event']=='renewal')==bool(row['previous_registration']) and row['registration']!=row['previous_registration'],'Liên kết số trước không hợp lệ')
 u=urlsplit(row['source_url']);req(u.scheme=='https' and u.hostname=='dav.gov.vn' and u.port is None and u.username is None and u.password is None and u.path.lower().endswith('.pdf'),'Nguồn phải là PDF công khai DAV HTTPS')
 req(row['org_code'] in ORG and norm(row['manufacturer']) in [norm(x) for x in ORG[row['org_code']]['aliases']],'Tên cơ sở chưa xác minh, không tự ghép gần đúng')
 req(row['current_status']=='not_verified' and row['supply_status']=='not_verified','Không suy diễn lưu hành/cấp phát')
 date.fromisoformat(row['observed_on'])
 return row
SCHEMA="""
CREATE TABLE IF NOT EXISTS mil_dav_evidence(
 evidence_id TEXT PRIMARY KEY, document TEXT NOT NULL, document_year INTEGER NOT NULL,
 event TEXT NOT NULL, source_url TEXT NOT NULL, source_locator TEXT NOT NULL, source_row INTEGER NOT NULL,
 registration TEXT NOT NULL, previous_registration TEXT NOT NULL, name TEXT NOT NULL, active_strength TEXT NOT NULL,
 form TEXT NOT NULL, pack TEXT NOT NULL, quality_standard TEXT NOT NULL, shelf_life_months INTEGER NOT NULL,
 manufacturer TEXT NOT NULL, registrant TEXT NOT NULL, org_code TEXT NOT NULL,
 observed_on TEXT NOT NULL, current_status TEXT NOT NULL, supply_status TEXT NOT NULL, row_sha256 TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS mil_dav_reg ON mil_dav_evidence(registration);
CREATE INDEX IF NOT EXISTS mil_dav_previous ON mil_dav_evidence(previous_registration);
CREATE INDEX IF NOT EXISTS mil_dav_org ON mil_dav_evidence(org_code);
"""
def load(c,rows):
 """Only verified manually curated source rows. Conflicting ID is rejected, never overwritten."""
 req(type(rows)==list and 0<len(rows)<=100000,'Sai số lượng bản ghi')
 seen=set()
 for d in rows:
  validate(d);req(d['evidence_id'] not in seen,'Trùng mã chứng cứ trong lần nạp');seen.add(d['evidence_id'])
  sha=digest(d)
  old=c.execute('SELECT row_sha256 FROM mil_dav_evidence WHERE evidence_id=?',(d['evidence_id'],)).fetchone()
  if old:req(old[0]==sha,'Chứng cứ thay đổi; cần phiên bản mới, không ghi đè');continue
  c.execute('INSERT INTO mil_dav_evidence VALUES('+','.join('?' for _ in range(len(FIELDS)+1))+')',tuple(d[k] for k in FIELDS)+(sha,))
def setup(c):
 c.executescript(SCHEMA)
 load(c,json.loads(SOURCE.read_text(encoding='utf-8')))
def group_rows(rows):
 """Union only exact observed registration links, no fuzzy product or strength matching."""
 parents={}
 def root(x):
  parents.setdefault(x,x)
  while parents[x]!=x:
   parents[x]=parents[parents[x]];x=parents[x]
  return x
 for r in rows:
  a=root(r['registration'])
  if r['previous_registration']:
   b=root(r['previous_registration'])
   if a!=b:parents[max(a,b)]=min(a,b)
 g={}
 for r in rows:g.setdefault(root(r['registration']),[]).append(r)
 out=[]
 for key,records in g.items():
  ordered=sorted(records,key=lambda x:(x['document_year'],x['event']=='renewal',x['evidence_id']),reverse=True)
  aliases=sorted({n for x in ordered for n in (x['registration'],x['previous_registration']) if n})
  # Flag collisions instead of silently calling rows clinically equivalent.
  branch={}
  for x in ordered:
   if x['previous_registration']:branch.setdefault(x['previous_registration'],set()).add(x['registration'])
  conflicts=(len({x['org_code'] for x in ordered})>1 or any(len(v)>1 for v in branch.values()))
  out.append({'group_id':key,'aliases':aliases,'observations':len(ordered),'link_conflict':bool(conflicts),'representative':ordered[0],'evidence':ordered})
 return out
def overview(c,q='',org='all',offset=0,limit=100):
 req(isinstance(q,str) and len(q)<=200,'Truy vấn quá dài')
 req(org=='all' or org in ORG,'Nhóm cơ sở không hợp lệ')
 req(type(offset) is int and offset>=0 and type(limit) is int and 1<=limit<=200,'Trang không hợp lệ')
 cursor=c.execute('SELECT * FROM mil_dav_evidence')
 cols=[x[0] for x in cursor.description];rows=[dict(zip(cols,x)) for x in cursor.fetchall()]
 for r in rows:
  req(digest({k:r[k] for k in FIELDS})==r['row_sha256'],'Phát hiện dòng chứng cứ bị thay đổi')
 groups=group_rows(rows)
 search=norm(q)
 selected=[]
 for g in groups:
  rr=g['evidence']
  if org!='all' and not any(x['org_code']==org for x in rr):continue
  hay=norm(' '.join(g['aliases']+[str(x[k]) for x in rr for k in ('name','active_strength','manufacturer','registrant','form','document','org_code')]+[ORG[x['org_code']]['label'] for x in rr]))
  if search and not all(tok in hay for tok in search.split()):continue
  selected.append(g)
 selected.sort(key=lambda g:(norm(g['representative']['name']),g['group_id']))
 observed_regs={x['registration'] for x in rows}
 stats={'source_observations':len(rows),'observed_registration_ids':len(observed_regs),'explicit_registration_aliases':len({x['previous_registration'] for x in rows if x['previous_registration']}),'linked_groups':len(groups),'source_documents':len({x['source_url'] for x in rows}),'per_manufacturer':{k:sum(x['org_code']==k for x in rows) for k in ORG},'both_registrant_manufacturer':sum(norm(x['registrant']) in [norm(y) for y in ORG[x['org_code']]['aliases']] for x in rows),'current_verified':0,'military_supply_verified':0}
 return {'stats':stats,'orgs':ORG,'query':q,'org':org,'total':len(selected),'offset':offset,'groups':selected[offset:offset+limit],'notice':NOTICE}
def export_sqlite(path):
 path=Path(path)
 req(not path.exists(),'Không ghi đè SQLite')
 with sqlite3.connect(path) as c:
  setup(c)
  r=overview(c)
  req(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','Lỗi SQLite')
 return r['stats']
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--export-sqlite',type=Path,required=True);a=p.parse_args()
 print(json.dumps(export_sqlite(a.export_sqlite),ensure_ascii=False,indent=2))
