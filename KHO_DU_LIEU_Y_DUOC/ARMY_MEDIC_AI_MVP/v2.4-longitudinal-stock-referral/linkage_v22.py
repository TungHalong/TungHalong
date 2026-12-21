"""DEMO joins and stock workflow. A stock issue is logistics simulation, never a prescription."""
import json,re,hashlib
from datetime import datetime,date,timezone,timedelta
VN=timezone(timedelta(hours=7))
SCHEMA="""
CREATE TABLE IF NOT EXISTS case_supply22(
 id INTEGER PRIMARY KEY, op_key TEXT UNIQUE NOT NULL, visit INTEGER NOT NULL REFERENCES visits(id),
 reg TEXT NOT NULL REFERENCES products(reg), qty INTEGER NOT NULL CHECK(qty>0), reason TEXT NOT NULL,
 maker TEXT NOT NULL, content_hash TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS supply_history22(
 id INTEGER PRIMARY KEY, request INTEGER NOT NULL REFERENCES case_supply22(id),
 state TEXT NOT NULL CHECK(state IN('draft','reviewed','issued','cancelled','rejected')),
 actor TEXT NOT NULL,note TEXT NOT NULL,lot INTEGER REFERENCES lots(id),
 movement INTEGER UNIQUE REFERENCES movements(id), created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(request,state),
 CHECK((state='issued' AND lot IS NOT NULL AND movement IS NOT NULL) OR (state!='issued' AND movement IS NULL)),
 CHECK((state IN ('reviewed','issued') AND lot IS NOT NULL) OR (state NOT IN ('reviewed','issued'))));
CREATE INDEX IF NOT EXISTS cs22_visit ON case_supply22(visit);
CREATE INDEX IF NOT EXISTS sh22_req ON supply_history22(request,id);
"""
ACTIONS={'case_read_v22','case_supply_create_v22','case_supply_review_v22','case_supply_issue_v22','case_supply_cancel_v22','case_supply_reject_v22','case_reconcile_v22'}
ROLE_ACTIONS={'medic':{'case_read_v22','case_supply_create_v22','case_supply_cancel_v22'},
 'pharmacy':{'case_supply_review_v22','case_supply_issue_v22','case_supply_reject_v22','case_reconcile_v22'},
 'reviewer':{'case_read_v22','case_reconcile_v22'},'admin':ACTIONS}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def allowed(role,action):
 if action not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Vai trò không có quyền nghiệp vụ')
def setup(c):
 c.executescript(SCHEMA)
 for t in ('case_supply22','supply_history22'):
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'append-only DEMO'); END")
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def num(d,k):
 v=d.get(k);require(type(v)==int and 0<v<=100000000,'Sai '+k);return v
def txt(d,k,n=200):
 v=d.get(k);require(type(v)==str and 0<len(v.strip())<=n and not any(ord(a)<32 and a not in '\n\t\r' for a in v),'Sai '+k);return v.strip()
def fields(d,req):require(set(d)==set(req),'Sai trường yêu cầu')
def rows(c,q,args=()):return [dict(x) for x in c.execute(q,args)]
def visit(c,i):
 r=c.execute('SELECT * FROM visits WHERE id=?',(i,)).fetchone();require(r,'Không có lượt khám');return dict(r)
def last(c,i):
 r=c.execute('SELECT * FROM supply_history22 WHERE request=? ORDER BY id DESC LIMIT 1',(i,)).fetchone();require(r,'Không có lịch sử yêu cầu');return dict(r)
def req(c,i):
 r=c.execute('SELECT * FROM case_supply22 WHERE id=?',(i,)).fetchone();require(r,'Không có yêu cầu');return dict(r)
def log(c,request,state,actor,note,lot=None,movement=None):
 return c.execute('INSERT INTO supply_history22(request,state,actor,note,lot,movement) VALUES(?,?,?,?,?,?)',(request,state,actor,note,lot,movement)).lastrowid
