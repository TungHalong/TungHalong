"""Structured DEMO drug evidence and encounter/handover workflows.
No prescribing, therapeutic equivalence, disease prediction, or clinical approval.
"""
import json,hashlib,re,unicodedata,math
from decimal import Decimal,InvalidOperation
from datetime import datetime,timezone
from pathlib import Path
import registry_v13
SCHEMA="""
CREATE TABLE IF NOT EXISTS drug_profiles15(id INTEGER PRIMARY KEY,snapshot TEXT NOT NULL,row_no INTEGER NOT NULL,reg TEXT NOT NULL,name TEXT NOT NULL,synthetic INTEGER NOT NULL,raw_digest TEXT NOT NULL,signature TEXT NOT NULL,payload TEXT NOT NULL,profile_hash TEXT NOT NULL,actor TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(snapshot,row_no,profile_hash),FOREIGN KEY(snapshot,row_no) REFERENCES dav_raw(snapshot,row_no));
CREATE INDEX IF NOT EXISTS drug15_sig ON drug_profiles15(signature,synthetic);
CREATE TABLE IF NOT EXISTS drug_reviews15(profile INTEGER PRIMARY KEY REFERENCES drug_profiles15(id),actor TEXT NOT NULL,state TEXT NOT NULL CHECK(state IN ('documented','rejected')),note TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS clinical_events15(id INTEGER PRIMARY KEY,visit INTEGER NOT NULL REFERENCES visits(id),kind TEXT NOT NULL CHECK(kind IN ('measurement','allergy','medication')),observed TEXT NOT NULL,payload TEXT NOT NULL,actor TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS clinical15_visit ON clinical_events15(visit,id);
CREATE TABLE IF NOT EXISTS handovers15(id INTEGER PRIMARY KEY,visit INTEGER NOT NULL REFERENCES visits(id),version INTEGER NOT NULL,payload TEXT NOT NULL,digest TEXT NOT NULL,actor TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(visit,version));
CREATE TABLE IF NOT EXISTS handover_events15(id INTEGER PRIMARY KEY,handover INTEGER NOT NULL REFERENCES handovers15(id),state TEXT NOT NULL CHECK(state IN ('draft','reviewed','simulated_sent','simulated_received')),actor TEXT NOT NULL,note TEXT NOT NULL,created TEXT DEFAULT CURRENT_TIMESTAMP,UNIQUE(handover,state));
"""
ACTIONS={'drug_record_v15','drug_review_v15','drug_compare_v15','measurement_v15','allergy_v15','medication_v15','clinical_read_v15','handover_read_v15','handover_draft_v15','handover_review_v15','handover_send_v15','handover_receive_v15','audit_verify_v15'}
ROOT=Path(__file__).resolve().parent
def require(x,m):
 if not x:raise ValueError(m)
def s(d,k,n=500):
 v=d.get(k);require(isinstance(v,str) and 0<len(v.strip())<=n,'Thiếu hoặc sai '+k);return v.strip()
def integer(d,k):
 v=d.get(k);require(type(v)==int and 1<=v<=100000000,'Sai '+k);return v
def canon(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(v):return hashlib.sha256(canon(v).encode()).hexdigest()
def norm(x):return ' '.join(unicodedata.normalize('NFKC',x).casefold().split())
def actor_ok(actor):require(isinstance(actor,str) and re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',actor),'Cần mã DEMO')
def setup(c):
 c.executescript(SCHEMA)
 for t in ('drug_profiles15','drug_reviews15','clinical_events15','handovers15','handover_events15'):
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'append-only DEMO'); END")
def amount(v):
 require(isinstance(v,str) and re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,9})?',v),'Hàm lượng dạng số thập phân text, dấu chấm')
 try:a=Decimal(v)
 except InvalidOperation:raise ValueError('Hàm lượng sai') from None
 require(a>0,'Hàm lượng phải >0')
 return a
def fixed(x):return format(x.normalize(),'f')
# Strict controlled units: mass quantities only can be normalized. No %/IU/concentration conversion.
def component(x):
 require(isinstance(x,dict) and set(x)=={'name','chemical_form','amount','unit','basis'},'Cần đủ tên, dạng hóa học, hàm lượng, đơn vị, cơ sở')
 name=norm(s(x,'name',200));chem=norm(s(x,'chemical_form',200));unit=s(x,'unit',10);basis=norm(s(x,'basis',80));a=amount(x['amount'])
 require(unit in ('mg','g','mcg','IU','percent','mmol'),'Đơn vị chưa hỗ trợ; không tự đổi')
 require(basis in ('unit','ml','g','100ml','100g','dose','unknown'),'Cơ sở hàm lượng chưa hỗ trợ')
 if unit in ('mg','g','mcg'):
  a*= {'mg':Decimal(1),'g':Decimal(1000),'mcg':Decimal('0.001')}[unit];unit='mg'
 return {'name':name,'chemical_form':chem,'amount':fixed(a),'unit':unit,'basis':basis}
