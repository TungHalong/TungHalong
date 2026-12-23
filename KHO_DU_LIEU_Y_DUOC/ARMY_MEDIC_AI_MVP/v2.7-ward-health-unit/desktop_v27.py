"""V2.7 private, per-user desktop controller. No automatic import of V2.0 or patient records."""
import fcntl,hashlib,json,os,platform,re,shutil,sqlite3,stat,subprocess,sys,tempfile,threading,time
from contextlib import contextmanager
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT)) # -I ignores user PYTHONPATH, launch only from trusted bundle
from app import DB,serve
import backup_v23

VERSION='2.7'
CATALOG_EXPECT=(13337,13337,94,30,54)
def digest(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def private_dir(p):
 p=Path(p)
 if p.is_symlink():raise ValueError('Không sử dụng thư mục liên kết')
 p.mkdir(mode=0o700,parents=True,exist_ok=True)
 st=p.stat()
 if st.st_uid!=os.getuid() or not stat.S_ISDIR(st.st_mode):raise ValueError('Thư mục dữ liệu không hợp lệ')
 p.chmod(0o700)
 return p
def private_file(p):
 p=Path(p)
 if p.is_symlink() or (p.exists() and (not p.is_file() or p.stat().st_uid!=os.getuid())):raise ValueError('Tệp dữ liệu không hợp lệ')
 return p
@contextmanager
def lease(profile):
 lock=private_file(profile/'instance.lock')
 fd=os.open(lock,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600)
 try:
  try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB); acquired=True
  except BlockingIOError:acquired=False
  yield acquired
 finally:os.close(fd)
def atomic_json(p,obj):
 p=private_file(p)
 fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.state-')
 try:
  with os.fdopen(fd,'w') as f:json.dump(obj,f);f.flush();os.fsync(f.fileno())
  os.replace(tmp,p)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)
def counts(db):
 p23=db.get('PH23');p24=db.get('PH24');p25=db.get('PH25');p22=db.get('PH22');p10=db.get('PH10')
 return (p23['stats']['documentary_observations'],p24['total'],p25['total'],p22['stats']['company_observations'],len(p10['cards']))
def validate_seed(seed,expected_sha):
 if not re.fullmatch(r'[a-f0-9]{64}',expected_sha) or digest(seed)!=expected_sha:raise ValueError('Mã băm SQLite gốc không khớp')
 with sqlite3.connect(f'{Path(seed).resolve().as_uri()}?mode=ro',uri=True) as c:
  if c.execute('PRAGMA quick_check').fetchone()[0]!='ok':raise ValueError('SQLite gốc lỗi')
  for t in ('local_users','patients','visits','referrals','case_supply22','supply_history22','reports22','report_reviews22','books23','book_reviews23','period_closes23','episodes24','episode_visits24','episode_close24','followups24','followup_resolutions24','referral_events24','operations24','stock_counts24','stock_count_reviews24','ward_brand27','ward_tasks27'):
   if c.execute(f'SELECT count(*) FROM {t}').fetchone()[0]:raise ValueError('SQLite gốc chứa dữ liệu cá nhân hoặc tài khoản')
def prepare(profile,seed,expected_sha):
 target=private_file(profile/'demo.sqlite')
 if target.exists():
  target.chmod(0o600)
  return target,False
 validate_seed(seed,expected_sha)
 fd,tmp=tempfile.mkstemp(dir=profile,prefix='.seed-')
 try:
  with os.fdopen(fd,'wb') as f,open(seed,'rb') as src:shutil.copyfileobj(src,f);f.flush();os.fsync(f.fileno())
  if digest(tmp)!=expected_sha:raise ValueError('Bản sao SQLite không khớp')
  # Exclusive hard link: never replace an existing database, even during a race.
  os.link(tmp,target)
  return target,True
 finally:os.unlink(tmp)
def backup(profile,db):
 folder=private_dir(profile/'Backups')
 dst=folder/(time.strftime('%Y%m%d-%H%M%S')+'-'+os.urandom(4).hex()+'.sqlite')
 db.backup(str(dst));dst.chmod(0o600)
 return dst
def restore_demo(profile,src):
 # Restore only into a new directory, not live DB. Use operator-owned synthetic backups.
 source=private_file(Path(src))
 if not source.exists():raise ValueError('Không có bản sao lưu')
 with sqlite3.connect(f'{source.resolve().as_uri()}?mode=ro',uri=True) as c:
  if c.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Bản sao lưu lỗi')
  for t in ('local_users','patients','visits','national_dav_v19','national_additions_v20','national_additions_v25','national_additions_v26','ward_brand27','ward_tasks27'):
   c.execute(f'SELECT 1 FROM {t} LIMIT 1')
 out=private_dir(profile/'Restored')/('demo-'+os.urandom(6).hex()+'.sqlite')
 with sqlite3.connect(f'{source.resolve().as_uri()}?mode=ro',uri=True) as c,sqlite3.connect(out) as dst:c.backup(dst)
 out.chmod(0o600);return out