def list_supply(c,visit_id=None,role='admin',maxrows=500):
 # Pharmacy sees only record number, encounter reference and logistics reason, never patient identity/history.
 q="""SELECT s.id,s.visit,s.reg,p.name,s.qty,s.reason,s.maker,s.created,h.state,h.lot,h.movement,h.actor AS last_actor,h.created AS changed
 FROM case_supply22 s JOIN products p ON p.reg=s.reg JOIN supply_history22 h ON h.id=(SELECT max(id) FROM supply_history22 WHERE request=s.id)"""
 if visit_id is not None:q+=' WHERE s.visit=?'
 q+=' ORDER BY s.id DESC LIMIT ?'
 v=rows(c,q,((visit_id,maxrows+1) if visit_id is not None else (maxrows+1,)))
 require(len(v)<=maxrows,'Quá giới hạn hiển thị; lọc theo lượt khám/kỳ')
 return v
def available(c,i,reg,qty):
 r=c.execute("""SELECT l.*,EXISTS(SELECT 1 FROM lot_controls lc WHERE lc.lot_id=l.id AND lc.state='hold') AS lot_hold,
 EXISTS(SELECT 1 FROM restrictions x WHERE x.reg=l.reg AND x.state='hold') AS product_hold FROM lots l WHERE l.id=?""",(i,)).fetchone()
 require(r and r['reg']==reg,'Lô không khớp số đăng ký yêu cầu')
 require(not r['lot_hold'] and not r['product_hold'],'Lô hoặc sản phẩm đang cách ly')
 require(r['expiry']>datetime.now(VN).date().isoformat(),'Lô hết hạn hoặc đến hạn')
 from warehouse_v24 import guard
 guard(c,i)
 require(r['qty']>=qty,'Không đủ tồn mô phỏng')
 return r
def dossier(c,i):
 v=visit(c,i);p=c.execute('SELECT * FROM patients WHERE code=?',(v['patient'],)).fetchone();require(p,'Không có hồ sơ nguồn')
 events=rows(c,'SELECT id,kind,observed,payload,actor FROM clinical_events15 WHERE visit=? ORDER BY observed,id',(i,))
 for e in events:e['payload']=json.loads(e['payload'])
 refs=rows(c,'SELECT * FROM referrals WHERE visit=? ORDER BY id',(i,))
 hand=rows(c,"SELECT h.id,h.version,h.digest,h.actor,h.created,(SELECT state FROM handover_events15 WHERE handover=h.id ORDER BY id DESC LIMIT 1) AS state FROM handovers15 h WHERE h.visit=? ORDER BY h.version",(i,))
 return {'patient':dict(p),'visit':v,'events':events,'notes':rows(c,'SELECT * FROM visit_notes WHERE visit=? ORDER BY id',(i,)),'referrals':refs,'handovers':hand,'supply':list_supply(c,i),'notice':'Chỉ dữ liệu DEMO. Không chẩn đoán, không coi cấp phát là kê đơn/điều trị.'}
def overview(c,role,q=''):
 if role=='pharmacy':return supply_overview(c,role)
 vs=rows(c,"SELECT v.id,v.patient,v.created,(SELECT count(*) FROM referrals r WHERE r.visit=v.id) AS referrals,(SELECT count(*) FROM case_supply22 t WHERE t.visit=v.id) AS requests FROM visits v WHERE (?='' OR v.patient=?) ORDER BY v.id DESC LIMIT 201",(q,q))
 require(len(vs)<=200,'Quá 200 lượt, lọc mã hồ sơ')
 return {'visits':vs,'notice':'Liên thông theo ID lượt khám; dữ liệu mô phỏng, không suy diễn chẩn đoán.'}
def supply_overview(c,role):
 info={'requests':list_supply(c,role=role),'lots':rows(c,'SELECT id,reg,lot,expiry,qty,unit FROM lots ORDER BY id DESC LIMIT 200'),'notice':'Mô phỏng kho, không kê đơn, không tự chọn hoặc thay thuốc.'}
 if role in ('admin','medic'):info['visits']=rows(c,'SELECT id,patient,created FROM visits ORDER BY id DESC LIMIT 200')
 return info