def profile(d):
 a=d.get('ingredients');require(isinstance(a,list) and 1<=len(a)<=20,'Cần 1–20 thành phần')
 components=[component(v) for v in a]
 require(len({(v['name'],v['chemical_form']) for v in components})==len(components),'Thành phần trùng; kiểm lại nguồn')
 fields={k:norm(s(d,k,120)) for k in ('form','route','release')}
 require(fields['release'] in ('immediate','modified','delayed','extended','unknown'),'Loại giải phóng chưa hỗ trợ')
 ordered=sorted(components,key=canon)
 complete=all(x not in ('unknown','chưa xác minh','chua xac minh') for x in fields.values()) and all(v['chemical_form'] not in ('unknown','chưa xác minh','chua xac minh') and v['basis']!='unknown' for v in ordered)
 return {'ingredients':ordered,**fields,'complete':complete}
def drug_list(c):
 return [dict(r) for r in c.execute("""SELECT p.id,p.reg,p.name,p.snapshot,p.row_no,p.synthetic,p.actor,p.signature,p.created,COALESCE(r.state,'pending') AS review_state FROM drug_profiles15 p LEFT JOIN drug_reviews15 r ON r.profile=p.id ORDER BY p.id DESC LIMIT 250""")]
def drug_record(c,d,actor):
 snap=s(d,'snapshot',64);row_no=integer(d,'row_no')
 r=c.execute('SELECT a.*,s.synthetic FROM dav_raw a JOIN dav_snapshots s ON s.id=a.snapshot WHERE a.snapshot=? AND a.row_no=?',(snap,row_no)).fetchone()
 require(r and r['reg'],'Không tìm thấy dòng nguồn có GPLH')
 p=profile(d);payload={'structured':p,'evidence_note':s(d,'evidence_note',1000),'raw_digest':r['digest'],'reg':r['reg'],'source_state':r['state']}
 # Incomplete profiles never receive a match signature.
 sig=digest(p) if p['complete'] and r['state']=='valid' else ''
 h=digest(payload)
 old=c.execute('SELECT id FROM drug_profiles15 WHERE snapshot=? AND row_no=? AND profile_hash=?',(snap,row_no,h)).fetchone()
 if old:return {'id':old[0],'replay':True,'clinical_approved':False}
 id=c.execute('INSERT INTO drug_profiles15(snapshot,row_no,reg,name,synthetic,raw_digest,signature,payload,profile_hash,actor) VALUES(?,?,?,?,?,?,?,?,?,?)',(snap,row_no,r['reg'],r['name'],r['synthetic'],r['digest'],sig,canon(payload),h,actor)).lastrowid
 return {'id':id,'complete':p['complete'],'clinical_approved':False,'status':'pending'}
def drug_review(c,d,actor):
 id=integer(d,'id');state=s(d,'state');require(state in ('documented','rejected'),'Không phải phê duyệt lâm sàng')
 p=c.execute('SELECT * FROM drug_profiles15 WHERE id=?',(id,)).fetchone();require(p and p['actor']!=actor,'Phải có người đối soát khác')
 require(not c.execute('SELECT 1 FROM drug_reviews15 WHERE profile=?',(id,)).fetchone(),'Đã đối soát; tạo hồ sơ mới nếu cần')
 c.execute('INSERT INTO drug_reviews15(profile,actor,state,note) VALUES(?,?,?,?)',(id,actor,state,s(d,'note',1000)))
 return {'id':id,'state':state,'clinical_approved':False}
