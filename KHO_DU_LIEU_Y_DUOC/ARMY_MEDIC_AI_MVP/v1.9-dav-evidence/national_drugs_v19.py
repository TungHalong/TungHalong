"""National documentary registry: public DAV facts, no clinical or supply authorization."""
import csv, json, re, sqlite3, hashlib
from collections import Counter, defaultdict, deque
from pathlib import Path
import market_drugs_v17 as prior
import military_drugs_v16 as military
import national_drugs_v18 as inherited
DATA=Path(__file__).resolve().parent/'data/national_v19'
REG=re.compile(r'(?:[0-9]{12}|[A-ZĐ0-9]{1,15}-[A-ZĐ0-9]+-[0-9]{2})')
MIL=re.compile(r'armephaco|duoc pham 120|duoc pham 150|apharma120|cophavina150')
NOTICE='Chứng cứ lịch sử từ quyết định DAV, chưa xác minh hiệu lực lưu hành, tồn kho, cung ứng hoặc tương đương điều trị. Không tự kê đơn, đặt mua, thay thế hay cấp phát. Các nguyên liệu làm thuốc không phải thành phẩm.'
LINK_NOTICE='Liên kết chỉ theo số đăng ký nguyên bản và số trước ghi rõ trong quyết định. Trùng số, nhánh hoặc nội dung khác nhau cần đối soát, không gộp thành một thuốc điều trị.'
canonical=prior.canonical
sha=prior.sha
fold=prior.fold
req=prior.req
ident=prior.ident
SCHEMA="""
CREATE TABLE IF NOT EXISTS national_dav_v19 (
 id TEXT PRIMARY KEY, registration_id TEXT NOT NULL, previous_registration_id TEXT NOT NULL,
 event TEXT NOT NULL, scope TEXT NOT NULL, document TEXT NOT NULL, year INTEGER NOT NULL,
 military_name_match INTEGER NOT NULL CHECK(military_name_match IN (0,1)),
 manufacturer_key TEXT NOT NULL, trade_key TEXT NOT NULL, search_text TEXT NOT NULL,
 row_json TEXT NOT NULL, row_sha TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS national_v19_reg ON national_dav_v19(registration_id);
CREATE INDEX IF NOT EXISTS national_v19_prev ON national_dav_v19(previous_registration_id);
CREATE INDEX IF NOT EXISTS national_v19_doc ON national_dav_v19(document);
CREATE INDEX IF NOT EXISTS national_v19_scope ON national_dav_v19(scope,event,year);
CREATE INDEX IF NOT EXISTS national_v19_military ON national_dav_v19(military_name_match);
"""
def coverage():
 new=json.loads((DATA/'coverage.json').read_text(encoding='utf-8'))
 old=inherited.coverage()
 return {**old,'documents':old['documents']+new['documents'],'quarantine_count':old['quarantine_count']+new['quarantine_count'],'v19_addition':new,'notice':'Danh mục quyết định lịch sử; không phải bản xuất đầy đủ quốc gia.'}
def policies():
 return {(d['document'],a['appendix']):(d['source_url'],a) for d in coverage()['documents'] for a in d['appendices']}
