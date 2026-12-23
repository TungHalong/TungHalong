"""Local demo authentication/authorization, not a production security boundary.
No patient data; a user with OS access to SQLite remains trusted.
"""
import hashlib,hmac,secrets,time,threading,re
ROLES=('admin','medic','pharmacy','reviewer')
COMMON={'PH01','PH04','PH05','PH09','PH10','PH11','PH21','PH22','PH23','PH24','PH25','PH26'}
MODULES={'admin':{f'PH{i:02}' for i in range(1,27)},
 'medic':COMMON|{'PH02','PH03','PH12','PH13','PH19'},
 'pharmacy':COMMON|{'PH06','PH07','PH08','PH17','PH18'},
 'reviewer':COMMON|{'PH15','PH17','PH18','PH19','PH20'}}
READ={'retrieve','triage','dav_page','dav_compare','catalog_page','mil_drug_page_v16','market_page_v17','national_page_v18','national_page_v19','drug_evidence_page_v19','drug_evidence_compare_v19','national_page_v20','drug_evidence_page_v20','drug_evidence_compare_v20','market_page_v20','withdrawal_page_v20','skin_review_v20','compare','duplicate','drug_compare_v15','clinical_read_v15','handover_read_v15'}
ACT={'medic':{'patient','visit','visit_note','referral','referral_state','handover_summary','measurement_v15','allergy_v15','medication_v15','handover_draft_v15','handover_send_v15'},
 'pharmacy':{'import_products','stage_import','product_hold','lot_hold','lot','adjust','request','stock_plan','stock_adjust_once','reconcile','dav_event','drug_record_v15'},
 'reviewer':{'drug_review_v15','handover_review_v15','handover_receive_v15','audit_verify_v15'},
 'admin':set()}
ALL=READ|set.union(*ACT.values())|{'review_revision','user_create','user_disable','audit_verify_v15'}
# Read actions are constrained to domains; no clinical records for pharmacy.
ACTIONS={'admin':ALL,'medic':{'retrieve','triage','catalog_page','mil_drug_page_v16','market_page_v17','national_page_v18','national_page_v19','drug_evidence_page_v19','drug_evidence_compare_v19','national_page_v20','drug_evidence_page_v20','drug_evidence_compare_v20','market_page_v20','withdrawal_page_v20','skin_review_v20','clinical_read_v15','handover_read_v15'}|ACT['medic'],
 'pharmacy':{'retrieve','triage','catalog_page','mil_drug_page_v16','market_page_v17','national_page_v18','national_page_v19','drug_evidence_page_v19','drug_evidence_compare_v19','national_page_v20','drug_evidence_page_v20','drug_evidence_compare_v20','market_page_v20','withdrawal_page_v20','skin_review_v20','compare','duplicate','dav_page','dav_compare','drug_compare_v15'}|ACT['pharmacy'],
 'reviewer':READ|ACT['reviewer']}
# V2.5 read-only documentary and educational actions, available to existing knowledge roles.
for role in ROLES:
 MODULES[role].update({'PH36','PH37'})
 ACTIONS[role].update({'skin_library_v25','national_page_v25','drug_evidence_page_v25','drug_evidence_compare_v25','skin_library_v26','national_page_v26','drug_evidence_page_v26','drug_evidence_compare_v26','ingredient_page_v26'})
import linkage_v22, reports_v22
for r,mods in {'admin':{'PH27','PH28','PH29'},'medic':{'PH27','PH28','PH29'},'reviewer':{'PH27','PH28'},'pharmacy':{'PH28','PH29'}}.items():
 MODULES[r].update(mods)
 ACTIONS[r].update(linkage_v22.ROLE_ACTIONS[r]|reports_v22.ROLE_ACTIONS[r])
import books_v23, backup_v23
for r in ROLES:
 MODULES[r].add('PH30')
 ACTIONS[r].update(books_v23.ROLE_ACTIONS[r])
MODULES['admin'].update({'PH31','PH32'})
ACTIONS['admin'].update(backup_v23.ACTIONS)
import care_v24,warehouse_v24
for r in ROLES:
 ACTIONS[r].update(care_v24.ROLE_ACTIONS[r]|warehouse_v24.ROLE_ACTIONS[r])
 if r in ('admin','medic','reviewer'):MODULES[r].update({'PH33','PH35'})
 if r in ('admin','pharmacy','reviewer'):MODULES[r].add('PH34')
import ward_v27
for r in ROLES:
 MODULES[r].update({'PH38','PH39'})
 ACTIONS[r].update(ward_v27.ROLE_ACTIONS[r])
SCHEMA="""
CREATE TABLE IF NOT EXISTS local_users(code TEXT PRIMARY KEY,role TEXT NOT NULL CHECK(role IN ('admin','medic','pharmacy','reviewer')),salt TEXT NOT NULL,pwhash TEXT NOT NULL,active INTEGER NOT NULL CHECK(active IN (0,1)),created TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS local_security_log(id INTEGER PRIMARY KEY, actor TEXT NOT NULL, action TEXT NOT NULL, outcome TEXT NOT NULL, at TEXT DEFAULT CURRENT_TIMESTAMP);
"""
def require(x,m):
 if not x:raise ValueError(m)
