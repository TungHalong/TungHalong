"""Extract exact number mentions only in public withdrawal appendices.
No inferred row association, no product data or determination of validity."""
import re,json,sys
from pathlib import Path
SPECS={'192':(83,403,54),'287':(57,244,24)}
# Boundaries explicitly reject glued page digits, truncated registrations and substrings.
# Old numbers may be preceded by a greater-than symbol or punctuation; do not normalize.
REG=re.compile(r'(?<![\w-])(?:[0-9]{12}|[A-ZĐ0-9]{1,15}-[A-ZĐ0-9]+-[0-9]{2})(?![\w-])')
def extract(folder):
 docs=[];rows=[]
 for num,(start,stop,expected) in SPECS.items():
  lines=(Path(folder)/(num+'.txt')).read_text().splitlines()
  if len(lines)!=stop:raise ValueError('source line count')
  doc=f'{num}/QĐ-QLD (2026)';url=f'https://dav.gov.vn/upload_images/files/{num}_QD_QLD%202026_signed.pdf'
  found={}
  for i in range(start,stop):
   # A token in the indexed appendix is a documentary mention only.
   for m in REG.finditer(lines[i]):
    found.setdefault(m.group(),set()).add(i)
  for reg,loc in sorted(found.items()):
   rows.append({'document':doc,'registration_number':reg,'source_url':url,'source_lines':sorted(loc),'evidence_type':'WITHDRAWAL_APPENDIX_NUMBER_MENTION','observed_on':'2026-12-21'})
  docs.append({'document':doc,'source_url':url,'appendix_declared_products':expected,'number_mentions_distinct':len(found),'start_line':start,'end_line':stop-1,'source_shape':'LINEAR_OR_MERGED','reason':'VOLUNTARY_WITHDRAWAL_REQUEST','product_rows_verified':0})
 return {'documents':docs,'rows':rows,'notice':'Chỉ token số đăng ký xuất hiện trong phụ lục thu hồi; chưa xác nhận quan hệ thuốc, ngày hiệu lực, trạng thái lưu hành hoặc lô. Đọc quyết định gốc và Điều 2; việc thu hồi giấy đăng ký không đồng nghĩa thu hồi mọi lô.'}
if __name__=='__main__':
 j=extract(sys.argv[1]);Path(sys.argv[2]).write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print([(d['document'],d['number_mentions_distinct']) for d in j['documents']])
