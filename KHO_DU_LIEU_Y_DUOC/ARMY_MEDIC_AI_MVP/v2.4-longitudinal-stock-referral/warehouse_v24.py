"""DEMO warehouse review, exact batch-source watch and independent physical-count evidence.
Never determine lawful supply, automatically dispose, adjust inventory or endorse a medication.
"""
import json,re
from pathlib import Path
from datetime import datetime,timedelta
import care_v24 as C
from linkage_v22 import require,rows,sha,canon,fields,num,txt,VN
NOTICE='DEMO logistics. Danh mục thu hồi không đầy đủ; không khớp không đồng nghĩa an toàn. Cảnh báo hết hạn theo ngày Việt Nam; không kết luận thuốc đủ điều kiện cấp phát. Đối chiếu quyết định và dược sĩ.'
DATA=Path(__file__).parent/'data/recall_lots_v24.json'
READ={'warehouse_page_v24','count_read_v24'}
WRITE={'count_create_v24','count_review_v24'}
ACTIONS=READ|WRITE
ROLE_ACTIONS={'admin':ACTIONS,'pharmacy':ACTIONS,'reviewer':READ,'medic':set()}
TABLES=('recall_batches24','stock_counts24','stock_count_reviews24')
SCHEMA="""
CREATE TABLE IF NOT EXISTS recall_batches24(document TEXT PRIMARY KEY,payload TEXT NOT NULL,digest TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS stock_counts24(id INTEGER PRIMARY KEY,actor TEXT NOT NULL,note TEXT NOT NULL,payload TEXT NOT NULL,digest TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS stock_count_reviews24(count_id INTEGER PRIMARY KEY REFERENCES stock_counts24(id),actor TEXT NOT NULL,note TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
"""
def today():return datetime.now(VN).date()
def setup(c):
 c.executescript(SCHEMA)
 data=json.loads(DATA.read_text())
 for r in data['rows']:
  require(set(r)=={'document','product','registration','batch','expiry','manufacturer','source_url','location','observed_on'},'Cấu trúc nguồn sai')
  require(isinstance(r['registration'],list) and all(isinstance(x,str) and re.fullmatch(r'[A-Z0-9-]+',x) for x in r['registration']),'Số đăng ký không hợp lệ')
  require(r['source_url'].startswith('https://dav.gov.vn/upload_images/files/') and r['location']=='Điều 1, trang 2','Nguồn không hợp lệ')
  C.day(r['expiry']);C.day(r['observed_on'])
  old=c.execute('SELECT payload,digest FROM recall_batches24 WHERE document=?',(r['document'],)).fetchone()
  if old:require(tuple(old)==(canon(r),sha(r)),'Nguồn lô thay đổi')
  else:c.execute('INSERT INTO recall_batches24 VALUES(?,?,?)',(r['document'],canon(r),sha(r)))
 require(c.execute('SELECT count(*) FROM recall_batches24').fetchone()[0]==len(data['rows']),'Kho nguồn lệch bản phát hành')
 for t in TABLES:
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'append-only DEMO'); END")
def allowed(role,a):
 if a not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Không có quyền kho')
def sources(c):
 out=[]
 for r in c.execute('SELECT payload,digest FROM recall_batches24 ORDER BY document'):
  d=json.loads(r['payload']);require(sha(d)==r['digest'],'Nguồn lô hỏng');out.append({**d,'digest':r['digest']})
 return out
def matches(c,reg,lot,src=None):
 # Only DEMO-prefixed batches; remove exactly one prefix, retain zeroes. Do not infer aliases.
 if not isinstance(lot,str) or not lot.startswith('DEMO-'):return []
 return [x for x in (sources(c) if src is None else src) if reg in x['registration'] and lot[5:]==x['batch']]
def guard(c,id):
 r=c.execute('SELECT reg,lot FROM lots WHERE id=?',(id,)).fetchone();require(r,'Không có lô')
 require(not matches(c,r['reg'],r['lot']),'Trùng số đăng ký và số lô DEMO với quyết định nguồn; chặn xuất mô phỏng, cần đối soát')
def state(c,r,src,t,near):
 batch=matches(c,r['reg'],r['lot'],src)
 mention=[x[0] for x in c.execute('SELECT document FROM withdrawal_mentions_v20 WHERE registration_number=? ORDER BY document',(r['reg'],))]
 dt=C.day(r['expiry']);days=(dt-t).days
 return {**r,'days_to_expiry':days,'expiry_flag':'expired_or_due' if days<=0 else 'near' if days<=near else 'later',
 'local_hold':r['product_state']=='hold' or r['lot_state']=='hold','batch_source_matches':[x['document'] for x in batch],
 'registration_mentions':mention,'source_check_required':True,'release_allowed':False}
