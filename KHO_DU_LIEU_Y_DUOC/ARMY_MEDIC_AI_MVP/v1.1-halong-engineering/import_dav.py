"""Normalize explicitly mapped DAV export CSV to pending JSON; never infer missing components.
Required headers: reg,name,ingredients_json,form,route,release,source_url,decision,expiry.
Each ingredients_json is an array [{name,strength}]. Export to UTF-8 CSV using spreadsheet software.
"""
import argparse,csv,json
from pathlib import Path
from tempfile import TemporaryDirectory
from app import DB
def convert(src):
 with open(src,encoding='utf-8-sig',newline='') as f:
  rd=csv.DictReader(f); required={'reg','name','ingredients_json','form','route','release','source_url','decision','expiry'}
  if not required.issubset(set(rd.fieldnames or [])):raise ValueError('Cần ánh xạ đúng các cột, không đoán thành phần từ chuỗi tự do')
  with TemporaryDirectory() as tmp:
   db=DB(tmp+'/validate.sqlite')
   out=[];seen=set()
   for line,r in enumerate(rd,2):
    try:
     p={k:r[k] for k in required if k!='ingredients_json'};p['ingredients']=json.loads(r['ingredients_json'])
     if p['reg'] in seen:raise ValueError('Trùng số GPLH')
     with db.connect() as c:
      # Validate without persisting; seeded records may be present already.
      c.execute('SAVEPOINT validate');c.execute('DELETE FROM products WHERE reg=?',(p['reg'],))
      db.product(c,p);c.execute('ROLLBACK TO validate');c.execute('RELEASE validate')
     seen.add(p['reg']);out.append(p)
    except Exception as exc:raise ValueError(f'Dòng {line}: {exc}') from exc
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('csv');p.add_argument('output_dir');a=p.parse_args();rows=convert(a.csv)
 out=Path(a.output_dir);out.mkdir(exist_ok=False)
 for i in range(0,len(rows),500):
  (out/f'batch-{i//500+1:04}.json').write_text(json.dumps(rows[i:i+500],ensure_ascii=False,indent=2),encoding='utf8')
 print(f'{len(rows)} dòng đã kiểm tra cấu trúc. Chưa xác minh hiệu lực hoặc chuyên môn.')
