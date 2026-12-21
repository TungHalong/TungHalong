"""Append-only DEMO episode, follow-up and referral history. No clinical determination."""
import re,json
from datetime import date,datetime,timedelta
import linkage_v22 as L
from linkage_v22 import require,rows,sha,canon,txt,num,fields
NOTICE='Hồ sơ DEMO. Đợt theo dõi và hoàn thành chỉ là trạng thái hành chính mô phỏng, không là chẩn đoán, khỏi bệnh hay chỉ định điều trị.'
READ={'episode_read_v24','referral_history_v24'}
WRITE={'episode_create_v24','episode_attach_v24','episode_close_v24','followup_create_v24','followup_resolve_v24','referral_advance_v24'}
ACTIONS=READ|WRITE
ROLE_ACTIONS={'admin':ACTIONS,'medic':ACTIONS,'reviewer':READ,'pharmacy':set()}
TABLES=('episodes24','episode_visits24','episode_close24','followups24','followup_resolutions24','referral_events24','operations24')
SCHEMA="""
CREATE TABLE IF NOT EXISTS episodes24(id INTEGER PRIMARY KEY,patient TEXT NOT NULL REFERENCES patients(code),initial_visit INTEGER NOT NULL UNIQUE REFERENCES visits(id),title TEXT NOT NULL,actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS episode_visits24(visit INTEGER PRIMARY KEY REFERENCES visits(id),episode INTEGER NOT NULL REFERENCES episodes24(id),actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS epvis24 ON episode_visits24(episode,visit);
CREATE TABLE IF NOT EXISTS episode_close24(episode INTEGER PRIMARY KEY REFERENCES episodes24(id),actor TEXT NOT NULL,note TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS followups24(id INTEGER PRIMARY KEY,episode INTEGER NOT NULL REFERENCES episodes24(id),due TEXT NOT NULL,visit_cutoff INTEGER NOT NULL,note TEXT NOT NULL,actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS fup24 ON followups24(episode,due);
CREATE TABLE IF NOT EXISTS followup_resolutions24(followup INTEGER PRIMARY KEY REFERENCES followups24(id),state TEXT NOT NULL CHECK(state IN('recorded','cancelled')),visit INTEGER UNIQUE REFERENCES episode_visits24(visit),note TEXT NOT NULL,actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,CHECK((state='recorded' AND visit IS NOT NULL) OR (state='cancelled' AND visit IS NULL)));
CREATE TABLE IF NOT EXISTS referral_events24(id INTEGER PRIMARY KEY,referral INTEGER NOT NULL REFERENCES referrals(id),state TEXT NOT NULL CHECK(state IN('draft','simulated_sent','simulated_received')),kind TEXT NOT NULL CHECK(kind IN('migration_baseline','created','transition')),actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(referral,state));
CREATE TABLE IF NOT EXISTS operations24(op_key TEXT PRIMARY KEY,request_hash TEXT NOT NULL,response TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
"""
def setup(c):
 c.executescript(SCHEMA)
 for t in TABLES:
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'append-only DEMO'); END")
 # Legacy status is retained as an observation at migration, never invent prior events/times.
 c.execute("""INSERT INTO referral_events24(referral,state,kind,actor)
 SELECT id,state,'migration_baseline','DEMO-MIGRATION' FROM referrals r WHERE NOT EXISTS(SELECT 1 FROM referral_events24 e WHERE e.referral=r.id)""")
def allowed(role,a):
 if a not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Không có quyền hồ sơ')
