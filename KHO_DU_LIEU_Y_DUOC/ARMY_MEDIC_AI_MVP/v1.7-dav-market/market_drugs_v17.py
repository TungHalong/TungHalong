"""Public documentary references only. Never populates dispensing, prescribing or stock."""
import csv, hashlib, json, re, sqlite3, unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from datetime import date
DATA=Path(__file__).resolve().parent/'data/market_v17'
REG=re.compile(r'(?:[0-9]{12}|[A-ZĐ0-9]{1,15}-[0-9]+-[0-9]{2})')
DOCS={n:f'https://dav.gov.vn/upload_images/files/{n}_QD_QLD%202025_signed.pdf' for n in (124,285,163,92,830)}
EVENTS=('GRANT','RENEWAL','WITHDRAWAL')
NOTICE='Chứng cứ lịch sử DAV hoặc thông tin hãng. Chưa xác minh lưu hành hiện tại, khả năng cung ứng, tính tương đương hoặc chỉ định. Không kê đơn, đặt mua, tự thay thế hay cấp phát.'
WITHDRAWAL_NOTICE='Có quyết định thu hồi giấy đăng ký được quan sát. Hai quyết định này ghi nhận thu hồi tự nguyện; lô sản xuất trước ngày hiệu lực có điều khoản riêng về lưu hành đến hết hạn. Không đồng nghĩa thu hồi mọi lô. Đối chiếu văn bản, lô và thông tin mới nhất trước khi quyết định.'
COMPANY_NOTICE='Thông tin hãng là nguồn bổ sung, không phải xác nhận số ĐK/hiệu lực. Số ĐK ứng viên không tự ghép, kể cả khi trùng tên hoặc hàm lượng.'
FIELDS=('document','appendix','stt','trade_name','composition','dosage_form','packaging','standard','shelf_life_months','registration_id','previous_registration_id','registrant','manufacturer','source_url','source_line_start','source_line_end','registrant_line','manufacturer_line','event','stated_validity_years','stated_valid_until','source_renewal_count')
COMPANY_FIELDS=('id','company','trade_name','composition','dosage_form','packaging','source_url','candidate_dav_registration','link_status','note','observed_on')
COMPANY_HOSTS={'domesco.com','stellapharm.com','bidiphar.com','traphaco.com.vn','dhgpharma.com.vn','opcpharma.com'}
LINKS={'COMPANY_ONLY','REFERENCE_FILENAME','CANDIDATE_ONLY','DIFFERENT_PRESENTATION'}
def req(ok,msg):
 if not ok:raise ValueError(msg)
def fold(s):
 return ' '.join(''.join(c for c in unicodedata.normalize('NFD',str(s).lower().replace('đ','d')) if unicodedata.category(c)!='Mn').replace('–','-').replace('—','-').replace('-',' ').split())
def canonical(r):return json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(r):return hashlib.sha256(canonical(r).encode()).hexdigest()
def ident(r):return f"{r['document']}|{r['appendix']}|{r['stt']}"
def text_fields(r,keys,optional=()):
 for k in keys:
  req(isinstance(r[k],str) and len(r[k])<=10000 and (r[k].strip() or k in optional),'Sai trường: '+k)
def validate(r):
 req(type(r)==dict and set(r)==set(FIELDS)|({'decision_date'} if r.get('event')=='WITHDRAWAL' else set()),'Sai cấu trúc DAV')
 ints=('stt','source_line_start','source_line_end','registrant_line','manufacturer_line')
 text_fields(r,[k for k in FIELDS if k not in ints+('stated_validity_years',)],('packaging','standard','shelf_life_months','previous_registration_id','stated_valid_until','source_renewal_count'))
 for k in ints:req(type(r[k]) is int and 0<r[k]<1000000,'Sai vị trí chứng cứ')
 req(r['registrant_line']<=r['manufacturer_line']<=r['source_line_start']<=r['source_line_end'],'Vị trí không nhất quán')
 req(r['event'] in EVENTS,'Sai sự kiện')
 m=re.fullmatch(r'(\d+)/QĐ-QLD \(2025\)',r['document']);req(m and int(m[1]) in DOCS and DOCS[int(m[1])]==r['source_url'],'Nguồn DAV không được phép')
 doc=int(m[1]);req((doc in (92,830))==(r['event']=='WITHDRAWAL') and (doc==163)==(r['event']=='RENEWAL'),'Sự kiện không khớp tài liệu')
 req(REG.fullmatch(r['registration_id']) and (not r['previous_registration_id'] or REG.fullmatch(r['previous_registration_id'])) and r['registration_id']!=r['previous_registration_id'],'Số ĐK không hợp lệ')
 if r['event']=='WITHDRAWAL':
  req(r['appendix'] in ('THU_HOI_NHOM_1','THU_HOI_NHOM_2','THU_HOI_NHOM_3') and r['stated_validity_years'] is None and not r['stated_valid_until'] and not r['source_renewal_count'],'Sai phạm vi thu hồi')
  req(r['decision_date']=={92:'2025-02-24',830:'2025-12-31'}[doc],'Ngày quyết định sai')
 else:
  req(r['appendix'] in ('I','II','III') and r['packaging'] and r['standard'] and r['shelf_life_months'],'Thiếu trường cấp/gia hạn')
  req((r['event']=='RENEWAL')==bool(r['previous_registration_id']) and (r['event']=='RENEWAL')==bool(r['source_renewal_count']),'Thiếu liên kết gia hạn')
  req(r['stated_validity_years']=={'I':5,'II':3,'III':None}[r['appendix']] and r['stated_valid_until']==('2025-12-31' if r['appendix']=='III' else '') and (r['appendix']!='III' or doc==163),'Thời hạn theo phụ lục không đúng')
 req(not re.search(r'armephaco|duoc pham 120|duoc pham 150|apharma120|cophavina150',fold(r['manufacturer']+' '+r['registrant'])),'Tách chứng cứ Dược quân đội')
 return r
