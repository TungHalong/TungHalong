"""Read-only exact token observation from two public withdrawal appendices.
An observation is not a judgment that a product or lot cannot be used."""
import json,re
from pathlib import Path
import market_drugs_v17 as m
DATA=Path(__file__).parent/'data/national_v20/withdrawal_mentions.json'
REG=re.compile(r'(?:[0-9]{12}|[A-ZĐ0-9]{1,15}-[A-ZĐ0-9]+-[0-9]{2})')
DOCS={'192/QĐ-QLD (2026)':(83,402),'287/QĐ-QLD (2026)':(57,243)}
NOTICE='Chỉ ghi nhận số đăng ký xuất hiện trong văn bản phụ lục thu hồi; không xác nhận thuốc, lô, thời điểm hiệu lực hay tình trạng hiện tại. Không thấy trong kho không có nghĩa an toàn. Mở văn bản gốc, đọc Điều 2 và đối soát dược sĩ.'
def inputs():return json.loads(DATA.read_text(encoding='utf-8'))
def validate(r):
 m.req(type(r)==dict and set(r)=={'document','registration_number','source_url','source_lines','evidence_type','observed_on'},'Sai cấu trúc chứng cứ')
 doc=r['document'];m.req(doc in DOCS and r['source_url']=='https://dav.gov.vn/upload_images/files/'+doc.split('/')[0]+'_QD_QLD%202026_signed.pdf','Nguồn không khớp')
 m.req(type(r['registration_number'])==str and REG.fullmatch(r['registration_number']),'Số không hợp lệ')
 loc=r['source_lines'];lo,hi=DOCS[doc];m.req(type(loc)==list and loc and all(type(i)==int and lo<=i<=hi for i in loc) and loc==sorted(set(loc)),'Vị trí sai')
 m.req(r['evidence_type']=='WITHDRAWAL_APPENDIX_NUMBER_MENTION' and r['observed_on']=='2026-12-21','Loại quan sát sai')
 return r
def setup(c):
 c.execute('CREATE TABLE IF NOT EXISTS withdrawal_mentions_v20 (document TEXT,registration_number TEXT,row_json TEXT NOT NULL,row_sha TEXT NOT NULL,PRIMARY KEY(document,registration_number))')
 c.execute('CREATE INDEX IF NOT EXISTS wd_v20_reg ON withdrawal_mentions_v20(registration_number)')
 rows=inputs()['rows'];seen=set()
 for r in rows:
  validate(r);k=(r['document'],r['registration_number']);m.req(k not in seen,'Trùng dòng');seen.add(k)
  x=c.execute('SELECT row_json,row_sha FROM withdrawal_mentions_v20 WHERE document=? AND registration_number=?',k).fetchone()
  if x:m.req(tuple(x)==(m.canonical(r),m.sha(r)),'Chứng cứ thay đổi')
  else:c.execute('INSERT INTO withdrawal_mentions_v20 VALUES(?,?,?,?)',(*k,m.canonical(r),m.sha(r)))
 m.req(c.execute('SELECT count(*) FROM withdrawal_mentions_v20').fetchone()[0]==len(rows),'Kho không đúng bản phát hành')
def lookup(c,aliases):
 m.req(type(aliases)==list and len(aliases)<=64 and all(type(a)==str and REG.fullmatch(a) for a in aliases),'Số tra cứu không hợp lệ')
 if not aliases:return []
 p=','.join('?'*len(aliases))
 return [m.decode(x) for x in c.execute('SELECT row_json,row_sha FROM withdrawal_mentions_v20 WHERE registration_number IN ('+p+') ORDER BY document,registration_number',aliases)]
def page(c,query='',offset=0,limit=50):
 m.req(type(query)==str and len(query)<=80 and type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Sai bộ lọc')
 q=query.strip().upper()
 if q:m.req(REG.fullmatch(q),'Nhập chính xác số đăng ký đầy đủ, không tìm mờ')
 w=' WHERE registration_number=?' if q else '';args=[q] if q else []
 total=c.execute('SELECT count(*) FROM withdrawal_mentions_v20'+w,args).fetchone()[0]
 rows=[m.decode(x) for x in c.execute('SELECT row_json,row_sha FROM withdrawal_mentions_v20'+w+' ORDER BY document,registration_number LIMIT ? OFFSET ?',args+[limit,offset])]
 return {'total':total,'rows':rows,'offset':offset,'limit':limit,'documents':inputs()['documents'],'notice':NOTICE,'decision_gate':'REVIEW_REQUIRED','current_status':'NOT_VERIFIED'}