def reconcile(c):
 stock=rows(c,"SELECT l.id,l.reg,l.lot,l.qty,COALESCE(sum(m.delta),0) AS ledger FROM lots l LEFT JOIN movements m ON m.lot_id=l.id GROUP BY l.id HAVING l.qty<>COALESCE(sum(m.delta),0)")
 bad=rows(c,"""SELECT s.id AS request,h.id AS event,h.lot,h.movement FROM case_supply22 s JOIN supply_history22 h ON h.request=s.id AND h.state='issued'
 LEFT JOIN movements m ON m.id=h.movement LEFT JOIN lots l ON l.id=h.lot
 WHERE m.id IS NULL OR m.lot_id<>h.lot OR m.delta<>-s.qty OR l.reg<>s.reg""")
 return {'lot_mismatch':stock,'issue_mismatch':bad,'foreign_key_errors':[list(x) for x in c.execute('PRAGMA foreign_key_check')],'ok':not(stock or bad or list(c.execute('PRAGMA foreign_key_check')))}
def process(c,action,d,actor,role):
 allowed(role,action)
 if action=='case_read_v22':
  fields(d,{'visit'});return dossier(c,num(d,'visit'))
 if action=='case_reconcile_v22':
  fields(d,set());return reconcile(c)
 if action=='case_supply_create_v22':
  fields(d,{'op_key','visit','reg','qty','reason'});key=txt(d,'op_key',80);require(re.fullmatch(r'[A-Za-z0-9_-]{12,80}',key),'Mã thao tác không hợp lệ')
  v=num(d,'visit');reg=txt(d,'reg',80);qty=num(d,'qty');require(qty<=1000000,'Quá giới hạn số lượng')
  reason=txt(d,'reason',200);require(reason.startswith('DEMO'),'Chỉ lý do logistics DEMO, không ghi bệnh nhân hoặc chỉ định')
  visit(c,v);require(c.execute('SELECT 1 FROM products WHERE reg=?',(reg,)).fetchone(),'Sản phẩm chưa có trong tủ')
  material={'visit':v,'reg':reg,'qty':qty,'reason':reason,'maker':actor}
  h=sha(material);prev=c.execute('SELECT * FROM case_supply22 WHERE op_key=?',(key,)).fetchone()
  if prev:
   require(prev['content_hash']==h,'Mã thao tác đã dùng cho nội dung khác')
   return {'id':prev['id'],'state':last(c,prev['id'])['state'],'replay':True}
  i=c.execute('INSERT INTO case_supply22(op_key,visit,reg,qty,reason,maker,content_hash) VALUES(?,?,?,?,?,?,?)',(key,v,reg,qty,reason,actor,h)).lastrowid
  log(c,i,'draft',actor,'DEMO yêu cầu');return {'id':i,'state':'draft'}
 fields(d,{'id','lot','note'} if action=='case_supply_review_v22' else {'id','note'})
 i=num(d,'id');r=req(c,i);p=last(c,i);note=txt(d,'note',200);require(note.startswith('DEMO'),'Chỉ ghi chú DEMO')
 if action=='case_supply_cancel_v22':
  require(p['state']=='draft' and r['maker']==actor,'Chỉ người lập hủy khi còn nháp')
  log(c,i,'cancelled',actor,note);return {'id':i,'state':'cancelled'}
 require(r['maker']!=actor,'Người đối soát/cấp phát phải khác người lập')
 if action=='case_supply_reject_v22':
  require(p['state'] in ('draft','reviewed'),'Không thể từ chối ở trạng thái này')
  log(c,i,'rejected',actor,note);return {'id':i,'state':'rejected'}
 if action=='case_supply_review_v22':
  require(p['state']=='draft','Chỉ rà soát nháp');lot=num(d,'lot')
  available(c,lot,r['reg'],r['qty'])
  log(c,i,'reviewed',actor,note,lot=lot);return {'id':i,'state':'reviewed','lot':lot}
 if action=='case_supply_issue_v22':
  if p['state']=='issued':return {'id':i,'state':'issued','movement':p['movement'],'replay':True}
  require(p['state']=='reviewed','Chưa rà soát hoặc trạng thái đã đóng')
  lot=p['lot'];available(c,lot,r['reg'],r['qty'])
  changed=c.execute('UPDATE lots SET qty=qty-? WHERE id=? AND qty>=?',(r['qty'],lot,r['qty'])).rowcount
  require(changed==1,'Tồn vừa thay đổi')
  movement=c.execute('INSERT INTO movements(lot_id,delta,reason) VALUES(?,?,?)',(lot,-r['qty'],f'DEMO linked issue #{i}')).lastrowid
  log(c,i,'issued',actor,note,lot,movement);return {'id':i,'state':'issued','movement':movement}
 raise ValueError('Không hỗ trợ')