def validate_company(r):
 req(type(r)==dict and set(r)==set(COMPANY_FIELDS),'Sai cấu trúc nguồn hãng')
 text_fields(r,COMPANY_FIELDS,('packaging','candidate_dav_registration'))
 u=urlsplit(r['source_url']);req(u.scheme=='https' and u.hostname in COMPANY_HOSTS and u.username is None and u.password is None and u.port is None,'Nguồn hãng không được phép')
 req(r['link_status'] in LINKS and (r['link_status']=='COMPANY_ONLY')==(not bool(r['candidate_dav_registration'])),'Không tự liên kết nguồn hãng')
 req(not r['candidate_dav_registration'] or REG.fullmatch(r['candidate_dav_registration']),'Số ứng viên sai')
 req(date.fromisoformat(r['observed_on']).isoformat()==r['observed_on'],'Ngày quan sát sai')
 return r
SCHEMA="""
CREATE TABLE IF NOT EXISTS market_dav_v17(
 id TEXT PRIMARY KEY, registration_id TEXT NOT NULL, previous_registration_id TEXT NOT NULL,
 event TEXT NOT NULL, manufacturer TEXT NOT NULL, manufacturer_key TEXT NOT NULL,
 trade_key TEXT NOT NULL, search_text TEXT NOT NULL, row_json TEXT NOT NULL, row_sha TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS market_reg_v17 ON market_dav_v17(registration_id);
CREATE INDEX IF NOT EXISTS market_previous_v17 ON market_dav_v17(previous_registration_id);
CREATE INDEX IF NOT EXISTS market_event_v17 ON market_dav_v17(event);
CREATE INDEX IF NOT EXISTS market_manufacturer_v17 ON market_dav_v17(manufacturer_key);
CREATE TABLE IF NOT EXISTS market_company_v17(id TEXT PRIMARY KEY,search_text TEXT NOT NULL,row_json TEXT NOT NULL,row_sha TEXT NOT NULL);
"""
def read_inputs():
 rows=[]
 for p in sorted(DATA.glob('dav_*_*.json')):rows.extend(json.loads(p.read_text(encoding='utf-8')))
 rows.extend(json.loads((DATA/'withdrawals.json').read_text(encoding='utf-8')))
 return rows,json.loads((DATA/'company_catalog.json').read_text(encoding='utf-8'))
def load(c,rows,companies):
 req(type(rows)==list and 0<len(rows)<=100000 and type(companies)==list and len(companies)<=100000,'Số dòng không hợp lệ')
 for rs,validator,key,table in ((rows,validate,ident,'market_dav_v17'),(companies,validate_company,lambda r:r['id'],'market_company_v17')):
  ids=set()
  for r in rs:
   validator(r);i=key(r);req(i not in ids,'Trùng mã chứng cứ');ids.add(i)
   old=c.execute(f'SELECT row_sha,row_json FROM {table} WHERE id=?',(i,)).fetchone()
   if old:req(old[0]==sha(r) and old[1]==canonical(r),'Chứng cứ thay đổi; không ghi đè')
 # No partial batch if validation/collision fails; caller transaction handles insert errors.
 for r in rows:
  i=ident(r)
  s=fold(' '.join(str(r[k]) for k in ('trade_name','composition','registration_id','previous_registration_id','manufacturer','registrant','dosage_form','document')))
  c.execute('INSERT OR IGNORE INTO market_dav_v17 VALUES(?,?,?,?,?,?,?,?,?,?)',(i,r['registration_id'],r['previous_registration_id'],r['event'],r['manufacturer'],fold(r['manufacturer']),fold(r['trade_name']),s,canonical(r),sha(r)))
 for r in companies:
  s=fold(' '.join(r[k] for k in ('trade_name','composition','company','dosage_form','candidate_dav_registration')))
  c.execute('INSERT OR IGNORE INTO market_company_v17 VALUES(?,?,?,?)',(r['id'],s,canonical(r),sha(r)))
def setup(c):
 c.executescript(SCHEMA)
 load(c,*read_inputs())
