"""Company product observations are independent from DAV; never auto-link."""
import json
from pathlib import Path
from urllib.parse import urlsplit
import market_drugs_v17 as m
DATA=Path(__file__).parent/'data/national_v20/company_additions.json'
HOSTS={'DHG Pharma':'dhgpharma.com.vn','STELLA':'stellapharm.com','Bidiphar':'bidiphar.com','DOMESCO':'www.domesco.com'}
def inputs():return json.loads(DATA.read_text(encoding='utf-8'))
def validate(r):
 m.req(type(r)==dict and set(r)==set(m.COMPANY_FIELDS),'Sai cấu trúc')
 m.text_fields(r,m.COMPANY_FIELDS,('packaging','candidate_dav_registration'))
 u=urlsplit(r['source_url']);m.req(u.scheme=='https' and r['company'] in HOSTS and HOSTS[r['company']]==u.hostname and not u.username and not u.password and u.port is None,'Nguồn hãng không hợp lệ')
 m.req(r['link_status']=='COMPANY_ONLY' and r['candidate_dav_registration']=='' and r['observed_on']=='2026-12-21','Không được tự ghép nguồn hãng')
 return r
def setup(c):
 c.execute('CREATE TABLE IF NOT EXISTS company_additions_v20(id TEXT PRIMARY KEY,search_text TEXT NOT NULL,row_json TEXT NOT NULL,row_sha TEXT NOT NULL)')
 rows=inputs();seen=set()
 for r in rows:
  validate(r);i=r['id'];m.req(i not in seen,'Trùng mã');seen.add(i)
  old=c.execute('SELECT row_json,row_sha FROM company_additions_v20 WHERE id=?',(i,)).fetchone()
  if old:m.req(tuple(old)==(m.canonical(r),m.sha(r)),'Chứng cứ thay đổi')
  else:c.execute('INSERT INTO company_additions_v20 VALUES(?,?,?,?)',(i,m.fold(' '.join(r[k] for k in ('company','trade_name','composition','dosage_form'))),m.canonical(r),m.sha(r)))
 m.req(c.execute('SELECT count(*) FROM company_additions_v20').fetchone()[0]==len(rows),'Kho ngoài bản phát hành')
def extra(c,query=''):
 m.req(type(query)==str and len(query)<=200,'Sai từ khóa')
 terms=m.fold(query).split();w=' WHERE '+' AND '.join('instr(search_text,?)>0' for _ in terms) if terms else ''
 return [m.decode(x) for x in c.execute('SELECT row_json,row_sha FROM company_additions_v20'+w+' ORDER BY id',terms)]
def overview(c,query='',manufacturer='',event='ALL',offset=0,limit=50):
 j=m.overview(c,query,manufacturer,event,offset,limit);rows=extra(c,query)
 j['company_rows']+=rows;j['company_total']+=len(rows);j['stats']['company_observations']+=c.execute('SELECT count(*) FROM company_additions_v20').fetchone()[0]
 return j
