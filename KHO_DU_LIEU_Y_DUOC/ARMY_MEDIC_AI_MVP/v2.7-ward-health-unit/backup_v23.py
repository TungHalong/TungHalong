"""Local-only validated DEMO backup and non-destructive restore-copy.
Hash detects corruption; neither encryption nor protection from a privileged local attacker.
"""
import os,sqlite3,hashlib,json,re,tempfile,stat,secrets
from pathlib import Path
from datetime import datetime,timezone
import linkage_v22 as L
LIMIT=300_000_000
TABLES=('local_users','patients','visits','referrals','lots','movements','clinical_events15','handovers15','handover_events15','case_supply22','supply_history22','reports22','report_reviews22','books23','book_reviews23','period_closes23','national_dav_v19','national_additions_v20','national_additions_v25','national_additions_v26','episodes24','episode_visits24','episode_close24','followups24','followup_resolutions24','referral_events24','operations24','recall_batches24','stock_counts24','stock_count_reviews24','ward_brand27','ward_tasks27')
ACTIONS={'backup_create_v23','backup_list_v23','backup_verify_v23','backup_restore_copy_v23'}
NOTICE='Chỉ DEMO. Bản sao SQLite không mã hóa. Không tải GitHub; bản phục hồi riêng không thay cơ sở dữ liệu đang dùng.'
def require(x,msg):
 if not x:raise ValueError(msg)
def folder(p):
 p=Path(p);require(not p.is_symlink(),'Thư mục liên kết không hợp lệ');p.mkdir(mode=0o700,parents=True,exist_ok=True);st=p.stat()
 require(st.st_uid==os.getuid() and stat.S_ISDIR(st.st_mode),'Thư mục không hợp lệ');p.chmod(0o700);return p
def file(p):
 p=Path(p);require(not p.is_symlink() and p.is_file() and p.stat().st_uid==os.getuid() and p.stat().st_size<=LIMIT,'Tệp không hợp lệ hoặc quá lớn');return p
def name(d):
 n=d.get('id');require(type(n)==str and re.fullmatch(r'AM23-[0-9]{8}T[0-9]{6}Z-[a-f0-9]{16}',n),'Mã bản sao không hợp lệ');return n
def digest(p):
 with file(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def integrity(path):
 p=file(path)
 with sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as c:
  c.execute('PRAGMA trusted_schema=OFF');c.execute('PRAGMA query_only=ON')
  require(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','SQLite lỗi');require(not c.execute('PRAGMA foreign_key_check').fetchone(),'Lỗi khóa ngoại')
  real={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
  require(set(TABLES)<=real,'Thiếu bảng V2.3')
  require(not c.execute("SELECT 1 FROM patients WHERE code NOT LIKE 'DEMO-%' LIMIT 1").fetchone(),'Có hồ sơ ngoài DEMO')
  require(not c.execute("SELECT 1 FROM local_users WHERE code NOT LIKE 'DEMO-%' LIMIT 1").fetchone(),'Có tài khoản ngoài DEMO')
  return {t:c.execute(f'SELECT count(*) FROM {t}').fetchone()[0] for t in TABLES}
def verify(root,i):
 root=folder(root);name({'id':i});db=file(root/(i+'.sqlite'));mf=file(root/(i+'.json'))
 require(mf.stat().st_size<100_000,'Manifest quá lớn');m=json.loads(mf.read_text())
 require(type(m)==dict and set(m)=={'schema','id','created','bytes','sha256','counts','encryption'} and m['schema']=='AM23/BACKUP/1' and m['id']==i and m['encryption']=='none','Manifest không hợp lệ')
 require(db.stat().st_size==m['bytes'] and digest(db)==m['sha256'],'Bản sao không khớp SHA-256/kích thước');require(integrity(db)==m['counts'],'Số dòng không khớp');return m
def unique_id():return 'AM23-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+secrets.token_hex(8)
def write_json(p,d):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:
   json.dump(d,f,ensure_ascii=False,sort_keys=True);f.flush();os.fsync(f.fileno())
 except BaseException:p.unlink(missing_ok=True);raise
def create(db,profile):
 root=folder(Path(profile)/'Backups23');i=unique_id();dst=root/(i+'.sqlite');mf=root/(i+'.json')
 fd,tmp=tempfile.mkstemp(dir=root,prefix='.stage-',suffix='.sqlite');os.close(fd);tmp=Path(tmp);published=False;manifest_published=False
 try:
  # Consistent SQLite snapshot, no copy of live WAL file. Target is already private.
  with db.connect() as src,sqlite3.connect(tmp) as dest:src.backup(dest);dest.execute('PRAGMA journal_mode=DELETE')
  counts=integrity(tmp);m={'schema':'AM23/BACKUP/1','id':i,'created':datetime.now(timezone.utc).isoformat(timespec='seconds'),'bytes':tmp.stat().st_size,'sha256':digest(tmp),'counts':counts,'encryption':'none'}
  with tmp.open('rb') as f:os.fsync(f.fileno())
  os.link(tmp,dst);published=True;write_json(mf,m);manifest_published=True;return verify(root,i)
 except BaseException:
  if published:dst.unlink(missing_ok=True)
  if manifest_published:mf.unlink(missing_ok=True)
  raise
 finally:tmp.unlink(missing_ok=True)
def listing(profile):
 root=folder(Path(profile)/'Backups23');out=[]
 for p in sorted(root.glob('AM23-*.json'),reverse=True)[:200]:
  try:
   i=name({'id':p.stem});m=json.loads(file(p).read_text()) if p.stat().st_size<100_000 else {};out.append({'id':i,'bytes':m.get('bytes'),'created':m.get('created'),'sha256':m.get('sha256'),'state':'not_verified'})
  except (ValueError,OSError,TypeError):continue
 return {'backups':out,'notice':NOTICE}
def restore(profile,i):
 root=folder(Path(profile)/'Backups23');m=verify(root,i);src=file(root/(i+'.sqlite'));dstroot=folder(Path(profile)/'Restored23');fd,tmp=tempfile.mkstemp(dir=dstroot,prefix='.restore-',suffix='.sqlite');tmp=Path(tmp);dst=dstroot/(i+'-'+secrets.token_hex(4)+'.sqlite')
 try:
  with os.fdopen(fd,'wb') as out,src.open('rb') as f:
   while chunk:=f.read(1024*1024):out.write(chunk)
   out.flush();os.fsync(out.fileno())
  require(digest(tmp)==m['sha256'] and integrity(tmp)==m['counts'],'Bản phục hồi không khớp');os.link(tmp,dst)
  return {'id':i,'restored_file':dst.name,'sha256':m['sha256'],'counts':m['counts'],'live_replaced':False,'notice':NOTICE}
 finally:tmp.unlink(missing_ok=True)
def process(db,profile,action,d,role):
 if role!='admin':raise PermissionError('Chỉ quản trị viên')
 if action=='backup_create_v23':L.fields(d,set());return create(db,profile)
 if action=='backup_list_v23':L.fields(d,set());return listing(profile)
 L.fields(d,{'id'});i=name(d)
 if action=='backup_verify_v23':return {'verified':True,**verify(folder(Path(profile)/'Backups23'),i),'notice':NOTICE}
 if action=='backup_restore_copy_v23':return restore(profile,i)
 raise ValueError('Hành động không hỗ trợ')