def decode(r):
 j=json.loads(r[0]);req(sha(j)==r[1],'Dòng chứng cứ thay đổi');return {**j,'row_sha256':r[1]}
def linked_withdrawal(c,ids):
 ids=set(ids)-{''};found=[]
 if ids:
  for r in c.execute("SELECT row_json,row_sha FROM market_dav_v17 WHERE event='WITHDRAWAL'"):
   j=decode(r)
   if ids & {j['registration_id'],j['previous_registration_id']}:found.append({'document':j['document'],'registration_id':j['registration_id'],'decision_date':j['decision_date'],'source_url':j['source_url']})
 return found
def overview(c,q='',manufacturer='',event='ALL',offset=0,limit=50):
 req(type(q)==str and len(q)<=200 and type(manufacturer)==str and len(manufacturer)<=250,'Từ khóa quá dài')
 req(type(event)==str and event in ('ALL',*EVENTS),'Loại chứng cứ không hợp lệ')
 req(type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Trang không hợp lệ')
 where=[];args=[]
 if REG.fullmatch(q.strip().upper()):
  where.append('(registration_id=? OR previous_registration_id=?)');args.extend([q.strip().upper()]*2)
 else:
  for token in fold(q).split():where.append('instr(search_text,?)>0');args.append(token)
 if manufacturer:where.append('instr(manufacturer_key,?)>0');args.append(fold(manufacturer))
 if event!='ALL':where.append('event=?');args.append(event)
 clause=' WHERE '+' AND '.join(where) if where else ''
 total=c.execute('SELECT count(*) FROM market_dav_v17'+clause,args).fetchone()[0]
 out=[]
 for x in c.execute('SELECT row_json,row_sha FROM market_dav_v17'+clause+' ORDER BY trade_key,id LIMIT ? OFFSET ?',args+[limit,offset]):
  r=decode(x);r['current_status']='NOT_VERIFIED';r['supply_status']='NOT_VERIFIED';r['withdrawal_evidence']=linked_withdrawal(c,[r['registration_id'],r['previous_registration_id']]);r['decision_gate']='REVIEW_REQUIRED';out.append(r)
 cw=[];ca=[]
 for t in fold(q).split():cw.append('instr(search_text,?)>0');ca.append(t)
 # Source company names are independent; manufacturer filter is DAV-only.
 cc=' WHERE '+' AND '.join(cw) if cw else ''
 comp=[decode(x) for x in c.execute('SELECT row_json,row_sha FROM market_company_v17'+cc+' ORDER BY id LIMIT 100',ca)]
 se=dict(c.execute('SELECT event,count(*) FROM market_dav_v17 GROUP BY event').fetchall())
 stats={'documentary_observations':sum(se.values()),'grants':se.get('GRANT',0),'renewals':se.get('RENEWAL',0),'withdrawals':se.get('WITHDRAWAL',0),'distinct_registration_ids':c.execute('SELECT count(DISTINCT registration_id) FROM market_dav_v17').fetchone()[0],'previous_registration_ids':c.execute("SELECT count(DISTINCT previous_registration_id) FROM market_dav_v17 WHERE previous_registration_id<>''").fetchone()[0],'normalized_manufacturer_names':c.execute('SELECT count(DISTINCT manufacturer_key) FROM market_dav_v17').fetchone()[0],'company_observations':c.execute('SELECT count(*) FROM market_company_v17').fetchone()[0],'current_verified':0,'supply_verified':0}
 return {'stats':stats,'total':total,'offset':offset,'limit':limit,'rows':out,'company_rows':comp,'company_total':c.execute('SELECT count(*) FROM market_company_v17'+cc,ca).fetchone()[0],'notice':NOTICE,'withdrawal_notice':WITHDRAWAL_NOTICE,'company_notice':COMPANY_NOTICE,'coverage':json.loads((DATA/'coverage.json').read_text(encoding='utf-8'))}
def export(db,csv_path,company_path):
 db=Path(db);csv_path=Path(csv_path);company_path=Path(company_path)
 req(not any(p.exists() for p in (db,csv_path,company_path)),'Không ghi đè bản xuất')
 rows,companies=read_inputs()
 with sqlite3.connect(db) as c:
  setup(c);result=overview(c,limit=1);req(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','SQLite lỗi')
 def write(p,rows,fields):
  with p.open('x',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader()
   for r in rows:
    # Spreadsheet injection protection; use JSON/SQLite for exact strings and text registration IDs.
    w.writerow({k:("'"+v if isinstance(v,str) and v[:1] in ('=','+','-','@','\t','\r') else v) for k,v in r.items()})
 write(csv_path,rows,(*FIELDS,'decision_date'))
 write(company_path,companies,COMPANY_FIELDS)
 return result['stats']
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--sqlite',required=True);p.add_argument('--csv',required=True);p.add_argument('--company-csv',required=True);a=p.parse_args()
 print(json.dumps(export(a.sqlite,a.csv,a.company_csv),ensure_ascii=False,indent=2))