def setup(c):c.executescript(SCHEMA)
def password_ok(p):return isinstance(p,str) and 12<=len(p)<=128 and len(p.encode())<=512
def code_ok(code):return isinstance(code,str) and re.fullmatch(r'DEMO-[A-Z0-9-]{1,30}',code)
def derive(p,salt):return hashlib.pbkdf2_hmac('sha256',p.encode(),bytes.fromhex(salt),600000).hex()
def create(c,code,role,password):
 require(code_ok(code) and role in ROLES and password_ok(password),'Mã DEMO, vai trò hoặc mật khẩu 12–128 ký tự không hợp lệ')
 salt=secrets.token_hex(16);c.execute('INSERT INTO local_users(code,role,salt,pwhash,active) VALUES(?,?,?,?,1)',(code,role,salt,derive(password,salt)))
 return {'code':code,'role':role}
def users(c):return [dict(r) for r in c.execute('SELECT code,role,active,created FROM local_users ORDER BY code')]
def log(c,actor,action,outcome):c.execute('INSERT INTO local_security_log(actor,action,outcome) VALUES(?,?,?)',(actor,action,outcome))
def disable(c,code,actor):
 require(code_ok(code) and code!=actor,'Không tự vô hiệu hóa tài khoản')
 r=c.execute('SELECT role,active FROM local_users WHERE code=?',(code,)).fetchone();require(r and r['active'],'Không có tài khoản đang hoạt động')
 if r['role']=='admin':require(c.execute("SELECT count(*) FROM local_users WHERE role='admin' AND active=1").fetchone()[0]>1,'Cần ít nhất một quản trị viên')
 c.execute('UPDATE local_users SET active=0 WHERE code=?',(code,));return {'disabled':code}
def bootstrap(c,code,pw):
 require(c.execute('SELECT count(*) FROM local_users').fetchone()[0]==0,'Tài khoản đã được khởi tạo')
 return create(c,code,'admin',pw)
class Sessions:
 def __init__(self,db,clock=time.monotonic,idle=900,lifetime=28800):
  self.db=db;self.clock=clock;self.idle=idle;self.lifetime=lifetime;self.entries={};self.lock=threading.RLock();self.failures=[];self.setup_secret=secrets.token_urlsafe(24)
 def needs_setup(self):
  with self.db.connect() as c:return not c.execute('SELECT 1 FROM local_users LIMIT 1').fetchone()
 def initialize(self,d):
  with self.lock:
   require(self.setup_secret and isinstance(d.get('setup'),str) and hmac.compare_digest(d['setup'],self.setup_secret),'Mã khởi tạo không hợp lệ')
   with self.db.connect() as c:
    c.execute('BEGIN IMMEDIATE');r=bootstrap(c,d.get('code'),d.get('password'));log(c,r['code'],'bootstrap','ok')
   self.setup_secret=None
   return r
 def login(self,code,pw):
  with self.lock:
   now=self.clock();self.failures=[t for t in self.failures if now-t<60]
   if len(self.failures)>=8:raise PermissionError('Thử lại sau 60 giây')
   if not code_ok(code) or not password_ok(pw):self.failures.append(now);raise PermissionError('Thông tin đăng nhập không hợp lệ')
   with self.db.connect() as c:
    r=c.execute('SELECT * FROM local_users WHERE code=?',(code,)).fetchone()
    actual=derive(pw,r['salt'] if r else '00'*16)
    if not r or not hmac.compare_digest(actual,r['pwhash']) or not r['active']:
     self.failures.append(now);log(c,code,'login','denied');c.commit();raise PermissionError('Thông tin đăng nhập không hợp lệ')
    log(c,code,'login','ok')
   self.failures.clear();self.prune()
   if len(self.entries)>=128:raise PermissionError('Quá nhiều phiên')
   token=secrets.token_urlsafe(32);self.entries[hashlib.sha256(token.encode()).hexdigest()]=(code,now,now)
   role=r['role'];return {'token':token,'code':code,'role':role,'modules':sorted(MODULES[role]),'actions':sorted(ACTIONS[role])}
 def prune(self):
  now=self.clock()
  for k,(_,start,last) in list(self.entries.items()):
   if now-start>=self.lifetime or now-last>=self.idle:self.entries.pop(k,None)
 def verify(self,token):
  if not isinstance(token,str) or len(token)>200:return None
  key=hashlib.sha256(token.encode()).hexdigest()
  with self.lock:
   self.prune();e=self.entries.get(key)
   if not e:return None
   with self.db.connect() as c:r=c.execute('SELECT code,role,active FROM local_users WHERE code=?',(e[0],)).fetchone()
   if not r or not r['active']:self.entries.pop(key,None);return None
   self.entries[key]=(e[0],e[1],self.clock());return {'code':r['code'],'role':r['role']}
 def logout(self,token):
  with self.lock:self.entries.pop(hashlib.sha256(token.encode()).hexdigest(),None)