def local_url(s):
 if type(s)!=str or not re.fullmatch(r'http://127\.0\.0\.1:[0-9]{1,5}',s):raise ValueError('Địa chỉ cục bộ không hợp lệ')
 if not 1<=int(s.split(':')[-1])<=65535:raise ValueError('Cổng không hợp lệ')
 return s
def dialog(msg,code=None):
 # Never log setup secret or put it in a file/URL/argv; stdin is ephemeral.
 # Static text and token encoded as AppleScript string via JSON (no arbitrary input scripts).
 def quote(v):return json.dumps(v,ensure_ascii=False)
 if code is not None and not re.fullmatch(r'[A-Za-z0-9_-]{20,100}',code):raise ValueError('Mã không hợp lệ')
 if code is None:script='display dialog '+quote(msg)+' buttons {"OK"} default button "OK" with title "Quân y số V2.7 DEMO"'
 else:script='display dialog '+quote(msg)+' default answer '+quote(code)+' buttons {"OK"} default button "OK" with title "Khởi tạo DEMO — ARMY MEDIC AI"'
 subprocess.run(['/usr/bin/osascript','-'],input=script,text=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False,timeout=900)
def open_url(url):subprocess.run(['/usr/bin/open',local_url(url)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def run(profile,seed,sha,gui=True):
 profile=private_dir(profile);state=private_file(profile/'instance.json')
 with lease(profile) as acquired:
  if not acquired:
   # Wait for atomic publication of the current loopback endpoint (not a session or token).
   for _ in range(50):
    try:
     j=json.loads(state.read_text());url=local_url(j['url'])
     if j.get('version')!=VERSION or type(j.get('pid')) is not int or j['pid']<=0:raise ValueError('Không đúng phiên bản')
     os.kill(j['pid'],0) # stale state cannot reopen an exited PID
     if gui:open_url(url)
     return 'existing'
    except (OSError,ValueError,KeyError):time.sleep(.2)
   raise ValueError('Ứng dụng đang khởi tạo; hãy mở lại sau ít giây')
  if state.exists():state.unlink()
  path,fresh=prepare(profile,seed,sha)
  db=DB(str(path))
  if counts(db)!=CATALOG_EXPECT or len(db.get('PH34')['sources'])!=2:raise ValueError('Dữ liệu kho không khớp phiên bản')
  def ready(url,secret):
   atomic_json(state,{'url':local_url(url),'pid':os.getpid(),'version':VERSION})
   if gui:
    def ui():
     try:
      open_url(url)
      if secret:dialog('Chỉ dùng hồ sơ giả lập. Sao chép mã dưới đây, trở lại trang khởi tạo và tạo tài khoản DEMO-ADMIN. Mã chỉ có hiệu lực đến khi khởi tạo xong hoặc tắt ứng dụng.',secret)
     except Exception:pass
    threading.Thread(target=ui,daemon=True).start()
  # One backup at most per local calendar day on relaunch; retain until operator reviews.
  if not fresh:
   folder=private_dir(profile/'Backups23')
   if not list(folder.glob('AM23-'+time.strftime('%Y%m%d',time.gmtime())+'T*.json')):backup_v23.create(db,profile)
  def controls(action,data=None):
   if action in backup_v23.ACTIONS:return backup_v23.process(db,profile,action,data or {},'admin')
   if action!='backup':raise ValueError('Hành động không hợp lệ')
   return backup_v23.create(db,profile)['id']
  try:serve(db,0,False,on_ready=ready,desktop_controls=controls)
  finally:
   if state.exists():state.unlink()
 return 'stopped'
def main():
 if platform.system()!='Darwin' or platform.machine()!='arm64':raise SystemExit('Cần Mac Apple Silicon')
 os.umask(0o077)
 profile=Path.home()/'Library'/'Application Support'/'QUAN Y SO'/'V2.7'
 seed=ROOT.parent/'seed'/'seed.sqlite'
 sha=(ROOT.parent/'seed'/'seed.sha256').read_text().strip()
 try:run(profile,seed,sha)
 except Exception:
  dialog('Không thể khởi động. Kiểm tra dung lượng, quyền và bộ cài; không xóa dữ liệu cũ. Liên hệ quản trị viên.')
  raise SystemExit(1)
if __name__=='__main__':main()