def validate(r,pol):
 base=set(prior.FIELDS)|{'scope'}
 req(type(r)==dict and set(r)==base|({'decision_date'} if r.get('event')=='WITHDRAWAL' else set()),'Sai cấu trúc chứng cứ V1.9')
 ints=('stt','source_line_start','source_line_end','registrant_line','manufacturer_line')
 for k in ints:req(type(r[k]) is int and 0<r[k]<1000000,'Sai vị trí chứng cứ')
 prior.text_fields(r,[k for k in base if k not in ints+('stated_validity_years',)],('packaging','standard','shelf_life_months','previous_registration_id','stated_valid_until','source_renewal_count'))
 req(r['registrant_line']<=r['manufacturer_line']<=r['source_line_start']<=r['source_line_end'],'Sai thứ tự vị trí')
 req(REG.fullmatch(r['registration_id']) and (not r['previous_registration_id'] or REG.fullmatch(r['previous_registration_id'])) and r['registration_id']!=r['previous_registration_id'],'Sai số đăng ký')
 k=(r['document'],r['appendix'])
 if k in pol:
  url,a=pol[k]
  req(r['source_url']==url and r['event']==a['event'] and r['scope']==a['scope'],'Nguồn/phạm vi không khớp phụ lục')
  req(1<=r['stt']<=a['expected'] and r['stt'] not in a['missing'],'STT ngoài danh sách đã trích')
  req(r['stated_validity_years']==a['stated_validity_years'] and r['stated_valid_until']==a['stated_valid_until'],'Thời hạn không khớp')
  req(all(r[f] for f in ('packaging','standard','shelf_life_months')),'Thiếu dữ liệu dược')
  req((r['event']=='RENEWAL' and r['source_renewal_count'].isdigit()) or (r['event']=='GRANT' and not r['source_renewal_count'] and not r['previous_registration_id']),'Liên kết gia hạn không hợp lệ')
 else:
  # V1.7 original market validation; for separately held military-named rows,
  # verify against the same exact document policies without changing their firm names.
  old={k:v for k,v in r.items() if k!='scope'}
  if MIL.search(fold(old['manufacturer']+' '+old['registrant'])):
   req(r['document'] in tuple(f'{n}/QĐ-QLD (2025)' for n in (124,285,163)), 'Nguồn quân đội kế thừa không hợp lệ')
   stold={**old,'manufacturer':'SOURCE_NAME_REVIEW','registrant':'SOURCE_NAME_REVIEW'}
   prior.validate(stold)
  else:prior.validate(old)
  req(r['scope']=='DOMESTIC' if r['event']!='WITHDRAWAL' else r['scope']=='UNSPECIFIED','Phạm vi kế thừa sai')
 return r
def inputs():
 new=[]
 for p in sorted(DATA.glob('records_*.json')):new.extend(json.loads(p.read_text(encoding='utf-8')))
 return inherited.inputs()+new
def is_military(r):return bool(MIL.search(fold(r['manufacturer']+' '+r['registrant'])))
def load(c,rows):
 pol=policies();ids=set()
 req(type(rows)==list and 0<len(rows)<=150000,'Lô không hợp lệ')
 for r in rows:
  validate(r,pol);i=ident(r);req(i not in ids,'Trùng mã chứng cứ');ids.add(i)
  old=c.execute('SELECT row_json,row_sha FROM national_dav_v19 WHERE id=?',(i,)).fetchone()
  if old:req(old[0]==canonical(r) and old[1]==sha(r),'Chứng cứ thay đổi; không ghi đè')
 c.executemany('INSERT OR IGNORE INTO national_dav_v19 VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',[
 (ident(r),r['registration_id'],r['previous_registration_id'],r['event'],r['scope'],r['document'],int(r['document'][-5:-1]),int(is_military(r)),fold(r['manufacturer']),fold(r['trade_name']),fold(' '.join(str(r[k]) for k in ('trade_name','composition','dosage_form','registrant','manufacturer','registration_id','previous_registration_id','document'))),canonical(r),sha(r)) for r in rows])
def setup(c):
 c.executescript(SCHEMA)
 rows=inputs();load(c,rows)
 req(c.execute('SELECT count(*) FROM national_dav_v19').fetchone()[0]==len(rows),'Kho có chứng cứ ngoài bản phát hành')
 cov=coverage()
 for d in cov['documents']:
  for a in d['appendices']:
   actual={r['stt'] for r in rows if r['document']==d['document'] and r['appendix']==a['appendix']}
   req(actual==set(range(1,a['expected']+1))-set(a['missing']),'Sai độ phủ phụ lục')