def drug_compare(c,d):
 p=c.execute('SELECT * FROM drug_profiles15 WHERE id=?',(integer(d,'id'),)).fetchone();require(p,'Không có hồ sơ')
 candidates=[]
 if p['signature']:
  candidates=[dict(r) for r in c.execute("""SELECT a.id,a.reg,a.name,a.snapshot,a.row_no,COALESCE(b.state,'pending') AS review_state,EXISTS(SELECT 1 FROM dav_events e WHERE e.reg=a.reg) AS lifecycle_event,EXISTS(SELECT 1 FROM restrictions t WHERE t.reg=a.reg AND t.state='hold') AS hold FROM drug_profiles15 a LEFT JOIN drug_reviews15 b ON b.profile=a.id WHERE a.signature=? AND a.synthetic=? AND a.id<>? AND a.reg<>? ORDER BY a.reg,a.id LIMIT 200""",(p['signature'],p['synthetic'],p['id'],p['reg']))]
 for x in candidates:x['status']='hold_for_review' if x['hold'] or x['lifecycle_event'] else 'evidence_only'
 raw=c.execute('SELECT reg,name,ingredient,strength,form,decision,state FROM dav_raw WHERE snapshot=? AND row_no=?',(p['snapshot'],p['row_no'])).fetchone()
 review=c.execute('SELECT state FROM drug_reviews15 WHERE profile=?',(p['id'],)).fetchone()
 return {'query_reg':p['reg'],'source_raw':dict(raw),'review_state':review[0] if review else 'pending','structured':json.loads(p['payload']),'candidates':candidates,'clinical_approved':False,'notice':'Chỉ trùng trường dữ liệu người nhập. Không kết luận tương đương hoặc thay thuốc; không xác nhận GPLH hiện hành.'}
MEAS={'temperature':('Cel',0,60),'pulse':('/min',0,400),'respiration':('/min',0,200),'spo2':('%',0,100),'systolic':('mm[Hg]',0,400),'diastolic':('mm[Hg]',0,400),'weight':('kg',0,500)}
def visit(c,d):
 v=integer(d,'visit');r=c.execute('SELECT * FROM visits WHERE id=?',(v,)).fetchone();require(r,'Không tìm thấy lượt khám');return r
def timestamp(v):
 require(isinstance(v,str),'Thiếu thời điểm')
 t=datetime.fromisoformat(v.replace('Z','+00:00'));require(t.tzinfo is not None and t.utcoffset() is not None,'Cần múi giờ')
 return t.astimezone(timezone.utc).isoformat()
def measurement(d):
 k=s(d,'code',40);require(k in MEAS,'Chưa hỗ trợ chỉ số');unit,lo,hi=MEAS[k]
 require(d.get('unit')==unit,'Sai đơn vị')
 status=s(d,'status');require(status in ('measured','not_measured','unknown'),'Sai trạng thái')
 x=d.get('value')
 if status=='measured':
  require(type(x) in (int,float) and math.isfinite(x) and lo<=x<=hi,'Sai định dạng hoặc ngoài giới hạn kiểm tra dữ liệu (không phải ngưỡng lâm sàng)')
 else:require(x is None,'Không đo thì không có giá trị')
 return {'code':k,'unit':unit,'status':status,'value':x,'method':s(d,'method',200)}
def event(c,d,actor,kind):
 v=visit(c,d);observed=timestamp(d.get('observed'))
 if kind=='measurement':p=measurement(d)
 elif kind=='allergy':
  status=s(d,'status');require(status in ('reported','none_reported','unknown'),'Sai trạng thái dị ứng')
  p={'status':status,'detail':s(d,'detail',500)}
 else:
  status=s(d,'status');require(status in ('reported_current','reported_stopped','unknown'),'Sai trạng thái dùng thuốc')
  p={'status':status,'detail':s(d,'detail',500)}
 id=c.execute('INSERT INTO clinical_events15(visit,kind,observed,payload,actor) VALUES(?,?,?,?,?)',(v['id'],kind,observed,canon(p),actor)).lastrowid
 return {'id':id,'demo':True}
def timeline(c,v):
 return [{**dict(x),'payload':json.loads(x['payload'])} for x in c.execute('SELECT * FROM clinical_events15 WHERE visit=? ORDER BY observed,id',(v,))]
def handover_list(c,v=None):
 sql="""SELECT h.id,h.visit,h.version,h.digest,h.actor,h.created,(SELECT state FROM handover_events15 e WHERE e.handover=h.id ORDER BY e.id DESC LIMIT 1) AS state FROM handovers15 h"""
 return [dict(x) for x in c.execute(sql+(' WHERE h.visit=?' if v is not None else '')+' ORDER BY h.id DESC LIMIT 250',(v,) if v is not None else ())]
def clinical_read(c,d):
 v=visit(c,d)
 h=handover_list(c,v['id'])
 return {'visit':dict(v),'events':timeline(c,v['id']),'handovers':h,'notice':'Hồ sơ DEMO; không kết luận sau khi đo.'}
