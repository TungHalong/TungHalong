"""Read-only, documentary field search and comparison. No therapeutic inference."""
import json,unicodedata,sqlite3
from collections import Counter
import national_drugs_v26 as n
import withdrawal_v20
FIELDS=('composition','trade_name','manufacturer','registrant','registration_id','previous_registration_id','dosage_form','packaging','standard','shelf_life_months')
SEARCH=('composition','trade_name','manufacturer','registrant','registration_id','previous_registration_id','dosage_form')
NOTICE='So khớp ký tự của tài liệu, không xác nhận cùng hoạt chất, hàm lượng, sinh khả dụng, đường dùng, tương đương điều trị, hiệu lực hoặc quyền cấp phát. Không tự tách muối/ester, phối hợp hay đổi đơn vị.'
def literal(s):return ' '.join(unicodedata.normalize('NFC',s).split())
def setup(c):
 c.execute('CREATE TABLE IF NOT EXISTS evidence_projection_v26 (id TEXT PRIMARY KEY, composition_key TEXT NOT NULL, '+','.join(k+'_search TEXT NOT NULL' for k in SEARCH)+')')
 c.execute('CREATE INDEX IF NOT EXISTS evidence_v26_composition ON evidence_projection_v26(composition_key)')
 rows=[]
 for row in c.execute('SELECT id,row_json,row_sha FROM national_dav_v26'):
  r=n.decode((row[1],row[2]));rows.append((row[0],literal(r['composition']),*(n.fold(r[k]) for k in SEARCH)))
 # Reconstruct solely from hash-checked source; no external writes accepted.
 c.execute('DELETE FROM evidence_projection_v26')
 c.executemany('INSERT INTO evidence_projection_v26 VALUES('+','.join('?' for _ in range(2+len(SEARCH)))+')',rows)
def stats(c):
 count=lambda sql:c.execute(sql).fetchone()[0]
 return {'rows':count('SELECT count(*) FROM evidence_projection_v26'),'distinct_composition_strings':count("SELECT count(DISTINCT composition_key) FROM evidence_projection_v26 WHERE composition_key<>''"),'repeated_composition_strings':count("SELECT count(*) FROM (SELECT composition_key FROM evidence_projection_v26 WHERE composition_key<>'' GROUP BY composition_key HAVING count(*)>1)"),'clinical_equivalence_verified':0}
def page(c,query='',field='composition',match='contains',military_only=False,offset=0,limit=30):
 n.req(type(query)==str and len(query)<=200 and type(field)==str and field in SEARCH and match in ('contains','exact_literal') and type(military_only)==bool,'Bộ lọc không hợp lệ')
 n.req(type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Phân trang không hợp lệ')
 n.req(match!='exact_literal' or field=='composition','So khớp nguyên văn chỉ dành cho thành phần')
 terms=[];args=[]
 if query.strip():
  if match=='exact_literal':terms.append('p.composition_key=?');args.append(literal(query))
  else:terms.append('instr(p.'+field+'_search,?)>0');args.append(n.fold(query))
 if military_only:terms.append('d.military_name_match=1')
 w=(' WHERE '+' AND '.join(terms)) if terms else ''
 join=' FROM evidence_projection_v26 p JOIN national_dav_v26 d ON d.id=p.id'
 total=c.execute('SELECT count(*)'+join+w,args).fetchone()[0]
 rows=[]
 for x in c.execute('SELECT d.row_json,d.row_sha,p.composition_key,(SELECT count(*) FROM evidence_projection_v26 k WHERE k.composition_key=p.composition_key)'+join+w+' ORDER BY d.trade_key,d.id LIMIT ? OFFSET ?',args+[limit,offset]):
  r=n.decode(x[:2]);r.update(withdrawal_number_mentions=withdrawal_v20.lookup(c,sorted({r['registration_id'],r['previous_registration_id']}-{''})),composition_literal_count=x[3] if x[2] else 0,military_name_match=n.is_military(r),current_status='NOT_VERIFIED',supply_status='NOT_VERIFIED');rows.append(r)
 return {'stats':stats(c),'total':total,'offset':offset,'limit':limit,'rows':rows,'notice':NOTICE,'clinical_gate':'REVIEW_REQUIRED'}
def compare(c,left,right):
 n.req(type(left)==str and type(right)==str and 1<=len(left)<=200 and 1<=len(right)<=200 and left!=right,'Hai mã chứng cứ khác nhau là bắt buộc')
 def get(i):
  x=c.execute('SELECT row_json,row_sha FROM national_dav_v26 WHERE id=?',(i,)).fetchone();n.req(x is not None,'Không tìm thấy mã chứng cứ');return n.decode(x)
 a,b=get(left),get(right)
 fields=[]
 for k in FIELDS:
  av,bv=a[k],b[k]
  fields.append({'field':k,'left':av,'right':bv,'text_match':'MISSING' if not av or not bv else 'SAME_TEXT' if literal(av)==literal(bv) else 'DIFFERENT_TEXT'})
 t=n.component(c,a['registration_id']);u=n.component(c,b['registration_id'])
 return {'left':a,'right':b,'fields':fields,'explicit_registration_link_observed': b['registration_id'] in t['aliases'] and a['registration_id']!=b['registration_id'],'same_registration_number':a['registration_id']==b['registration_id'],'left_trace':t,'right_trace':u,'clinical_gate':'REVIEW_REQUIRED','clinical_equivalence':'NOT_ESTABLISHED','notice':NOTICE}
