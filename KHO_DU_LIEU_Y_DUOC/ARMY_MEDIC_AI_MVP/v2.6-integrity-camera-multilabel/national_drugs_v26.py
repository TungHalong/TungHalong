"""National documentary registry: public DAV facts, no clinical or supply authorization."""
import csv, json, re, sqlite3, hashlib
from collections import Counter, defaultdict, deque
from pathlib import Path
import market_drugs_v17 as prior
import military_drugs_v16 as military
import national_drugs_v25 as inherited
import national_drugs_v19 as validator
import withdrawal_v20
DATA=Path(__file__).resolve().parent/'data/national_v26'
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
CREATE TABLE IF NOT EXISTS national_additions_v26 (
 id TEXT PRIMARY KEY, registration_id TEXT NOT NULL, previous_registration_id TEXT NOT NULL,
 event TEXT NOT NULL, scope TEXT NOT NULL, document TEXT NOT NULL, year INTEGER NOT NULL,
 military_name_match INTEGER NOT NULL CHECK(military_name_match IN (0,1)),
 manufacturer_key TEXT NOT NULL, trade_key TEXT NOT NULL, search_text TEXT NOT NULL,
 row_json TEXT NOT NULL, row_sha TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS national_v26_reg ON national_additions_v26(registration_id);
CREATE INDEX IF NOT EXISTS national_v26_prev ON national_additions_v26(previous_registration_id);
CREATE INDEX IF NOT EXISTS national_v26_doc ON national_additions_v26(document);
CREATE INDEX IF NOT EXISTS national_v26_scope ON national_additions_v26(scope,event,year);
CREATE INDEX IF NOT EXISTS national_v26_military ON national_additions_v26(military_name_match);
CREATE VIEW IF NOT EXISTS national_dav_v26 AS SELECT * FROM national_dav_v25 UNION ALL SELECT * FROM national_additions_v26;
"""
def coverage():
 new=json.loads((DATA/'coverage.json').read_text(encoding='utf-8'))
 old=inherited.coverage()
 return {**old,'documents':old['documents']+new['documents'],'quarantine_count':old['quarantine_count']+new['quarantine_count'],'v26_addition':new,'notice':'Danh mục quyết định lịch sử; không phải bản xuất đầy đủ quốc gia.'}
def policies():
 return {(d['document'],a['appendix']):(d['source_url'],a) for d in coverage()['documents'] for a in d['appendices']}
def additions():
 new=[]
 for p in sorted(DATA.glob('records_*.json')):new.extend(json.loads(p.read_text(encoding='utf-8')))
 return new
def inputs():return inherited.inputs()+additions()
def is_military(r):return inherited.is_military(r)
def setup(c,inherited_ready=False):
 if not inherited_ready:inherited.setup(c)
 c.executescript(SCHEMA)
 rows=additions();pol=policies();ids=set();old_ids={r[0] for r in c.execute('SELECT id FROM national_dav_v25')}
 for r in rows:
  validator.validate(r,pol);i=ident(r);req(i not in ids and i not in old_ids,'Trùng mã chứng cứ');ids.add(i)
  old=c.execute('SELECT row_json,row_sha FROM national_additions_v26 WHERE id=?',(i,)).fetchone()
  if old:req(tuple(old)==(canonical(r),sha(r)),'Chứng cứ thay đổi; không ghi đè')
 c.executemany('INSERT OR IGNORE INTO national_additions_v26 VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',[
 (ident(r),r['registration_id'],r['previous_registration_id'],r['event'],r['scope'],r['document'],int(r['document'][-5:-1]),int(is_military(r)),fold(r['manufacturer']),fold(r['trade_name']),fold(' '.join(str(r[k]) for k in ('trade_name','composition','dosage_form','registrant','manufacturer','registration_id','previous_registration_id','document'))),canonical(r),sha(r)) for r in rows])
 req(c.execute('SELECT count(*) FROM national_additions_v26').fetchone()[0]==len(rows),'Kho ngoài bản phát hành')
 for d in coverage()['v26_addition']['documents']:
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
  xs=c.execute('SELECT row_json,row_sha FROM national_dav_v26 WHERE registration_id=? OR previous_registration_id=? LIMIT 201',(node,node)).fetchall()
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
 return {'aliases':sorted(seen),'documentary_rows':len(records),'same_number_multiple_rows':collision,'textual_difference':differences,'branch':branches,'cycle':cycle,'truncated':truncated,'withdrawal_evidence':withdrawal,'withdrawal_number_mentions':withdrawal_v20.lookup(c,sorted(seen)),'decision_gate':'REVIEW_REQUIRED','explicit_edges':sorted([{'previous_registration_id':p,'registration_id':v} for p,vs in out.items() for v in vs],key=lambda x:(x['previous_registration_id'],x['registration_id']))}
def stats(c):
 counts=dict(c.execute('SELECT event,count(*) FROM national_dav_v26 GROUP BY event'))
 c1=lambda sql:c.execute(sql).fetchone()[0]
 return {'documentary_observations':sum(counts.values()),'grants':counts.get('GRANT',0),'renewals':counts.get('RENEWAL',0),'withdrawals':counts.get('WITHDRAWAL',0),
 'distinct_registration_ids':c1('SELECT count(DISTINCT registration_id) FROM national_dav_v26'),
 'previous_registration_ids':c1("SELECT count(DISTINCT previous_registration_id) FROM national_dav_v26 WHERE previous_registration_id<>''"),
 'documents':c1('SELECT count(DISTINCT document) FROM national_dav_v26'),
 'manufacturer_name_strings':c1('SELECT count(DISTINCT manufacturer_key) FROM national_dav_v26'),
 'military_name_matches':c1('SELECT count(*) FROM national_dav_v26 WHERE military_name_match=1'),
 'domestic':c1("SELECT count(*) FROM national_dav_v26 WHERE scope='DOMESTIC'"),
 'foreign':c1("SELECT count(*) FROM national_dav_v26 WHERE scope='FOREIGN'"),
 'unspecified':c1("SELECT count(*) FROM national_dav_v26 WHERE scope='UNSPECIFIED'"),
 'duplicated_registration_ids':c1('SELECT count(*) FROM (SELECT registration_id FROM national_dav_v26 GROUP BY registration_id HAVING count(*)>1)'),
 'renewals_without_explicit_previous':c1("SELECT count(*) FROM national_dav_v26 WHERE event='RENEWAL' AND previous_registration_id=''"),
 'withdrawal_number_mentions':c1('SELECT count(*) FROM withdrawal_mentions_v20'),'current_verified':0,'supply_verified':0}
def overview(c,q='',manufacturer='',event='ALL',scope='ALL',year='ALL',military_only=False,offset=0,limit=50):
 req(type(q)==str and len(q)<=200 and type(manufacturer)==str and len(manufacturer)<=250,'Từ khóa quá dài')
 req(event in ('ALL','GRANT','RENEWAL','WITHDRAWAL') and scope in ('ALL','DOMESTIC','FOREIGN','UNSPECIFIED'),'Sai bộ lọc')
 req(type(year)==str and year in ('ALL','2024','2025','2026') and type(military_only)==bool,'Sai bộ lọc')
 req(type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Sai phân trang')
 where=[];args=[];cache={};query_mentions=[]
 if REG.fullmatch(q.strip().upper()):
  trace=component(c,q.strip().upper());alias=trace['aliases'];p=','.join('?'*len(alias))
  where.append(f'(registration_id IN ({p}) OR previous_registration_id IN ({p}))');args+=alias*2
  for a in alias:cache[a]=trace
  query_mentions=trace['withdrawal_number_mentions']
 else:
  for t in fold(q).split():where.append('instr(search_text,?)>0');args.append(t)
 if manufacturer:where.append('instr(manufacturer_key,?)>0');args.append(fold(manufacturer))
 for key,v in [('event',event),('scope',scope),('year',year)]:
  if v!='ALL':where.append(key+'=?');args.append(v)
 if military_only:where.append('military_name_match=1')
 w=' WHERE '+' AND '.join(where) if where else ''
 total=c.execute('SELECT count(*) FROM national_dav_v26'+w,args).fetchone()[0];out=[]
 for x in c.execute('SELECT row_json,row_sha FROM national_dav_v26'+w+' ORDER BY trade_key,id LIMIT ? OFFSET ?',args+[limit,offset]):
  r=decode(x);rid=r['registration_id']
  if rid not in cache:
   comp=component(c,rid)
   for a in comp['aliases']:cache[a]=comp
  r.update({'military_name_match':is_military(r),'current_status':'NOT_VERIFIED','supply_status':'NOT_VERIFIED','trace':cache[rid]});out.append(r)
 return {'stats':stats(c),'total':total,'offset':offset,'limit':limit,'rows':out,'notice':NOTICE,'link_notice':LINK_NOTICE,'coverage':coverage(),'query_withdrawal_mentions':query_mentions}
def export(db,csv_path):
 db=Path(db);csv_path=Path(csv_path);req(not db.exists() and not csv_path.exists(),'Không ghi đè bản xuất')
 with sqlite3.connect(db) as c:
  setup(c);s=stats(c);req(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','SQLite lỗi')
  # Public documentary-only registry; no clinical, inventory, credentials or patient tables.
  with csv_path.open('x',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=(*prior.FIELDS,'decision_date','scope','evidence_id','row_sha256','military_name_match','current_status','supply_status'))
   w.writeheader()
   for x in c.execute('SELECT row_json,row_sha FROM national_dav_v26 ORDER BY id'):
    r=decode(x);r.update(military_name_match=is_military(r),current_status='NOT_VERIFIED',supply_status='NOT_VERIFIED')
    w.writerow({k:("'"+v if isinstance(v,str) and v[:1] in ('=','+','-','@','\t','\r') else v) for k,v in r.items()})
 return s
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--sqlite',required=True);p.add_argument('--csv',required=True);a=p.parse_args()
 print(json.dumps(export(a.sqlite,a.csv),ensure_ascii=False,indent=2))
