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
'135':('2026','135_QD_QLD%202026_signed.pdf',[g(60),g(2,years=3),r(30),r(6,years=3)]),
'645':('2025','645_QD_QLD%202025_signed.pdf',[r(90),r(14,years=3),r(3,years=None,end='2025-12-31')]),
'419':('2025','419_QD_QLD%202025_signed.pdf',[g(1),r(4)]),
'864':('2024','864_QD_QLD_2024_signed.pdf',[g(43),g(1,years=3)]),
'806':('2024','806_QD_QLD_2024_signed.pdf',[g(37),g(3,years=3),r(26),r(5,years=3)]),
'96':('2024','96_QD_QLD%202024_signed.pdf',[g(33,'DOMESTIC'),g(2,'DOMESTIC',3)]),
'407':('2024','407_QD_QLD%202024_signed.pdf',[r(155),r(19,years=3)]),
'340':('2024','340_QD_QLD%202024_signed.pdf',[g(103),g(8,years=3)]),
'593':('2024','593_QD_QLD%202024_signed.pdf',[g(138),g(4,years=3),r(152),r(22,years=3),r(1,years=None,end='2025-12-31')]),
'698':('2024','698_QD_QLD%202024_signed.pdf',[g(219),g(9,years=3),r(231),r(39,years=3)]),
'804':('2024','804_QD_QLD_2024_signed.pdf',[g(164),g(7,years=3)]),
'614':('2024','614_QD_QLD%202024_signed.pdf',[r(489,'DOMESTIC'),r(139,'DOMESTIC',3),r(35,'DOMESTIC',None,'2025-12-31')]),
'783':('2024','783_QD_QLD%202024_signed.pdf',[r(127,'DOMESTIC'),r(2),r(1,years=3)]),
'182':('2024','182_QD_QLD%202024_signed.pdf',[g(177,'DOMESTIC'),g(2,'DOMESTIC',3)]),
# 210 is excluded: indexed Markdown combines multiple products into single columns.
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
  seen=Counter(); rows=[];reg=man=None;regline=manline=0
  for i in range(start,stop):
   for segment in re.split(r'<br\s*/?>',lines[i],flags=re.I):
    line=clean(segment)
    m=re.match(r'^(\d+(?:\.\d+)*\.?)\s+Cơ sở (đăng ký|sản xuất)[^:]*:\s*(.+)$',line,re.I)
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
  print(d['document'],d['expected'],d['extracted'],Counter(q['reason'] for q in q))
 # Small chunks for auditable Git delivery.
 for k in range(0,len(allrows),135):
  (out/f'records_{k//135+1:02d}.json').write_text(json.dumps(allrows[k:k+135],ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (out/'coverage.json').write_text(json.dumps(dict(observed_on='2026-12-21',documents=docs,quarantine_count=sum(d['expected']-d['extracted'] for d in docs),quarantine_notice='Không sửa số hoặc suy diễn trường; 210/QĐ-QLD (2024), 193 dòng, không nhập do bảng trích gộp nhiều thuốc.',notice='Chứng cứ lịch sử, chưa xác minh hiệu lực hiện tại.'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 (out/'quarantine.json').write_text(json.dumps(qs,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
 print('TOTAL',len(allrows),sum(d['expected'] for d in docs),Counter(q['reason'] for q in qs))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