def lot_rows(c,q='',offset=0,limit=100,near=90):
 require(type(q)==str and len(q)<=80 and type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=200 and type(near)==int and 1<=near<=365,'Bộ lọc sai')
 where=" WHERE (?='' OR l.reg=? OR l.lot=?)";args=(q,q,q)
 cnt=c.execute('SELECT count(*) FROM lots l'+where,args).fetchone()[0]
 r=rows(c,"""SELECT l.id,l.reg,p.name,l.lot,l.expiry,l.qty,l.unit,k.state lot_state,x.state product_state
 FROM lots l JOIN products p ON p.reg=l.reg LEFT JOIN lot_controls k ON k.lot_id=l.id LEFT JOIN restrictions x ON x.reg=l.reg"""+where+' ORDER BY l.expiry,l.id LIMIT ? OFFSET ?',(*args,limit,offset))
 src=sources(c);t=today()
 return {'lots':[state(c,x,src,t,near) for x in r],'total':cnt,'offset':offset,'limit':limit,'near':near,'today':str(t),'sources':src,'query':q,'notice':NOTICE}
def counts(c):
 return rows(c,"SELECT x.id,x.actor,x.created,x.digest,r.actor AS reviewer,r.created AS reviewed FROM stock_counts24 x LEFT JOIN stock_count_reviews24 r ON r.count_id=x.id ORDER BY x.id DESC LIMIT 200")
def overview(c,role,q=''):
 allowed(role,'warehouse_page_v24');return {**lot_rows(c,q),'counts':counts(c)}
def snapshot(c,i):
 r=c.execute("""SELECT l.id,l.reg,l.lot,l.expiry,l.qty,l.unit,(SELECT count(*) FROM movements WHERE lot_id=l.id) movement_count,
 (SELECT COALESCE(max(id),0) FROM movements WHERE lot_id=l.id) movement_last,
 (SELECT COALESCE(sum(delta),0) FROM movements WHERE lot_id=l.id) ledger,
 (SELECT state FROM restrictions WHERE reg=l.reg) product_state,(SELECT state FROM lot_controls WHERE lot_id=l.id) lot_state FROM lots l WHERE l.id=?""",(i,)).fetchone()
 require(r,'Không có lô');return dict(r)
def count_read(c,i):
 r=c.execute('SELECT * FROM stock_counts24 WHERE id=?',(i,)).fetchone();require(r,'Không có bản kiểm')
 d=json.loads(r['payload']);require(sha(d)==r['digest'],'Hash biên bản sai')
 drift=[x['snapshot']['id'] for x in d['rows'] if snapshot(c,x['snapshot']['id'])!=x['snapshot']]
 rv=c.execute('SELECT * FROM stock_count_reviews24 WHERE count_id=?',(i,)).fetchone()
 return {'id':i,'payload':d,'digest':r['digest'],'drift_lots':drift,'source_current':not drift,'review':dict(rv) if rv else None,'notice':'Chỉ lưu bằng chứng kiểm đếm mô phỏng, không điều chỉnh tồn và không duyệt cấp phát.'}
def process(c,a,d,actor,role):
 allowed(role,a);C.actor_ok(actor)
 if a=='warehouse_page_v24':fields(d,{'query','offset','limit','near'});return lot_rows(c,d['query'],d['offset'],d['limit'],d['near'])
 if a=='count_read_v24':fields(d,{'id'});return count_read(c,num(d,'id'))
 def run():
  if a=='count_create_v24':
   fields(d,{'op_key','items','note'});items=d['items'];require(isinstance(items,list) and 1<=len(items)<=200,'Cần 1–200 lô')
   out=[];seen=set()
   for x in items:
    require(type(x)==dict,'Dòng kiểm đếm phải là object');fields(x,{'id','counted'});i=num(x,'id');require(i not in seen,'Trùng lô');seen.add(i)
    n=x['counted'];require(type(n)==int and 0<=n<=1000000,'Số kiểm đếm không hợp lệ')
    s=snapshot(c,i);out.append({'snapshot':s,'counted':n,'difference':n-s['qty'],'ledger_difference':s['qty']-s['ledger']})
   p={'rows':sorted(out,key=lambda x:x['snapshot']['id']),'actor':actor,'note':C.note(d),'today':str(today()),'demo':True}
   i=c.execute('INSERT INTO stock_counts24(actor,note,payload,digest) VALUES(?,?,?,?)',(actor,p['note'],canon(p),sha(p))).lastrowid;return {'id':i,'digest':sha(p)}
  if a=='count_review_v24':
   fields(d,{'op_key','id','note'});i=num(d,'id');r=count_read(c,i)
   require(not r['review'] and r['source_current'],'Đã rà soát hoặc tồn/biến động thay đổi; lập bản mới')
   require(r['payload']['actor']!=actor,'Người rà soát phải khác người lập')
   c.execute('INSERT INTO stock_count_reviews24(count_id,actor,note) VALUES(?,?,?)',(i,actor,C.note(d)));return {'id':i,'state':'reviewed_evidence_only'}
  raise ValueError('Không hỗ trợ')
 return C.once(c,a,d,actor,run)
