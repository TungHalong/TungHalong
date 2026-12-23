"""Read-only candidate extraction of literal ingredient-strength fields, explicitly not equivalence."""
import re,json,unicodedata
import national_drugs_v26 as n
NOTICE='Chỉ tách chuỗi đơn giản từ tài liệu để tra cứu. Không xác nhận hoạt chất chuẩn, muối/ester, dạng bào chế, hàm lượng dùng, tương đương, lưu hành hoặc chỉ định. Đối chiếu nguyên văn; dữ liệu phức tạp giữ nguyên.'
# Strict grammar: name letters and interior digits/space/hyphen (e.g. vitamin B6);
# simple strength without context, parentheses, equivalence, concentration denominators or scaling.
PART=re.compile(r'(?P<name>[^0-9\W][\w\- ]{1,119}?)\s+(?P<amount>\d{1,6}(?:[.,]\d{1,5})?)\s*(?P<unit>mg|g|mcg|µg|μg|IU|UI|%)',re.I|re.UNICODE)
def split(s):
 if type(s)!=str or not 1<=len(s)<=3000:return []
 text=' '.join(unicodedata.normalize('NFC',s).split())
 if any(x in text for x in ('(',')',':','/','+','=', '[',']','<','>')) or re.search(r'\b(?:mỗi|chứa|tương đương|dưới dạng|tính theo|vừa đủ|mL|ml|viên|gói|chai|ống|cao|chiết|dịch|hỗn hợp|bột|tinh dầu)\b',text,re.I):return []
 chunks=text.split(';')
 if len(chunks)>12:return []
 out=[]
 for c in chunks:
  m=PART.fullmatch(c.strip())
  if not m:return []
  name=m['name'].strip()
  if not name or name[0].isdigit() or '_' in name or n.fold(name) in ('vitamin','acid','natri','kali','calci'):return []
  out.append({'name_literal':name,'strength_literal':m['amount']+m['unit'],'segment_literal':c.strip()})
 return out if len({n.fold(x['name_literal']) for x in out})==len(out) else []
SCHEMA="""
CREATE TABLE IF NOT EXISTS ingredient_status_v26(id TEXT PRIMARY KEY,method TEXT NOT NULL CHECK(method IN ('SIMPLE_TEXT_CANDIDATE','MANUAL_REVIEW')),n INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS ingredient_candidate_v26(id TEXT NOT NULL,pos INTEGER NOT NULL,name_literal TEXT NOT NULL,name_key TEXT NOT NULL,strength_literal TEXT NOT NULL,segment_literal TEXT NOT NULL,PRIMARY KEY(id,pos));
CREATE INDEX IF NOT EXISTS ingredient_v26_name ON ingredient_candidate_v26(name_key,id);
"""
def setup(c):
 c.executescript(SCHEMA);status=[];parts=[]
 for row in c.execute('SELECT id,row_json,row_sha FROM national_dav_v26'):
  r=n.decode((row[1],row[2]));p=split(r['composition']);status.append((row[0],'SIMPLE_TEXT_CANDIDATE' if p else 'MANUAL_REVIEW',len(p)))
  parts.extend((row[0],j,x['name_literal'],n.fold(x['name_literal']),x['strength_literal'],x['segment_literal']) for j,x in enumerate(p,1))
 c.execute('DELETE FROM ingredient_candidate_v26');c.execute('DELETE FROM ingredient_status_v26');c.executemany('INSERT INTO ingredient_status_v26 VALUES(?,?,?)',status);c.executemany('INSERT INTO ingredient_candidate_v26 VALUES(?,?,?,?,?,?)',parts)
def stats(c):
 q=lambda sql:c.execute(sql).fetchone()[0]
 return {'rows':q('SELECT count(*) FROM ingredient_status_v26'),'simple_text_candidates':q("SELECT count(*) FROM ingredient_status_v26 WHERE method='SIMPLE_TEXT_CANDIDATE'"),'manual_review':q("SELECT count(*) FROM ingredient_status_v26 WHERE method='MANUAL_REVIEW'"),'component_candidates':q('SELECT count(*) FROM ingredient_candidate_v26'),'distinct_name_strings':q('SELECT count(DISTINCT name_key) FROM ingredient_candidate_v26'),'verified_components':0}
def page(c,query='',method='ALL',military_only=False,offset=0,limit=30):
 n.req(type(query)==str and len(query)<=160 and method in ('ALL','SIMPLE_TEXT_CANDIDATE','MANUAL_REVIEW') and type(military_only)==bool,'Sai bộ lọc')
 n.req(type(offset)==int and 0<=offset<=1000000 and type(limit)==int and 1<=limit<=100,'Sai phân trang')
 w=[];a=[]
 if query.strip():
  key=n.fold(query);w.append('(instr(d.search_text,?)>0 OR EXISTS(SELECT 1 FROM ingredient_candidate_v26 p WHERE p.id=s.id AND p.name_key=?))');a.extend([key,key])
 if method!='ALL':w.append('s.method=?');a.append(method)
 if military_only:w.append('d.military_name_match=1')
 wh=' WHERE '+' AND '.join(w) if w else ''
 j=' FROM ingredient_status_v26 s JOIN national_dav_v26 d ON d.id=s.id'
 total=c.execute('SELECT count(*)'+j+wh,a).fetchone()[0];rows=[]
 for x in c.execute('SELECT d.row_json,d.row_sha,s.method'+j+wh+' ORDER BY d.trade_key,d.id LIMIT ? OFFSET ?',a+[limit,offset]):
  r=n.decode(x[:2]);parts=[dict(zip(('name_literal','strength_literal','segment_literal'),p)) for p in c.execute('SELECT name_literal,strength_literal,segment_literal FROM ingredient_candidate_v26 WHERE id=? ORDER BY pos',(r['evidence_id'],))]
  rows.append({k:r[k] for k in ('evidence_id','registration_id','trade_name','composition','manufacturer','document','source_url','source_line_start')}|{'method':x[2],'parts':parts,'clinical_status':'NOT_VERIFIED'})
 return {'total':total,'rows':rows,'offset':offset,'limit':limit,'stats':stats(c),'notice':NOTICE,'coverage':[{'document':d['document'],'expected':d['expected'],'extracted':d['extracted'],'missing':d['expected']-d['extracted'],'source_url':d['source_url']} for d in n.coverage()['v26_addition']['documents']]}
