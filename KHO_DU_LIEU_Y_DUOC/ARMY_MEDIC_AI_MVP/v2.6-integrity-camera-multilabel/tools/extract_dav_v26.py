"""Reproduce factual row extraction from numbered text of public DAV decisions.
Input .txt per decision: one line per source locator, line 0 is header.
No guessing of merged cells, registration numbers, or manufacturing roles.
"""
import re,html,json,sys
from pathlib import Path
from collections import Counter
# Appendix count, event, validity years, explicit end date, scope, from Article 1.
def g(n,scope='FOREIGN',years=5):return (n,'GRANT',years,'',scope)
def r(n,scope='FOREIGN',years=5,end=''):return (n,'RENEWAL',years,end,scope)
DOCS={
'402':('2024','402_QD_QLD%202024_signed.pdf',[r(292,'DOMESTIC'),r(82,'DOMESTIC',3),r(20,'DOMESTIC',None,'2025-12-31')]),
'443':('2024','443_QD_QLD%202024_signed.pdf',[r(299,'DOMESTIC'),r(61,'DOMESTIC',3),r(27,'DOMESTIC',None,'2025-12-31')]),
'550':('2024','550_QD_QLD%202024_signed.pdf',[r(479,'DOMESTIC'),r(193,'DOMESTIC',3),r(28,'DOMESTIC',None,'2025-12-31')]),
'607':('2024','607_QD_QLD%202024_signed.pdf',[r(453,'DOMESTIC'),r(219,'DOMESTIC',3),r(58,'DOMESTIC',None,'2025-12-31')]),
}

REG=r'(?:[0-9]{12}|[A-ZĐ0-9]{1,15}-[A-ZĐ0-9]+-[0-9]{2})'
ROMAN=('I','II','III','IV','V')
def clean(s):
 return ' '.join(html.unescape(re.sub(r'<[^>]*>',' ',s.replace('<br>',' '))).replace('**','').strip().split())
def company(s):
 # Keep legal-name qualifiers in parentheses; remove separately labelled address.
 return re.split(r'\s*\(\s*Địa\s*chỉ\b',s,1,flags=re.I)[0].strip(' ;')