def decode(x):
 r=json.loads(x[0]);req(sha(r)==x[1],'Chứng cứ không còn nguyên vẹn')
 return {**r,'evidence_id':ident(r),'row_sha256':x[1]}
def component(c,seed):
 # Exact-ID graph traversed bidirectionally; bounds prevent pathological data from exhausting memory.
 seen={seed};todo=deque([seed]);found={};truncated=False
 while todo:
  node=todo.popleft()
  xs=c.execute('SELECT row_json,row_sha FROM national_dav_v19 WHERE registration_id=? OR previous_registration_id=? LIMIT 201',(node,node)).fetchall()
  if len(xs)>200:truncated=True;xs=xs[:200]
  for x in xs:
   r=decode(x);found[r['evidence_id']]=r
   for reg in (r['registration_id'],r['previous_registration_id']):
    if reg and reg not in seen:
     if len(seen)>=64:truncated=True;continue
     seen.add(reg);todo.append(reg)
   if len(found)>=200:truncated=True;break
  if len(found)>=200:break
 records=list(found.values());out=defaultdict(set);incoming=defaultdict(set);by_reg=defaultdict(list)
 for r in records:
  by_reg[r['registration_id']].append(r)
  if r['previous_registration_id']:
   out[r['previous_registration_id']].add(r['registration_id']);incoming[r['registration_id']].add(r['previous_registration_id'])
 # Directional cycle check over observed explicit edges only.
 def cyclic():
  done=set();path=set()
  def visit(v):
   if v in path:return True
   if v in done:return False
   path.add(v)
   if any(visit(w) for w in out.get(v,())):return True
   path.remove(v);done.add(v);return False
  return any(visit(v) for v in seen)
 cycle=cyclic()
 collision=any(len(rs)>1 for rs in by_reg.values())
 branches=any(len(v)>1 for v in [*out.values(),*incoming.values()])
 # Textual difference is a review cue only, not proof of clinical difference.
 differences=any(len({tuple(fold(r[k]) for k in ('trade_name','composition','dosage_form','manufacturer')) for r in rs})>1 for rs in by_reg.values())
 withdrawal=[{'id':r['evidence_id'],'document':r['document'],'registration_id':r['registration_id'],'source_url':r['source_url'],'decision_date':r.get('decision_date','')} for r in records if r['event']=='WITHDRAWAL']
 return {'aliases':sorted(seen),'documentary_rows':len(records),'same_number_multiple_rows':collision,'textual_difference':differences,'branch':branches,'cycle':cycle,'truncated':truncated,'withdrawal_evidence':withdrawal,'decision_gate':'REVIEW_REQUIRED','explicit_edges':sorted([{'previous_registration_id':p,'registration_id':v} for p,vs in out.items() for v in vs],key=lambda x:(x['previous_registration_id'],x['registration_id']))}
def stats(c):
 counts=dict(c.execute('SELECT event,count(*) FROM national_dav_v19 GROUP BY event'))
 c1=lambda sql:c.execute(sql).fetchone()[0]
 return {'documentary_observations':sum(counts.values()),'grants':counts.get('GRANT',0),'renewals':counts.get('RENEWAL',0),'withdrawals':counts.get('WITHDRAWAL',0),
 'distinct_registration_ids':c1('SELECT count(DISTINCT registration_id) FROM national_dav_v19'),
 'previous_registration_ids':c1("SELECT count(DISTINCT previous_registration_id) FROM national_dav_v19 WHERE previous_registration_id<>''"),
 'documents':c1('SELECT count(DISTINCT document) FROM national_dav_v19'),
 'manufacturer_name_strings':c1('SELECT count(DISTINCT manufacturer_key) FROM national_dav_v19'),
 'military_name_matches':c1('SELECT count(*) FROM national_dav_v19 WHERE military_name_match=1'),
 'domestic':c1("SELECT count(*) FROM national_dav_v19 WHERE scope='DOMESTIC'"),
 'foreign':c1("SELECT count(*) FROM national_dav_v19 WHERE scope='FOREIGN'"),
 'unspecified':c1("SELECT count(*) FROM national_dav_v19 WHERE scope='UNSPECIFIED'"),
 'duplicated_registration_ids':c1('SELECT count(*) FROM (SELECT registration_id FROM national_dav_v19 GROUP BY registration_id HAVING count(*)>1)'),
 'renewals_without_explicit_previous':c1("SELECT count(*) FROM national_dav_v19 WHERE event='RENEWAL' AND previous_registration_id=''"),
 'current_verified':0,'supply_verified':0}