def actor_ok(a):require(isinstance(a,str) and re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',a),'Cần mã tác nhân DEMO')
def note(d,key='note',n=300):
 v=txt(d,key,n);require(v.startswith('DEMO'),'Chỉ văn bản DEMO');return v
def day(s):
 require(isinstance(s,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',s),'Ngày YYYY-MM-DD')
 return date.fromisoformat(s)
def today():return datetime.now(L.VN).date()
def bounded(c,q,args=(),limit=500):
 r=rows(c,q+' LIMIT ?',(*args,limit+1));require(len(r)<=limit,'Quá giới hạn, cần lọc hoặc chia hồ sơ');return r
def once(c,a,d,actor,fn):
 key=txt(d,'op_key',80);require(re.fullmatch(r'[A-Za-z0-9_-]{12,80}',key),'Mã thao tác không hợp lệ')
 h=sha([a,actor,d]);old=c.execute('SELECT request_hash,response FROM operations24 WHERE op_key=?',(key,)).fetchone()
 if old:
  require(old['request_hash']==h,'Mã thao tác đã dùng cho yêu cầu khác');return {**json.loads(old['response']),'replay':True}
 r=fn();c.execute('INSERT INTO operations24(op_key,request_hash,response) VALUES(?,?,?)',(key,h,canon(r)));return {**r,'replay':False}
def episode(c,i,open_only=False):
 e=c.execute('SELECT e.*,x.created AS closed,x.actor AS closed_by,x.note AS close_note FROM episodes24 e LEFT JOIN episode_close24 x ON x.episode=e.id WHERE e.id=?',(i,)).fetchone()
 require(e,'Không có đợt theo dõi');require(not open_only or e['closed'] is None,'Đợt đã chốt hành chính');return dict(e)
def attach(c,i,v,actor):
 e=episode(c,i,True);r=L.visit(c,v)
 require(e['patient']==r['patient'],'Lượt khác mã hồ sơ')
 require(not c.execute('SELECT 1 FROM episode_visits24 WHERE visit=?',(v,)).fetchone(),'Lượt đã thuộc một đợt')
 c.execute('INSERT INTO episode_visits24(visit,episode,actor) VALUES(?,?,?)',(v,i,actor))
def followups(c,i):
 a=bounded(c,"""SELECT f.*,r.state,r.visit AS resolution_visit,r.note AS resolution_note,r.created AS resolved
 FROM followups24 f LEFT JOIN followup_resolutions24 r ON r.followup=f.id WHERE f.episode=? ORDER BY f.due,f.id""",(i,))
 for r in a:r['status']=r['state'] or ('overdue' if day(r['due'])<today() else 'due_today' if day(r['due'])==today() else 'planned')
 return a
def read(c,i):
 e=episode(c,i)
 v=bounded(c,"SELECT v.id,v.patient,v.symptoms,v.observations,v.flags,v.created FROM episode_visits24 l JOIN visits v ON v.id=l.visit WHERE l.episode=? ORDER BY v.created,v.id",(i,))
 ev=bounded(c,"SELECT x.id,x.visit,x.kind,x.observed,x.payload,x.actor FROM clinical_events15 x JOIN episode_visits24 l ON l.visit=x.visit WHERE l.episode=? ORDER BY x.observed,x.id",(i,),1000)
 for x in ev:x['payload']=json.loads(x['payload'])
 refs=bounded(c,"SELECT r.* FROM referrals r JOIN episode_visits24 l ON l.visit=r.visit WHERE l.episode=? ORDER BY r.created,r.id",(i,))
 supplies=bounded(c,"SELECT s.id,s.visit,s.reg,s.qty,s.created,(SELECT state FROM supply_history22 WHERE request=s.id ORDER BY id DESC LIMIT 1) state FROM case_supply22 s JOIN episode_visits24 l ON l.visit=s.visit WHERE l.episode=? ORDER BY s.id",(i,))
 h=bounded(c,"SELECT h.id,h.visit,h.version,h.created,(SELECT state FROM handover_events15 WHERE handover=h.id ORDER BY id DESC LIMIT 1) state FROM handovers15 h JOIN episode_visits24 l ON l.visit=h.visit WHERE l.episode=? ORDER BY h.id",(i,))
 notes=bounded(c,"SELECT n.* FROM visit_notes n JOIN episode_visits24 l ON l.visit=n.visit WHERE l.episode=? ORDER BY n.id",(i,))
 return {'episode':e,'visits':v,'clinical_events':ev,'visit_notes':notes,'referrals':refs,'handovers':h,'supply':supplies,'followups':followups(c,i),'notice':NOTICE}
def overview(c,role,q=''):
 allowed(role,'episode_read_v24');require(not q or re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',q),'Lọc chính xác mã DEMO')
 a=bounded(c,"""SELECT e.*,x.created AS closed,(SELECT count(*) FROM episode_visits24 WHERE episode=e.id) visits,
 (SELECT count(*) FROM followups24 f WHERE f.episode=e.id AND NOT EXISTS(SELECT 1 FROM followup_resolutions24 r WHERE r.followup=f.id)) pending
 FROM episodes24 e LEFT JOIN episode_close24 x ON x.episode=e.id WHERE (?='' OR e.patient=?) ORDER BY e.id DESC""",(q,q),250)
 v=bounded(c,"SELECT v.id,v.patient,v.created FROM visits v WHERE (?='' OR v.patient=?) AND NOT EXISTS(SELECT 1 FROM episode_visits24 l WHERE l.visit=v.id) ORDER BY v.id DESC",(q,q),500)
 return {'episodes':a,'unassigned_visits':v,'query':q,'today':str(today()),'notice':NOTICE}
def ref_created(c,i,actor):
 actor_ok(actor);c.execute("INSERT INTO referral_events24(referral,state,kind,actor) VALUES(?,'draft','created',?)",(i,actor))
def ref_advance(c,i,actor,expected=None):
 actor_ok(actor)
 r=c.execute('SELECT state FROM referrals WHERE id=?',(i,)).fetchone();require(r and r[0] in ('draft','simulated_sent'),'Không thể chuyển trạng thái')
 old=r[0];require(expected is None or expected==old,'Trạng thái vừa thay đổi; tải lại')
 last=c.execute('SELECT state FROM referral_events24 WHERE referral=? ORDER BY id DESC LIMIT 1',(i,)).fetchone()
 require(last and last[0]==old,'Thiếu lịch sử hoặc lệch trạng thái; cần đối soát')
 state='simulated_sent' if old=='draft' else 'simulated_received'
 require(c.execute('UPDATE referrals SET state=? WHERE id=? AND state=?',(state,i,old)).rowcount==1,'Trạng thái vừa đổi')
 c.execute("INSERT INTO referral_events24(referral,state,kind,actor) VALUES(?,?,'transition',?)",(i,state,actor));return {'id':i,'state':state}
def ref_history(c,i):
 r=c.execute('SELECT * FROM referrals WHERE id=?',(i,)).fetchone();require(r,'Không có phiếu')
 ev=rows(c,'SELECT * FROM referral_events24 WHERE referral=? ORDER BY id',(i,))
 return {'referral':dict(r),'events':ev,'consistent':bool(ev and ev[-1]['state']==r['state']),'prior_history_unknown':not ev or ev[0]['kind']=='migration_baseline','notice':'Mốc migration chỉ ghi trạng thái tại nâng cấp. Không suy diễn ngày gửi, nhận trước mốc. Chỉ DEMO, không truyền phiếu ra ngoài.'}
def ref_overview(c,role,q=''):
 allowed(role,'referral_history_v24');require(not q or re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',q),'Lọc mã DEMO')
 a=bounded(c,"""SELECT r.id,r.visit,v.patient,r.destination,r.state,r.created,(SELECT count(*) FROM referral_events24 WHERE referral=r.id) event_count
 FROM referrals r JOIN visits v ON v.id=r.visit WHERE (?='' OR v.patient=?) ORDER BY r.id DESC""",(q,q),500)
 return {'referrals':a,'query':q,'notice':'Theo dõi lịch sử phiếu mô phỏng. Không chuyển người bệnh thật.'}
def process(c,a,d,actor,role):
 allowed(role,a);actor_ok(actor)
 if a=='episode_read_v24':fields(d,{'id'});return read(c,num(d,'id'))
 if a=='referral_history_v24':fields(d,{'id'});return ref_history(c,num(d,'id'))
 def run():
  if a=='episode_create_v24':
   fields(d,{'op_key','visit','title'});v=num(d,'visit');r=L.visit(c,v)
   require(not c.execute('SELECT 1 FROM episode_visits24 WHERE visit=?',(v,)).fetchone(),'Lượt đã thuộc đợt')
   i=c.execute('INSERT INTO episodes24(patient,initial_visit,title,actor) VALUES(?,?,?,?)',(r['patient'],v,note(d,'title',120),actor)).lastrowid;attach(c,i,v,actor);return {'id':i}
  if a=='episode_attach_v24':
   fields(d,{'op_key','id','visit'});i=num(d,'id');attach(c,i,num(d,'visit'),actor);return {'id':i}
  if a=='episode_close_v24':
   fields(d,{'op_key','id','note'});i=num(d,'id');episode(c,i,True);require(all(x['state'] for x in followups(c,i)),'Còn lịch theo dõi chưa xử lý')
   c.execute('INSERT INTO episode_close24(episode,actor,note) VALUES(?,?,?)',(i,actor,note(d)));return {'id':i,'state':'administratively_closed'}
  if a=='followup_create_v24':
   fields(d,{'op_key','id','due','note'});i=num(d,'id');episode(c,i,True);dt=day(d['due']);require(today()<=dt<=today()+timedelta(days=366),'Ngày lịch phải trong 366 ngày tới')
   f=c.execute('INSERT INTO followups24(episode,due,visit_cutoff,note,actor) VALUES(?,?,?,?,?)',(i,str(dt),c.execute("SELECT COALESCE(max(id),0) FROM visits").fetchone()[0],note(d),actor)).lastrowid;return {'id':i,'followup':f}
  if a=='followup_resolve_v24':
   fields(d,{'op_key','followup','state','visit','note'});f=num(d,'followup');r=c.execute('SELECT * FROM followups24 WHERE id=?',(f,)).fetchone();require(r,'Không có lịch');episode(c,r['episode'],True)
   require(not c.execute('SELECT 1 FROM followup_resolutions24 WHERE followup=?',(f,)).fetchone(),'Lịch đã xử lý')
   st=d['state'];v=d['visit'];require(st in ('recorded','cancelled'),'Trạng thái sai')
   if st=='recorded':
    v=num(d,'visit');linked=c.execute('SELECT l.episode,v.created,l.created AS linked FROM episode_visits24 l JOIN visits v ON v.id=l.visit WHERE l.visit=?',(v,)).fetchone()
    require(linked and linked['episode']==r['episode'],'Cần lượt tái khám cùng đợt')
    require(v>r['visit_cutoff'] and linked['created']>=r['created'],'Lượt khám có trước khi lập lịch');require(not c.execute('SELECT 1 FROM followup_resolutions24 WHERE visit=?',(v,)).fetchone(),'Lượt đã dùng giải quyết lịch')
    require(v!=episode(c,r['episode'])['initial_visit'],'Không dùng lượt mở đợt làm tái khám')
   else:require(v is None,'Hủy lịch không gắn lượt')
   c.execute('INSERT INTO followup_resolutions24(followup,state,visit,note,actor) VALUES(?,?,?,?,?)',(f,st,v,note(d),actor));return {'id':r['episode'],'followup':f,'state':st}
  if a=='referral_advance_v24':
   fields(d,{'op_key','id','expected'});require(d['expected'] in ('draft','simulated_sent'),'Trạng thái nguồn sai');return ref_advance(c,num(d,'id'),actor,d['expected'])
  raise ValueError('Không hỗ trợ')
 return once(c,a,d,actor,run)
