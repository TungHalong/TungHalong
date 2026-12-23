"""V1.2 extensions. All workflows remain synthetic engineering DEMO."""
import hashlib,json,sqlite3,re
from datetime import date,timedelta
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def need(ok,msg):
 if not ok:raise ValueError(msg)
def s(d,k,n=500):
 v=d.get(k);need(isinstance(v,str) and 0<len(v.strip())<=n,'Thiếu/sai '+k);return v.strip()
def num(d,k,lo=1,hi=1000000):
 v=d.get(k);need(type(v)==int and lo<=v<=hi,'Sai '+k);return v
def code(d,k):
 v=s(d,k,36);need(re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',v),'Chỉ mã DEMO');return v
SCHEMA="""
CREATE TABLE IF NOT EXISTS dat_batches(hash TEXT PRIMARY KEY, origin TEXT NOT NULL, declared_count INTEGER NOT NULL, accepted INTEGER NOT NULL, unchanged INTEGER NOT NULL, conflicts INTEGER NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS revisions(id INTEGER PRIMARY KEY, reg TEXT NOT NULL REFERENCES products(reg), hash TEXT NOT NULL, payload TEXT NOT NULL, state TEXT NOT NULL CHECK(state IN ('pending','source_observed','conflict','rejected','documented')), batch TEXT REFERENCES dat_batches(hash), reviewer TEXT, reason TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(reg,hash));
CREATE TABLE IF NOT EXISTS restrictions(reg TEXT PRIMARY KEY REFERENCES products(reg), state TEXT NOT NULL CHECK(state IN ('hold','review_pending')), evidence TEXT NOT NULL, actor TEXT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS lot_controls(lot_id INTEGER PRIMARY KEY REFERENCES lots(id), state TEXT NOT NULL CHECK(state IN ('hold','review_pending')), reason TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS visit_notes(id INTEGER PRIMARY KEY,visit INTEGER NOT NULL REFERENCES visits(id),actor TEXT NOT NULL,note TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS operation_keys(key TEXT PRIMARY KEY,payload_hash TEXT NOT NULL,result TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ref_cards(id TEXT PRIMARY KEY,title TEXT NOT NULL,source TEXT NOT NULL,version TEXT NOT NULL,overview TEXT NOT NULL,observations TEXT NOT NULL,review TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS idx_rev_reg ON revisions(reg);
CREATE INDEX IF NOT EXISTS idx_lot_reg_exp ON lots(reg,expiry);
CREATE INDEX IF NOT EXISTS idx_visits_patient ON visits(patient);
"""
def payload(r):
 p={k:r[k] for k in ('reg','name','form','route','release','source_url','decision','expiry')};p['ingredients']=json.loads(r['ingredients']);return p
def baseline(c,reg):
 r=c.execute('SELECT * FROM products WHERE reg=?',(reg,)).fetchone();p=payload(r);c.execute('INSERT OR IGNORE INTO revisions(reg,hash,payload,state) VALUES(?,?,?,?)',(reg,digest(p),canonical(p),r['source_status']))
def setup(db,c):
 c.executescript(SCHEMA)
 for reg,name,ingredient,strength,form,decision,kind in json.loads((ROOT/'data/dav_observations_v12.json').read_text()):
  p=dict(reg=reg,name=name,ingredients=[dict(name=ingredient,strength=strength)],form=form,route='chưa xác minh',release='chưa xác minh',source_url='https://dichvucong.dav.gov.vn/'+('congbothuockhongkedon/' if kind=='otc' else 'congbothuoc/index/'),decision=decision+', 19/11/2026',expiry='2031-11-19')
  db.product(c,p,seed=True)
 for r in db.rows(c,'SELECT * FROM products'):
  baseline(c,r['reg'])
 for r in json.loads((ROOT/'data/reference_cards_v12.json').read_text()):
  c.execute('INSERT OR IGNORE INTO ref_cards VALUES(?,?,?,?,?,?,?)',tuple(r[k] for k in ('id','title','source','version','overview','observations','review')))
def get(db,c,q):
 return {'coverage':{'products':c.execute('SELECT count(*) FROM products').fetchone()[0],'pending':c.execute("SELECT count(*) FROM revisions WHERE state IN ('pending','conflict')").fetchone()[0],'documented':c.execute("SELECT count(*) FROM revisions WHERE state='documented'").fetchone()[0],'reference_cards':c.execute('SELECT count(*) FROM ref_cards').fetchone()[0],'clinical_approved':0},'batches':db.rows(c,'SELECT * FROM dat_batches ORDER BY created DESC LIMIT 100'),'revisions':db.rows(c,'SELECT id,reg,state,hash,reviewer,reason FROM revisions ORDER BY id DESC LIMIT 200'),'holds':db.rows(c,'SELECT * FROM restrictions'),'lot_controls':db.rows(c,'SELECT * FROM lot_controls'),'cards':db.rows(c,'SELECT * FROM ref_cards'),'notes':db.rows(c,'SELECT * FROM visit_notes ORDER BY id DESC LIMIT 100')}
ACTIONS={'stage_import','review_revision','product_hold','lot_hold','stock_plan','visit_note','stock_adjust_once','reconcile','handover_summary','catalog_page'}
def process(db,c,action,d):
 if action=='catalog_page':
  offset=num(d,'offset',0,1000000);limit=num(d,'limit',1,500);q=d.get('query','');need(isinstance(q,str) and len(q)<=200,'Sai truy vấn')
  from app import fold
  term=fold(q)
  where=" WHERE instr(fold(reg||' '||name||' '||ingredients),?)>0 OR ?='' "
  total=c.execute('SELECT count(*) FROM products'+where,(term,term)).fetchone()[0]
  rs=db.rows(c,'SELECT reg,name,ingredients,form,route,release,source_status,review_status,source_url,decision,expiry FROM products'+where+' ORDER BY reg LIMIT ? OFFSET ?',(term,term,limit,offset))
  return {'total':total,'offset':offset,'limit':limit,'rows':rs,'next_offset':offset+limit if offset+limit<total else None,'clinical_approved':False}
 if action=='stage_import':
  rows=d.get('rows');need(isinstance(rows,list) and 1<=len(rows)<=500,'Lô 1–500');origin=s(d,'origin',200); declared=num(d,'declared_count',1,500);need(declared==len(rows),'Sai số dòng khai báo')
  h=digest([origin,rows]);r=c.execute('SELECT * FROM dat_batches WHERE hash=?',(h,)).fetchone()
  if r:return {'replay':True,**dict(r)}
  c.execute('INSERT INTO dat_batches(hash,origin,declared_count,accepted,unchanged,conflicts) VALUES(?,?,?,0,0,0)',(h,origin,declared))
  counts=dict(accepted=0,unchanged=0,conflicts=0);seen=set()
  for p in rows:
   need(isinstance(p,dict),'Mỗi dòng phải là object')
   reg=s(p,'reg',80);need(reg not in seen,'Trùng đăng ký trong lô');seen.add(reg)
   # Validate input using same insertion validation under a savepoint; remove old only in a temporary in-memory DB.
   p={k:p.get(k,'') for k in ('reg','name','ingredients','form','route','release','source_url','decision','expiry')}
   old=c.execute('SELECT 1 FROM products WHERE reg=?',(reg,)).fetchone()
   if old:
    with sqlite3.connect(':memory:') as tmp:
     tmp.row_factory=sqlite3.Row;tmp.executescript((ROOT/'schema.sql').read_text());db.product(tmp,p);p=payload(tmp.execute('SELECT * FROM products WHERE reg=?',(reg,)).fetchone())
   else:
    db.product(c,p);p=payload(c.execute('SELECT * FROM products WHERE reg=?',(reg,)).fetchone())
   ph=digest(p)
   if c.execute('SELECT 1 FROM revisions WHERE reg=? AND hash=?',(reg,ph)).fetchone():counts['unchanged']+=1;continue
   state='conflict' if old else 'pending'
   c.execute('INSERT INTO revisions(reg,hash,payload,state,batch) VALUES(?,?,?,?,?)',(reg,ph,canonical(p),state,h));counts['conflicts' if old else 'accepted']+=1
  c.execute('UPDATE dat_batches SET accepted=?,unchanged=?,conflicts=? WHERE hash=?',(*counts.values(),h));db.audit(c,action,h);return {'hash':h,'replay':False,**counts}
 if action=='review_revision':
  id=num(d,'id'); actor=code(d,'actor');reason=s(d,'reason');state=s(d,'state');need(state in ('documented','rejected'),'Chỉ ghi nhận đối soát DEMO, không duyệt lâm sàng')
  row=c.execute('SELECT state FROM revisions WHERE id=?',(id,)).fetchone();need(row and row[0] in ('pending','conflict','source_observed'),'Không được thay trạng thái này')
  c.execute('UPDATE revisions SET state=?,reviewer=?,reason=? WHERE id=?',(state,actor,reason,id));db.audit(c,action,id);return {'state':state,'clinical_approved':False}
 if action=='product_hold':
  reg=s(d,'reg');actor=code(d,'actor');e=s(d,'evidence');c.execute("INSERT INTO restrictions(reg,state,evidence,actor) VALUES(?,'hold',?,?) ON CONFLICT(reg) DO UPDATE SET state='hold',evidence=excluded.evidence,actor=excluded.actor,at=CURRENT_TIMESTAMP",(reg,e,actor));db.audit(c,action,reg);return {'state':'hold'}
 if action=='lot_hold':
  id=num(d,'id');c.execute("INSERT INTO lot_controls VALUES(?,'hold',?) ON CONFLICT(lot_id) DO UPDATE SET state='hold',reason=excluded.reason",(id,s(d,'reason')));db.audit(c,action,id);return {'state':'hold'}
 if action=='stock_plan':
  reg=s(d,'reg');unit=s(d,'unit');qty=num(d,'qty');asof=date.fromisoformat(s(d,'asof')).isoformat();available=[];excluded=[];remain=qty
  rows=db.rows(c,'SELECT l.*,r.state product_state,k.state lot_state FROM lots l LEFT JOIN restrictions r ON l.reg=r.reg LEFT JOIN lot_controls k ON l.id=k.lot_id WHERE l.reg=? ORDER BY l.expiry,l.id',(reg,))
  for r in rows:
   why='blocked' if r['product_state']=='hold' or r['lot_state']=='hold' else 'expired' if r['expiry']<=asof else 'unit_mismatch' if r['unit']!=unit else 'empty' if r['qty']==0 else ''
   if not why:
    from warehouse_v24 import matches
    if matches(c,r['reg'],r['lot']):why='batch_source_match'
   if why:excluded.append({'id':r['id'],'reason':why});continue
   take=min(remain,r['qty'])
   if take:available.append({'id':r['id'],'expiry':r['expiry'],'qty':take});remain-=take
  return {'simulation_only':True,'plan':available,'excluded':excluded,'unfilled':remain,'notice':'FEFO mô phỏng, không cấp thuốc, không xác nhận hiệu lực lưu hành.'}
 if action=='visit_note':
  v=num(d,'visit');actor=code(d,'actor');n=s(d,'note',2000);c.execute('INSERT INTO visit_notes(visit,actor,note) VALUES(?,?,?)',(v,actor,n));db.audit(c,action,v);return {'ok':True}
 if action=='stock_adjust_once':
  key=code(d,'key');delta=num(d,'delta',-1000000,1000000);need(delta!=0,'Delta bằng 0');id=num(d,'id');reason=s(d,'reason');ph=digest(d)
  r=c.execute('SELECT * FROM operation_keys WHERE key=?',(key,)).fetchone()
  if r:need(r['payload_hash']==ph,'Mã thao tác đã dùng với dữ liệu khác');return {'replay':True,**json.loads(r['result'])}
  row=c.execute('SELECT l.qty,l.expiry,k.state,r.state FROM lots l LEFT JOIN lot_controls k ON l.id=k.lot_id LEFT JOIN restrictions r ON l.reg=r.reg WHERE l.id=?',(id,)).fetchone()
  need(row and row[0]+delta>=0,'Không đủ tồn');need(delta>0 or (row[1]>__import__('care_v24').today().isoformat() and row[2]!='hold' and row[3]!='hold'),'Lô hết hạn/cách ly; không trừ tồn bằng thao tác này')
  if delta<0:
   from warehouse_v24 import guard
   guard(c,id)
  c.execute('UPDATE lots SET qty=qty+? WHERE id=?',(delta,id));c.execute('INSERT INTO movements(lot_id,delta,reason) VALUES(?,?,?)',(id,delta,reason));result={'qty':row[0]+delta};c.execute('INSERT INTO operation_keys VALUES(?,?,?)',(key,ph,canonical(result)));db.audit(c,action,id);return {'replay':False,**result}
 if action=='reconcile':
  a=db.rows(c,'SELECT l.id,l.qty,COALESCE(SUM(m.delta),0) ledger FROM lots l LEFT JOIN movements m ON l.id=m.lot_id GROUP BY l.id HAVING l.qty!=COALESCE(SUM(m.delta),0)');return {'discrepancies':a,'integrity':c.execute('PRAGMA integrity_check').fetchone()[0],'foreign_key_errors':db.rows(c,'PRAGMA foreign_key_check')}
 if action=='handover_summary':
  v=num(d,'visit');r=c.execute('SELECT * FROM visits WHERE id=?',(v,)).fetchone();need(r,'Không có lượt khám')
  from app import triage
  return {'demo':True,'visit':dict(r),'flags_level':triage(json.loads(r['flags'])),'notes':db.rows(c,'SELECT * FROM visit_notes WHERE visit=?',(v,)),'referrals':db.rows(c,'SELECT * FROM referrals WHERE visit=?',(v,)),'notice':'Nháp bàn giao, cần người có thẩm quyền xác nhận; không chẩn đoán.'}
