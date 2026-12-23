"""ARMY MEDIC V2.4 longitudinal care and warehouse engineering DEMO. No clinical recommendations, no real patients."""
import national_drugs_v25,drug_evidence_v25,skin_library_v25,quality_v25
import national_drugs_v26,drug_evidence_v26,skin_library_v26,quality_v26,ingredient_evidence_v26
import linkage_v22,reports_v22,books_v23,backup_v23,care_v24,warehouse_v24,ward_v27
import advanced,registry_v13,vision_v13,dav_v14,auth_v15,workflows_v15,model_gate_v15,military_drugs_v16,market_drugs_v17,national_drugs_v18,national_drugs_v19,drug_evidence_v19,national_drugs_v20,drug_evidence_v20,withdrawal_v20,company_v20,skin_review_v20
import argparse,csv,io,json,os,re,secrets,sqlite3,threading,unicodedata,webbrowser
from datetime import date
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
ROOT=Path(__file__).resolve().parent
FLAGS=['breathing','consciousness','shock','major_bleeding','rapid_deterioration']
def fold(x):
 return ''.join(c for c in unicodedata.normalize('NFD',str(x).lower().replace('đ','d')) if unicodedata.category(c)!='Mn').strip()
def require(ok,msg):
 if not ok: raise ValueError(msg)
def string(d,k,limit=500):
 v=d.get(k);require(isinstance(v,str) and 0<len(v.strip())<=limit,'Thiếu hoặc không hợp lệ: '+k);return v.strip()
def positive(d,k):
 v=d.get(k);require(type(v)==int and 0<v<=1000000,'Số lượng không hợp lệ');return v
def iso(s):
 require(isinstance(s,str),'Ngày không hợp lệ'); return date.fromisoformat(s).isoformat()
