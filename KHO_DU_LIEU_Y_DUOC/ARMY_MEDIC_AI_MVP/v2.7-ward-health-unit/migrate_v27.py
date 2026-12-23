"""Explicit local DEMO-only migration from a stopped V2.6 DB to a NEW V2.7 DB.
Never upload or edit the source. Run only with both apps stopped."""
import argparse,os,sqlite3,tempfile,hashlib
from pathlib import Path
from app import DB
from linkage_v22 import require
from desktop_v27 import counts,CATALOG_EXPECT
CHECK=('patients','visits','referrals','local_users','lots','movements','case_supply22','supply_history22','clinical_events15','handovers15','handover_events15','reports22','report_reviews22','books23','book_reviews23','period_closes23','audit','episodes24','episode_visits24','episode_close24','followups24','followup_resolutions24','referral_events24','operations24','stock_counts24','stock_count_reviews24','national_dav_v19','national_additions_v20','national_additions_v25','national_additions_v26','products','restrictions','lot_controls','visit_notes')
def snapshot_rows(c):
 # Compare cryptographic hash of all rows in old operational tables, not just counts.
 import json
 o={}
 for t in CHECK:
  h=hashlib.sha256();n=0
  for r in c.execute(f'SELECT * FROM {t} ORDER BY rowid'):
   h.update(json.dumps(tuple(r),ensure_ascii=False,separators=(',',':')).encode()+b'\n');n+=1
  o[t]={'rows':n,'sha256':h.hexdigest()}
 return o
def migrate(source,target):
 src=Path(source).expanduser();dst=Path(target).expanduser()
 require(src.is_file() and not src.is_symlink(),'Nguồn không hợp lệ')
 require(not dst.exists() and not dst.is_symlink(),'Đích đã tồn tại; không ghi đè')
 require(src.resolve()!=dst.resolve(),'Không ghi đè nguồn')
 require(not dst.parent.is_symlink(),'Thư mục đích không hợp lệ')
 dst.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 fd,tmp=tempfile.mkstemp(prefix='.migration27-',suffix='.sqlite',dir=dst.parent);os.close(fd);tmp=Path(tmp)
 try:
  with sqlite3.connect(src.resolve().as_uri()+'?mode=ro',uri=True) as old,sqlite3.connect(tmp) as copy:
   require(old.execute("SELECT 1 FROM sqlite_master WHERE name='national_additions_v26'").fetchone() is not None,'Không phải V2.6')
   require(old.execute("SELECT 1 FROM sqlite_master WHERE name='ward_brand27'").fetchone() is None,'Đã là V2.7')
   require(old.execute('PRAGMA integrity_check').fetchone()[0]=='ok' and not old.execute('PRAGMA foreign_key_check').fetchall(),'Nguồn không toàn vẹn')
   old.backup(copy)
   require(copy.execute("SELECT 1 FROM patients WHERE code='DEMO-001'").fetchone(),'Chỉ hồ sơ DEMO V2.6 đã khởi tạo')
   require(not copy.execute("SELECT 1 FROM patients WHERE code NOT LIKE 'DEMO-%'").fetchone(),'Không nhập dữ liệu thật')
   before=snapshot_rows(copy)
  db=DB(str(tmp))
  with db.connect() as c:
   require(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok' and not c.execute('PRAGMA foreign_key_check').fetchall(),'Đích lỗi')
   require(before==snapshot_rows(c),'Dữ liệu nghiệp vụ cũ thay đổi')
  require(counts(db)==CATALOG_EXPECT,'Kho dữ liệu kế thừa lệch')
  with sqlite3.connect(tmp) as c:c.execute('PRAGMA journal_mode=DELETE')
  with tmp.open('rb') as f:os.fsync(f.fileno())
  os.link(tmp,dst) # exclusive, no overwrite even if race.
  return {'migrated':True,'source_untouched':True,'target':str(dst),'preserved_tables':{t:x['rows'] for t,x in before.items()}}
 finally:tmp.unlink(missing_ok=True)
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source');p.add_argument('target');a=p.parse_args()
 import json
 print(json.dumps(migrate(a.source,a.target),ensure_ascii=False,indent=2))