def overview(c,q='',manufacturer='',event='ALL',scope='ALL',year='ALL',military_only=False,offset=0,limit=50):
 req(type(q)==str and len(q)<=200 and type(manufacturer)==str and len(manufacturer)<=250,'Từ khóa quá dài')
 req(event in ('ALL','GRANT','RENEWAL','WITHDRAWAL') and scope in ('ALL','DOMESTIC','FOREIGN','UNSPECIFIED'),'Sai bộ lọc')
 req(type(year)==str and year in ('ALL','2024','2025','2026') and type(military_only)==bool,'Sai bộ lọc')
 req(type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Sai phân trang')
 where=[];args=[];cache={}
 if REG.fullmatch(q.strip().upper()):
  trace=component(c,q.strip().upper());alias=trace['aliases'];p=','.join('?'*len(alias))
  where.append(f'(registration_id IN ({p}) OR previous_registration_id IN ({p}))');args+=alias*2
  for a in alias:cache[a]=trace
 else:
  for t in fold(q).split():where.append('instr(search_text,?)>0');args.append(t)
 if manufacturer:where.append('instr(manufacturer_key,?)>0');args.append(fold(manufacturer))
 for key,v in [('event',event),('scope',scope),('year',year)]:
  if v!='ALL':where.append(key+'=?');args.append(v)
 if military_only:where.append('military_name_match=1')
 w=' WHERE '+' AND '.join(where) if where else ''
 total=c.execute('SELECT count(*) FROM national_dav_v19'+w,args).fetchone()[0];out=[]
 for x in c.execute('SELECT row_json,row_sha FROM national_dav_v19'+w+' ORDER BY trade_key,id LIMIT ? OFFSET ?',args+[limit,offset]):
  r=decode(x);rid=r['registration_id']
  if rid not in cache:
   comp=component(c,rid)
   for a in comp['aliases']:cache[a]=comp
  r.update({'military_name_match':is_military(r),'current_status':'NOT_VERIFIED','supply_status':'NOT_VERIFIED','trace':cache[rid]});out.append(r)
 return {'stats':stats(c),'total':total,'offset':offset,'limit':limit,'rows':out,'notice':NOTICE,'link_notice':LINK_NOTICE,'coverage':coverage()}
def export(db,csv_path):
 db=Path(db);csv_path=Path(csv_path);req(not db.exists() and not csv_path.exists(),'Không ghi đè bản xuất')
 with sqlite3.connect(db) as c:
  setup(c);s=stats(c);req(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','SQLite lỗi')
  # Public documentary-only registry; no clinical, inventory, credentials or patient tables.
  with csv_path.open('x',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=(*prior.FIELDS,'decision_date','scope','evidence_id','row_sha256','military_name_match','current_status','supply_status'))
   w.writeheader()
   for x in c.execute('SELECT row_json,row_sha FROM national_dav_v19 ORDER BY id'):
    r=decode(x);r.update(military_name_match=is_military(r),current_status='NOT_VERIFIED',supply_status='NOT_VERIFIED')
    w.writerow({k:("'"+v if isinstance(v,str) and v[:1] in ('=','+','-','@','\t','\r') else v) for k,v in r.items()})
 return s
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--sqlite',required=True);p.add_argument('--csv',required=True);a=p.parse_args()
 print(json.dumps(export(a.sqlite,a.csv),ensure_ascii=False,indent=2))