def handover_draft(c,d,actor):
 v=visit(c,d);v_id=v['id'];destination=s(d,'destination',36);actor_ok(destination)
 prev=c.execute('SELECT id,version FROM handovers15 WHERE visit=? ORDER BY version DESC LIMIT 1',(v_id,)).fetchone()
 if prev:
  last=c.execute('SELECT state FROM handover_events15 WHERE handover=? ORDER BY id DESC LIMIT 1',(prev['id'],)).fetchone()
  require(last[0] in ('draft','reviewed'),'Đã gửi/nhận; tạo lượt khám mới cho bàn giao mới')
 version=1 if not prev else prev['version']+1
 p={'demo':True,'visit':dict(v),'version':version,'destination':destination,'sbar':{k:s(d,k,1500) for k in ('situation','background','assessment','recommendation')},'events':timeline(c,v_id),'notes':[dict(x) for x in c.execute('SELECT * FROM visit_notes WHERE visit=? ORDER BY id',(v_id,))]}
 h=digest(p);id=c.execute('INSERT INTO handovers15(visit,version,payload,digest,actor) VALUES(?,?,?,?,?)',(v_id,version,canon(p),h,actor)).lastrowid
 c.execute("INSERT INTO handover_events15(handover,state,actor,note) VALUES(?,'draft',?,'DEMO')",(id,actor))
 return {'id':id,'version':version,'digest':h,'state':'draft','notice':'Mô phỏng; không trì hoãn cấp cứu vì thủ tục.'}
def transition(c,d,actor,target):
 id=integer(d,'id');h=c.execute('SELECT * FROM handovers15 WHERE id=?',(id,)).fetchone();require(h,'Không có bàn giao')
 require(c.execute('SELECT max(version) FROM handovers15 WHERE visit=?',(h['visit'],)).fetchone()[0]==h['version'],'Phiên bản cũ, chỉ xem')
 require(digest(json.loads(h['payload']))==h['digest'],'Hash bàn giao không khớp')
 last=c.execute('SELECT state,actor FROM handover_events15 WHERE handover=? ORDER BY id DESC LIMIT 1',(id,)).fetchone()
 expected={'reviewed':'draft','simulated_sent':'reviewed','simulated_received':'simulated_sent'}[target]
 require(last['state']==expected,'Sai trình tự trạng thái')
 if target in ('reviewed','simulated_received'):require(actor!=last['actor'] and actor!=h['actor'],'Cần người độc lập ghi nhận')
 if target=='simulated_sent':require(actor==h['actor'],'Người lập thực hiện gửi mô phỏng')
 c.execute('INSERT INTO handover_events15(handover,state,actor,note) VALUES(?,?,?,?)',(id,target,actor,s(d,'note',1000)))
 return {'id':id,'state':target,'demo':True}
def verify(c):
 bad=[];n=0
 for h in c.execute('SELECT * FROM handovers15'):
  n+=1
  try:
   if digest(json.loads(h['payload']))!=h['digest']:bad.append(h['id'])
  except (ValueError,TypeError):bad.append(h['id'])
 return {'handover_count':n,'hash_mismatch':bad,'integrity':c.execute('PRAGMA integrity_check').fetchone()[0],'foreign_key_errors':[list(r) for r in c.execute('PRAGMA foreign_key_check')],'notice':'Kiểm tra nhất quán nội bộ, không chứng minh chống sửa DB bởi quản trị hệ điều hành.'}
def process(c,action,d,actor):
 actor_ok(actor)
 if action=='drug_record_v15':return drug_record(c,d,actor)
 if action=='drug_review_v15':return drug_review(c,d,actor)
 if action=='drug_compare_v15':return drug_compare(c,d)
 if action in ('measurement_v15','allergy_v15','medication_v15'):return event(c,d,actor,action.removesuffix('_v15'))
 if action=='clinical_read_v15':return clinical_read(c,d)
 if action=='handover_read_v15':
  h=c.execute('SELECT * FROM handovers15 WHERE id=?',(integer(d,'id'),)).fetchone();require(h,'Không có bàn giao');p=json.loads(h['payload']);require(digest(p)==h['digest'],'Hash không khớp');return {'document':p,'digest':h['digest'],'history':[dict(x) for x in c.execute('SELECT * FROM handover_events15 WHERE handover=? ORDER BY id',(h['id'],))],'demo':True}
 if action=='handover_draft_v15':return handover_draft(c,d,actor)
 if action.startswith('handover_'):return transition(c,d,actor,{'handover_review_v15':'reviewed','handover_send_v15':'simulated_sent','handover_receive_v15':'simulated_received'}[action])
 if action=='audit_verify_v15':return verify(c)
 raise ValueError('Hành động không hỗ trợ')