def parse(id,path):
 y,file,parts=DOCS[id];doc=f'{id}/QĐ-QLD ({y})';url='https://dav.gov.vn/upload_images/files/'+file
 lines=path.read_text(encoding='utf-8').splitlines()
 aps=[];allrows=[];quarantine=[]
 for j,(count,event,years,end,scope) in enumerate(parts):
  ap=ROMAN[j]; marks=[i for i,l in enumerate(lines) if clean(l)==f'Phụ lục {ap}']
  if len(marks)!=1:raise ValueError((id,ap,'appendix markers',marks))
  start=marks[0];stop=next((k for k in range(start+1,len(lines)) if re.fullmatch(r'Phụ lục [IVX]+',clean(lines[k]))),len(lines))
  seen=Counter(); rows=[];reg=man=None;regline=manline=0;last_stt=0;last_row_line=start
  for i in range(start,stop):
   for segment in re.split(r'<br\s*/?>',lines[i],flags=re.I):
    line=clean(segment)
    m=re.match(r'^(\d+(?:\.\s*\d+)*\.?)\s+Cơ sở (đăng ký|sản xuất)[^:]*:\s*(.+)$',line,re.I)
    if m:
     name=company(m[3]);role=m[2].lower()
     if role=='đăng ký':reg=name;regline=i;man=None;manline=0
     else:man=name;manline=i
   if not re.match(r'^<tr(?:\s[^>]*)?>',lines[i].strip()):continue
   k=i+1
   while k<stop and '</tr>' not in lines[k] and k-i<60:k+=1
   if k>=stop or k-i>=60:continue
   block='\n'.join(lines[i:k+1]);cells=[clean(x) for x in re.findall(r'<td(?:\s[^>]*)?>(.*?)</td>',block,re.S|re.I)]
   if not cells or not cells[0].isdigit():continue
   stt=int(cells[0]);seen[stt]+=1
   # When indexed PDF text omits rows, never carry a manufacturer from before the gap.
   if stt>last_stt+1 and not (regline>last_row_line and manline>=regline):reg=man=None;regline=manline=0
   last_stt=stt;last_row_line=i
   reason=None
   if not 1<=stt<=count:reason='OUT_OF_RANGE'
   elif len(cells)!=(8 if event=='GRANT' else 9):reason='CELL_COUNT'
   elif not reg or not man or not 0<regline<=manline<i:reason='MISSING_ROLE_CONTEXT'
   elif not all(cells[1:8]):reason='MISSING_FIELD'
   else:
    regmat=re.fullmatch(rf'({REG})(?:\s*\(\s*({REG})\s*\))?',cells[7])
    if not regmat:reason='REGISTRATION_FORMAT'
    else:
     rid,prev=regmat[1],regmat[2] or ''
     if rid==prev or (event=='GRANT' and prev) or (event=='RENEWAL' and not cells[8].isdigit()):reason='RENEWAL_FORMAT'
   if reason:
    quarantine.append({'document':doc,'appendix':ap,'stt':stt,'source_line_start':i,'source_line_end':k,'reason':reason,'registration_text':cells[7] if len(cells)>7 else ''});continue
   row=dict(document=doc,appendix=ap,stt=stt,trade_name=cells[1],composition=cells[2],dosage_form=cells[3],packaging=cells[4],standard=cells[5],shelf_life_months=cells[6],registration_id=rid,previous_registration_id=prev,registrant=reg,manufacturer=man,source_url=url,source_line_start=i,source_line_end=k,registrant_line=regline,manufacturer_line=manline,event=event,stated_validity_years=years,stated_valid_until=end,source_renewal_count=cells[8] if event=='RENEWAL' else '',scope=scope)
   rows.append(row)
  duplicates=sorted(k for k,v in seen.items() if v>1)
  if duplicates:
   for row in rows:
    if row['stt'] in duplicates:quarantine.append({'document':doc,'appendix':ap,'stt':row['stt'],'source_line_start':row['source_line_start'],'reason':'DUPLICATE_STT'})
   rows=[x for x in rows if x['stt'] not in duplicates]
  missing=sorted(set(range(1,count+1))-{x['stt'] for x in rows})
  for stt in missing:
   if not any(q['document']==doc and q['appendix']==ap and q['stt']==stt for q in quarantine):quarantine.append({'document':doc,'appendix':ap,'stt':stt,'reason':'NO_UNAMBIGUOUS_ROW'})
  aps.append(dict(appendix=ap,expected=count,extracted=len(rows),missing=missing,duplicate_stt=duplicates,out_of_range=sorted(k for k in seen if k<1 or k>count),event=event,stated_validity_years=years,stated_valid_until=end,scope=scope))
  allrows+=rows
 return allrows,dict(document=doc,source_url=url,source_total_lines=len(lines),appendices=aps,expected=sum(x[0] for x in parts),extracted=len(allrows),scope=parts[0][4] if len(set(x[4] for x in parts))==1 else 'MIXED'),quarantine
def main(inp,out):
 out.mkdir(exist_ok=False,parents=True);allrows=[];docs=[];qs=[]
 for id in DOCS:
  rs,d,q=parse(id,inp/(id+'.txt'));allrows+=rs;docs.append(d);qs+=q
  d.update(article_total_stated=d['expected'],appendix_total_stated=d['expected'],count_conflict=False)
  print(d['document'],d['expected'],d['extracted'],Counter(q['reason'] for q in q))
 # Small chunks for auditable Git delivery.
 for k in range(0,len(allrows),135):
  (out/f'records_{k//135+1:02d}.json').write_text(json.dumps(allrows[k:k+135],ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (out/'coverage.json').write_text(json.dumps(dict(observed_on='2026-12-22',documents=docs,quarantine_count=sum(d['expected']-d['extracted'] for d in docs),quarantine_notice='Không sửa số hoặc suy diễn trường. Đối chiếu số thứ tự từng phụ lục.',notice='Chứng cứ lịch sử, chưa xác minh hiệu lực hiện tại.'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (out/'quarantine.json').write_text(json.dumps(qs,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 print('TOTAL',len(allrows),sum(d['expected'] for d in docs),Counter(q['reason'] for q in qs))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