def demo(s):
 require(isinstance(s,str) and re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',s),'Chỉ mã DEMO, không nhập dữ liệu thật');return s
def signature(p):
 a=p['ingredients']; a=json.loads(a) if isinstance(a,str) else a
 if not a or any(not x.get('name') or not x.get('strength') for x in a):return None
 vals=[p[k] for k in ('form','route','release')]
 if any(not x or 'chua xac minh' in fold(x) for x in vals):return None
 return (tuple(sorted((fold(x['name']),fold(x['strength'])) for x in a)),*map(fold,vals))
def triage(flags):
 require(isinstance(flags,dict) and set(flags)==set(FLAGS) and all(x in ('yes','no','unknown') for x in flags.values()),'Cần chọn đủ có/không/chưa rõ')
 return 'urgent_review' if 'yes' in flags.values() else 'incomplete' if 'unknown' in flags.values() else 'clinical_review'
class DB:
 def __init__(self,path):
  self.path=path
  with self.connect() as c:
   c.executescript((ROOT/'schema.sql').read_text())
   j=json.loads((ROOT/'data/catalog_seed.json').read_text())
   for s in j['sources']+json.loads((ROOT/'data/research_sources.json').read_text()):
    c.execute('INSERT OR IGNORE INTO sources VALUES(?,?,?,?,?)',tuple(s.get(k,'') for k in ('id','title','url','version','status')))
   for r in j['items']:
    c.execute('INSERT OR IGNORE INTO knowledge VALUES(?,?,?,?,?,?,?,?,?)',tuple(r.get(k,'') for k in ('id','kind','title','category','aliases','summary','source_id','status'))+(json.dumps(r.get('details',{}),ensure_ascii=False),))
   for r in j['links']:
    c.execute('INSERT OR IGNORE INTO links VALUES(?,?,?,?,?)',tuple(r[k] for k in ('disease_id','symptom_id','source_id','relation','status')))
   for p in json.loads((ROOT/'data/products_observed.json').read_text()): self.product(c,p,seed=True)
   advanced.setup(self,c)
   registry_v13.setup(c)
   dav_v14.setup(c)
   auth_v15.setup(c)
   workflows_v15.setup(c)
   military_drugs_v16.setup(c)
   market_drugs_v17.setup(c)
   national_drugs_v18.setup(c)
   national_drugs_v19.setup(c)
   drug_evidence_v19.setup(c)
   national_drugs_v20.setup(c,inherited_ready=True)
   drug_evidence_v20.setup(c)
   national_drugs_v25.setup(c,inherited_ready=True)
   drug_evidence_v25.setup(c)
   national_drugs_v26.setup(c,inherited_ready=True)
   drug_evidence_v26.setup(c)
   ingredient_evidence_v26.setup(c)
   company_v20.setup(c)
   linkage_v22.setup(c)
   reports_v22.setup(c)
   books_v23.setup(c)
   care_v24.setup(c)
   warehouse_v24.setup(c)
   ward_v27.setup(c)
   for r in json.loads((ROOT/'data/reference_cards_v13.json').read_text())+json.loads((ROOT/'data/reference_cards_v14.json').read_text())+json.loads((ROOT/'data/reference_cards_v15.json').read_text())+json.loads((ROOT/'data/reference_cards_v20.json').read_text())+json.loads((ROOT/'data/reference_cards_v25.json').read_text())+json.loads((ROOT/'data/reference_cards_v26.json').read_text()):
    c.execute('INSERT OR IGNORE INTO ref_cards VALUES(?,?,?,?,?,?,?)',tuple(r[k] for k in ('id','title','source','version','overview','observations','review')))
 def connect(self):
  c=sqlite3.connect(self.path,timeout=10);c.row_factory=sqlite3.Row;c.create_function('fold',1,fold,deterministic=True);c.execute('PRAGMA foreign_keys=ON');return c
 def rows(self,c,sql,args=()):return [dict(x) for x in c.execute(sql,args)]
 def audit(self,c,a,e):c.execute('INSERT INTO audit(action,entity) VALUES(?,?)',(a,str(e)))
 def product(self,c,d,seed=False):
  reg=string(d,'reg',80); name=string(d,'name'); a=d.get('ingredients')
  require(isinstance(a,list) and 0<len(a)<=30,'Thành phần không hợp lệ')
  clean=[{'name':string(x,'name'), 'strength':string(x,'strength')} for x in a if isinstance(x,dict)]
  require(len(clean)==len(a) and len({fold(x['name']) for x in clean})==len(a),'Thành phần trùng/thiếu')
  url=string(d,'source_url',2000); u=urlsplit(url);require(u.scheme=='https' and u.hostname and (u.hostname=='dav.gov.vn' or u.hostname.endswith('.dav.gov.vn')),'Nguồn phải là DAV HTTPS')
  fields=[string(d,k) for k in ('form','route','release')]
  row=(reg,name,json.dumps(clean,ensure_ascii=False),*fields,url,str(d.get('decision',''))[:500],iso(d['expiry']) if d.get('expiry') else '', 'source_observed' if seed else 'pending')
  c.execute(('INSERT OR IGNORE' if seed else 'INSERT')+' INTO products(reg,name,ingredients,form,route,release,source_url,decision,expiry,source_status) VALUES(?,?,?,?,?,?,?,?,?,?)',row)
  if not seed:self.audit(c,'import_pending',reg)
 def search(self,c,q,kind='all'):
  rs=self.rows(c,'SELECT * FROM knowledge ORDER BY kind,title')
  query=fold(q);return [r for r in rs if (kind=='all' or r['kind']==kind) and query in fold(' '.join(str(r[k] or '') for k in ('title','aliases','category','summary')))][:200]
 def get(self,module,q='',role='admin'):
  with self.connect() as c:
   if module=='PH38':return ward_v27.brand(c)
   if module=='PH39':return ward_v27.day_view(c,role,q)
   if module=='PH33':return care_v24.overview(c,role,q)
   if module=='PH34':return warehouse_v24.overview(c,role,q)
   if module=='PH35':return care_v24.ref_overview(c,role,q)
   if module=='PH30':return books_v23.overview(c,role,q)
   if module=='PH31':
    if role!='admin':raise PermissionError('Chỉ quản trị viên')
    return books_v23.close_overview(c)
   if module=='PH32':
    if role!='admin':raise PermissionError('Chỉ quản trị viên')
    return {'backups':[],'desktop_controls':False,'notice':backup_v23.NOTICE}
   if module in ('PH27','PH28','PH29'):
    if module not in auth_v15.MODULES.get(role,set()):raise PermissionError('Không có quyền phân hệ')
    return linkage_v22.overview(c,role,q) if module=='PH27' else reports_v22.overview(c,role) if module=='PH28' else linkage_v22.supply_overview(c,role)
   if module=='PH23':return national_drugs_v26.overview(c,q)
   if module=='PH24':return drug_evidence_v26.page(c,q)
   if module=='PH36':return skin_library_v26.meta()
   if module=='PH37':return ingredient_evidence_v26.page(c,q)
   if module=='PH25':return withdrawal_v20.page(c,q)
   if module=='PH26':return skin_review_v20.meta()
   if module=='PH22':return company_v20.overview(c,q)
   if module=='PH21':return military_drugs_v16.overview(c,q)
   if module=='PH18':return {'profiles':workflows_v15.drug_list(c),'snapshots':dav_v14.coverage(c)['manifest_rows']}
   if module=='PH19':return {'visits':self.rows(c,'SELECT id,patient,created FROM visits ORDER BY id DESC LIMIT 250'),'handovers':workflows_v15.handover_list(c),'measurements':workflows_v15.MEAS}
   if module=='PH20':return {'users':auth_v15.users(c),'security_log':self.rows(c,'SELECT * FROM local_security_log ORDER BY id DESC LIMIT 250'),'verification':workflows_v15.verify(c)}
   if module=='PH17':return {**registry_v13.overview(c),**dav_v14.coverage(c)}
   if module=='PH16':return advanced.get(self,c,q)
   if module=='PH01':
    common=('knowledge','products');extra={'admin':('lots','patients','visits','referrals','supply_requests'),'medic':('patients','visits','referrals'),'pharmacy':('lots','supply_requests'),'reviewer':('patients','visits','referrals','lots')}
    ns=national_drugs_v26.stats(c)
    return {'counts':{t:c.execute('SELECT count(*) FROM '+t).fetchone()[0] for t in common+extra.get(role,())},'catalog_summary':{'documentary_observations':ns['documentary_observations'],'distinct_registration_ids':ns['distinct_registration_ids'],'reference_cards':c.execute('SELECT count(*) FROM ref_cards').fetchone()[0]},'recent':self.rows(c,'SELECT * FROM audit ORDER BY id DESC LIMIT 10') if role in ('admin','reviewer') else []}
   if module in ('PH02','PH03','PH06','PH12','PH15'):
    t={'PH02':'patients','PH03':'visits','PH06':'lots','PH12':'referrals','PH15':'audit'}[module];return self.rows(c,'SELECT * FROM '+t+' ORDER BY rowid DESC LIMIT 500')
   if module=='PH05':
    return {'products':self.rows(c,"SELECT * FROM products WHERE instr(fold(reg||' '||name||' '||ingredients),?)>0 OR ?='' ORDER BY name,reg LIMIT 500",(fold(q),fold(q))),'ingredients':self.search(c,q,'drug'),'military_dav':military_drugs_v16.overview(c,q,limit=20),'market_dav':company_v20.overview(c,q,limit=10),'national_dav':national_drugs_v26.overview(c,q,limit=10)}
   if module=='PH10':return {'items':self.search(c,q,'disease'),'sources':self.rows(c,'SELECT * FROM sources'),'cards':[r for r in self.rows(c,'SELECT * FROM ref_cards ORDER BY title') if fold(q) in fold(r['title']+' '+r['overview']+' '+r['observations'])]}
   if module in ('PH04','PH11'):return {'items':self.search(c,q,'all' if module=='PH04' else 'disease' if module=='PH10' else 'warning'),'sources':self.rows(c,'SELECT * FROM sources') if module!='PH04' else []}
   if module=='PH13':return self.rows(c,'SELECT substr(created,1,10) AS day,count(*) AS visits FROM visits GROUP BY day ORDER BY day DESC')
   if module=='PH14':return {'visits':self.rows(c,'SELECT id,patient,created FROM visits'),'referrals':self.rows(c,'SELECT id,visit,state,created FROM referrals'),'requests':self.rows(c,'SELECT * FROM supply_requests')}
   if module=='PH09':return {**vision_v13.model_status(),'quality_model_v25':quality_v25.model(),'quality_model_v26':quality_v26.model(),'quality_model':json.loads((ROOT/'data/quality_model_v14.json').read_text()),'model':'disabled','clinical_model_gate':model_gate_v15.gate_status(),'reason':'Không có mô hình được kiểm định; không phân loại ảnh.'}
   if module in ('PH07','PH08'):return self.rows(c,'SELECT reg,name,ingredients,form,route,release,review_status FROM products')
   raise ValueError('Phân hệ không hợp lệ')
 def post(self,action,d,actor='DEMO-LOCAL',role='admin'):
  with self.connect() as c:
   c.execute('BEGIN' if action in ('national_page_v19','drug_evidence_page_v19','drug_evidence_compare_v19','national_page_v20','drug_evidence_page_v20','drug_evidence_compare_v20','market_page_v20','withdrawal_page_v20','skin_review_v20','skin_library_v25','national_page_v25','drug_evidence_page_v25','drug_evidence_compare_v25','skin_library_v26','national_page_v26','drug_evidence_page_v26','drug_evidence_compare_v26','ingredient_page_v26') else 'BEGIN IMMEDIATE')
   if action in ward_v27.ACTIONS:return ward_v27.process(c,action,d,actor,role)
   if action in care_v24.ACTIONS:return care_v24.process(c,action,d,actor,role)
   if action in warehouse_v24.ACTIONS:return warehouse_v24.process(c,action,d,actor,role)
   if action in books_v23.ACTIONS:return books_v23.process(c,action,d,actor,role)
   if action in linkage_v22.ACTIONS:return linkage_v22.process(c,action,d,actor,role)
   if action in reports_v22.ACTIONS:return reports_v22.process(c,action,d,actor,role)
   if action in workflows_v15.ACTIONS:return workflows_v15.process(c,action,d,actor)
   if action=='user_create':return auth_v15.create(c,d.get('code'),d.get('role'),d.get('password'))
   if action=='user_disable':return auth_v15.disable(c,d.get('code'),actor)
   if action=='skin_library_v26':return skin_library_v26.review(c,d)
   if action=='national_page_v26':
    require(set(d)<= {'query','manufacturer','event','scope','year','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return national_drugs_v26.overview(c,q=d.get('query',''),**{k:v for k,v in d.items() if k!='query'})
   if action=='drug_evidence_page_v26':
    require(set(d)<= {'query','field','match','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return drug_evidence_v26.page(c,**d)
   if action=='drug_evidence_compare_v26':
    require(set(d)=={'left','right'},'Trường truy vấn không hợp lệ')
    return drug_evidence_v26.compare(c,**d)
   if action=='ingredient_page_v26':
    require(set(d)<= {'query','method','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return ingredient_evidence_v26.page(c,**d)
   if action=='skin_library_v25':return skin_library_v25.review(c,d)
   if action=='national_page_v25':
    require(set(d)<= {'query','manufacturer','event','scope','year','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return national_drugs_v25.overview(c,**d)
   if action=='drug_evidence_page_v25':
    require(set(d)<= {'query','field','match','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return drug_evidence_v25.page(c,**d)
   if action=='drug_evidence_compare_v25':
    require(set(d)=={'left','right'},'Trường đối chiếu không hợp lệ')
    return drug_evidence_v25.compare(c,**d)
   if action=='skin_review_v20':return skin_review_v20.review(d)
   if action=='withdrawal_page_v20':
    require(set(d)<= {'query','offset','limit'},'Trường tra cứu không hợp lệ')
    return withdrawal_v20.page(c,**d)
   if action=='drug_evidence_page_v20':
    require(set(d)<= {'query','field','match','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return drug_evidence_v20.page(c,**d)
   if action=='drug_evidence_compare_v20':
    require(set(d)=={'left','right'},'Trường đối chiếu không hợp lệ')
    return drug_evidence_v20.compare(c,**d)
   if action=='national_page_v20':
    require(set(d)<= {'query','manufacturer','event','scope','year','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return national_drugs_v20.overview(c,d.get('query',''),d.get('manufacturer',''),d.get('event','ALL'),d.get('scope','ALL'),d.get('year','ALL'),d.get('military_only',False),d.get('offset',0),d.get('limit',50))
   if action=='market_page_v20':
    require(set(d)<= {'query','manufacturer','event','offset','limit'},'Trường truy vấn không hợp lệ')
    return company_v20.overview(c,d.get('query',''),d.get('manufacturer',''),d.get('event','ALL'),d.get('offset',0),d.get('limit',50))
   if action=='drug_evidence_page_v19':
    require(set(d)<= {'query','field','match','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return drug_evidence_v19.page(c,**d)
   if action=='drug_evidence_compare_v19':
    require(set(d)=={'left','right'},'Trường đối chiếu không hợp lệ')
    return drug_evidence_v19.compare(c,**d)
   if action=='national_page_v19':
    require(set(d)<= {'query','manufacturer','event','scope','year','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return national_drugs_v19.overview(c,d.get('query',''),d.get('manufacturer',''),d.get('event','ALL'),d.get('scope','ALL'),d.get('year','ALL'),d.get('military_only',False),d.get('offset',0),d.get('limit',50))
   if action=='national_page_v18':
    require(set(d)<= {'query','manufacturer','event','scope','year','military_only','offset','limit'},'Trường truy vấn không hợp lệ')
    return national_drugs_v18.overview(c,d.get('query',''),d.get('manufacturer',''),d.get('event','ALL'),d.get('scope','ALL'),d.get('year','ALL'),d.get('military_only',False),d.get('offset',0),d.get('limit',50))
   if action=='market_page_v17':
    require(set(d)<= {'query','manufacturer','event','offset','limit'},'Trường truy vấn không hợp lệ')
    return market_drugs_v17.overview(c,d.get('query',''),d.get('manufacturer',''),d.get('event','ALL'),d.get('offset',0),d.get('limit',50))
   if action=='mil_drug_page_v16':return military_drugs_v16.overview(c,d.get('query',''),d.get('org','all'),d.get('offset',0),d.get('limit',50))
   if action=='dav_page':return registry_v13.page(c,d.get('query',''),d.get('offset',0),d.get('limit',50))
   if action=='dav_compare':return dav_v14.compare(c,d.get('left'),d.get('right'),d.get('limit',100),d.get('offset',0))
   if action=='dav_event':return registry_v13.event(c,d)
   if action in advanced.ACTIONS:return advanced.process(self,c,action,d)
   if action=='patient':
    code=demo(string(d,'code'));group=demo(string(d,'group_code'));c.execute('INSERT INTO patients VALUES(?,?,?,?)',(code,group,string(d,'allergies'),string(d,'history')));self.audit(c,action,code)
   elif action=='visit':
    code=demo(string(d,'patient')); f=d.get('flags');level=triage(f); v=c.execute('INSERT INTO visits(patient,symptoms,observations,flags) VALUES(?,?,?,?)',(code,string(d,'symptoms',2000),string(d,'observations',2000),json.dumps(f))).lastrowid;self.audit(c,action,v);return {'id':v,'level':level,'notice':'Không kết luận an toàn; cần nhân viên y tế đánh giá.'}
   elif action=='triage': return {'level':triage(d.get('flags')),'notice':'Không tự chẩn đoán. Có dấu hiệu nguy hiểm: báo ngay theo quy trình; không chờ AI.'}
   elif action=='retrieve':
    ids=d.get('symptom_ids',[]);require(isinstance(ids,list) and len(ids)<=60 and all(isinstance(i,str) for i in ids),'IDs không hợp lệ')
    if not ids:return {'items':[],'notice':'Chưa có dữ liệu'}
    return {'items':self.rows(c,'SELECT DISTINCT k.id,k.title,k.summary,l.source_id,l.status FROM links l JOIN knowledge k ON k.id=l.disease_id WHERE l.symptom_id IN ('+','.join('?'*len(ids))+')',ids),'notice':'Chỉ truy xuất tài liệu liên quan; không xếp xác suất hoặc chẩn đoán.'}
   elif action=='import_products':
    a=d.get('rows');require(isinstance(a,list) and 0<len(a)<=500,'Lô nhập 1–500 bản ghi');[self.product(c,x) for x in a];[advanced.baseline(c,x['reg']) for x in a];return {'imported':len(a),'status':'pending'}
   elif action=='lot':
    qty=positive(d,'qty');reg=string(d,'reg');v=c.execute('INSERT INTO lots(reg,lot,expiry,qty,unit) VALUES(?,?,?,?,?)',(reg,demo(string(d,'lot')),iso(d['expiry']),qty,string(d,'unit'))).lastrowid;c.execute('INSERT INTO movements(lot_id,delta,reason) VALUES(?,?,?)',(v,qty,'DEMO receipt'));self.audit(c,action,v)
   elif action=='adjust':
    v=positive(d,'id');delta=d.get('delta');require(type(delta)==int and 0<abs(delta)<=1000000,'Delta sai');r=c.execute('SELECT qty,expiry,(SELECT state FROM lot_controls WHERE lot_id=lots.id),(SELECT state FROM restrictions WHERE reg=lots.reg) FROM lots WHERE id=?',(v,)).fetchone();require(r and r[0]+delta>=0,'Không đủ tồn mô phỏng');require(delta>0 or (r[1]>care_v24.today().isoformat() and r[2]!='hold' and r[3]!='hold'),'Lô hết hạn hoặc cách ly');(warehouse_v24.guard(c,v) if delta<0 else None);c.execute('UPDATE lots SET qty=qty+? WHERE id=?',(delta,v));c.execute('INSERT INTO movements(lot_id,delta,reason) VALUES(?,?,?)',(v,delta,string(d,'reason')));self.audit(c,action,v)
   elif action=='compare':
    p=c.execute('SELECT * FROM products WHERE reg=?',(string(d,'reg'),)).fetchone();require(p,'Không có sản phẩm'); sig=signature(dict(p));rs=[r for r in self.rows(c,'SELECT * FROM products') if sig and signature(r)==sig];return {'candidates':rs,'notice':'Chỉ trùng trường dữ liệu; không xác nhận tương đương điều trị, không tự thay thế. Tất cả chờ duyệt.'}
   elif action=='duplicate':
    regs=d.get('regs');require(isinstance(regs,list) and 1<=len(regs)<=30 and all(isinstance(x,str) for x in regs),'Chọn sản phẩm');names={}
    for reg in regs:
     p=c.execute('SELECT ingredients FROM products WHERE reg=?',(reg,)).fetchone();require(p,'Không có sản phẩm')
     for a in json.loads(p[0]):names[fold(a['name'])]=names.get(fold(a['name']),0)+1
    return {'duplicate_ingredients':[k for k,v in names.items() if v>1],'interaction_status':'unknown','notice':'Không phát hiện trùng không đồng nghĩa an toàn; tương tác, dị ứng và liều chưa được kiểm chứng.'}
   elif action=='request':
    v=c.execute('INSERT INTO supply_requests(reg,qty,reason) VALUES(?,?,?)',(string(d,'reg'),positive(d,'qty'),string(d,'reason'))).lastrowid;self.audit(c,action,v)
   elif action=='referral':
    v=c.execute('INSERT INTO referrals(visit,destination,reason) VALUES(?,?,?)',(positive(d,'visit'),demo(string(d,'destination')),string(d,'reason'))).lastrowid;care_v24.ref_created(c,v,actor);self.audit(c,action,v);return {'id':v,'state':'draft','ok':True}
   elif action=='referral_state':
    v=positive(d,'id');r=care_v24.ref_advance(c,v,actor);self.audit(c,action,v);return {**r,'ok':True}
   else:raise ValueError('Hành động không hỗ trợ')
   return {'ok':True}
 def backup(self,path):
  require(not Path(path).exists(),'Không ghi đè backup');dst=sqlite3.connect(path)
  try:
   with self.connect() as src:src.backup(dst)
   require(dst.execute('PRAGMA integrity_check').fetchone()[0]=='ok','Backup lỗi')
  finally:dst.close()
def serve(db,port,open_browser,legacy=False,on_ready=None,desktop_controls=None):
 sessions=auth_v15.Sessions(db);token=secrets.token_urlsafe(32);host=f'127.0.0.1:{port}'
 if legacy and not sessions.needs_setup():raise ValueError('Không mở chế độ hồi quy không xác thực trên DB có tài khoản')
 def audit_access(actor,action,outcome):
  with db.connect() as c:auth_v15.log(c,actor,action,outcome)
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def send(self,code,data,kind='application/json; charset=utf-8'):
   b=data if isinstance(data,bytes) else json.dumps(data,ensure_ascii=False).encode();self.send_response(code);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');self.send_header('Permissions-Policy','camera=(self), microphone=(), geolocation=()');self.send_header('X-Frame-Options','DENY');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'");self.end_headers();self.wfile.write(b)
  def safe(self):return self.headers.get('Host')==host
  def who(self):
   t=self.headers.get('X-Token','')
   if legacy:return {'code':'DEMO-LOCAL','role':'admin'} if secrets.compare_digest(t,token) else None
   return sessions.verify(t)
  def do_GET(self):
   if not self.safe():return self.send(403,{'error':'Host không hợp lệ'})
   u=urlsplit(self.path)
   try:
    if u.path=='/api/session':
     if legacy:return self.send(200,{'token':token,'demo':True,'legacy':True,'code':'DEMO-LOCAL','role':'admin','modules':sorted(auth_v15.MODULES['admin']),'actions':sorted(auth_v15.ACTIONS['admin'])})
     return self.send(200,{'demo':True,'needs_setup':sessions.needs_setup(),'authentication_required':True,'desktop':bool(desktop_controls),'version':'2.7'})
    if u.path.startswith('/api/'):
     actor=self.who()
     if not actor:return self.send(401,{'error':'Cần đăng nhập'})
     module=u.path[5:]
     if module not in auth_v15.MODULES[actor['role']]:audit_access(actor['code'],module,'denied');return self.send(403,{'error':'Vai trò không có quyền'})
     q=parse_qs(u.query).get('q',[''])[0];require(len(q)<=500,'Truy vấn quá dài')
     result=db.get(module,q,actor['role'])
     if module=='PH32' and desktop_controls and actor['role']=='admin' and not legacy:
      result=desktop_controls('backup_list_v23',{});result['desktop_controls']=True
     if module=='PH20':result['desktop_controls']=bool(desktop_controls and actor['role']=='admin')
     if module=='PH01' and actor['role'] not in ('admin','reviewer'):result['recent']=[]
     return self.send(200,result)
    p=u.path.lstrip('/') or 'index.html';allowed=p in ('index.html','app.js','style.css','quality_v14.js','camera_v25.js','camera_v26.js') or p.startswith('ui/')
    f=(ROOT/p).resolve();require(allowed and f.is_relative_to(ROOT) and (not p.startswith('ui/') or f.is_relative_to(ROOT/'ui')) and f.is_file(),'Không tìm thấy')
    mime={'.html':'text/html; charset=utf-8','.js':'application/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.json':'application/json'}.get(f.suffix,'application/octet-stream')
    return self.send(200,f.read_bytes(),mime)
   except PermissionError as e:return self.send(403,{'error':str(e)})
   except ValueError as e:return self.send(400,{'error':str(e)})
  def do_POST(self):
   if not self.safe() or self.headers.get('Origin')!='http://'+host:return self.send(403,{'error':'Từ chối'})
   action=urlsplit(self.path).path.removeprefix('/api/')
   if legacy and not self.who():return self.send(403,{'error':'Từ chối'})
   try:
    n=int(self.headers.get('Content-Length','0'));require(0<n<=2_000_000,'Giới hạn dữ liệu')
    require(self.headers.get('Content-Type','').split(';')[0]=='application/json','Cần JSON')
    d=json.loads(self.rfile.read(n));require(isinstance(d,dict),'Cần JSON object')
    if not legacy and action=='setup':return self.send(200,sessions.initialize(d))
    if not legacy and action=='login':return self.send(200,sessions.login(d.get('code'),d.get('password')))
    actor=self.who()
    if not actor:return self.send(401,{'error':'Cần đăng nhập'})
    if action=='logout':
     if not legacy:sessions.logout(self.headers.get('X-Token',''));audit_access(actor['code'],'logout','ok')
     return self.send(200,{'ok':True})
    if action in backup_v23.ACTIONS:
     if not desktop_controls or legacy or actor['role']!='admin':return self.send(403,{'error':'Chỉ quản trị viên desktop'})
     result=desktop_controls(action,d);audit_access(actor['code'],action,'ok');return self.send(200,result)
    if action in ('desktop_backup_v21','desktop_stop_v21'):
     if not desktop_controls or legacy or actor['role']!='admin':return self.send(403,{'error':'Chỉ quản trị viên ứng dụng desktop'})
     require(not d,'Không nhận đường dẫn hoặc tham số')
     if action=='desktop_backup_v21':
      name=desktop_controls('backup')
      audit_access(actor['code'],action,'ok')
      return self.send(200,{'ok':True,'backup':name})
     audit_access(actor['code'],action,'ok')
     self.send(200,{'ok':True})
     threading.Thread(target=server.shutdown,daemon=True).start()
     return
    if action not in auth_v15.ACTIONS[actor['role']]:audit_access(actor['code'],action[:100],'denied');return self.send(403,{'error':'Vai trò không có quyền'})
    if legacy and action in ('user_create','user_disable'):return self.send(403,{'error':'Không quản trị tài khoản trong chế độ hồi quy'})
    # Attribution for old workflows is server-side; client actor is ignored.
    if action in ('review_revision','product_hold','visit_note'):d['actor']=actor['code']
    result=db.post(action,d,actor['code'],actor['role']);audit_access(actor['code'],action,'ok')
    return self.send(200,result)
   except PermissionError as e:return self.send(403,{'error':str(e)})
   except (ValueError,KeyError,TypeError,sqlite3.IntegrityError) as e:return self.send(400,{'error':str(e)})
   except Exception:return self.send(500,{'error':'Lỗi nội bộ'})
 server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
 host=f'127.0.0.1:{server.server_address[1]}'
 url='http://'+host
 try:
  if on_ready is not None:
   on_ready(url,sessions.setup_secret if not legacy and sessions.needs_setup() else None)
  else:
   print('DEMO ONLY '+url,flush=True)
   if not legacy and sessions.needs_setup():print('Mã khởi tạo một lần: '+sessions.setup_secret,flush=True)
   if open_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
  server.serve_forever()
 finally:server.server_close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--db',default=str(Path.home()/'.quan-y-so-v27-demo'/'demo.sqlite'));p.add_argument('--port',type=int,default=8899);p.add_argument('--no-browser',action='store_true');p.add_argument('--backup');p.add_argument('--legacy-demo',action='store_true',help='Only automated regression on empty synthetic database; never for normal use');a=p.parse_args();path=Path(a.db).expanduser();os.umask(0o077);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700);db=DB(str(path))
 if a.backup:db.backup(a.backup)
 else:serve(db,a.port,not a.no_browser,a.legacy_demo)
