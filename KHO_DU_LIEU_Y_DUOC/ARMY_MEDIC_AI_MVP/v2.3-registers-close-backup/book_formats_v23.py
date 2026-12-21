"""Deterministic cover and offline register export using existing OOXML engine."""
import copy,io,zipfile
import report_formats_v22 as F
def cover(p,i,h):
 m=p['meta'];b=p['book']
 return [('Cơ quan cấp trên',m['parent']),('Đơn vị',m['agency']),('Tên sổ',p['title']),('Kỳ',F.scope(p)),('Mã sổ',f'AM23-{i:06d}'),('Lần chốt',b['revision']),('Phiên bản mẫu',b['template']['template_version']),('Số dòng',b['row_count']),('Người lập',p['creator']),('Mã SHA-256 bản chốt',h),('Lưu ý',p['notice'])]
def render(p,i,h,fmt):
 if fmt=='docx':
  data,mime=F.render(p,i,h,fmt);out=io.BytesIO()
  text=F.wp(p['meta']['parent'],26,True,'center')+F.wp(p['meta']['agency'],28,True,'center')+F.wp('',26,space=1000)+F.wp(p['title'],36,True,'center',space=320)+F.wp(F.scope(p),28,True,'center',space=200)+F.wp(f'AM23-{i:06d} · Lần chốt {p["book"]["revision"]}',26,False,'center')+F.wp(p['notice'],24,True,'center',space=340)+F.wp('SHA-256: '+h,20,False,'center')+F.wp('Người lập: '+p['creator'],24,False,'center')+'<w:p><w:r><w:br w:type="page"/></w:r></w:p>'
  with zipfile.ZipFile(io.BytesIO(data)) as src,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as dst:
   for inf in src.infolist():
    x=src.read(inf.filename)
    if inf.filename=='word/document.xml':x=x.replace(b'<w:body>',b'<w:body>'+text.encode(),1)
    dst.writestr(inf,x)
  return out.getvalue(),mime
 if fmt=='xlsx':
  v=copy.deepcopy(p);v['sections'].insert(0,{'title':'BÌA SỔ','headers':['Nội dung','Thông tin'],'rows':[list(x) for x in cover(p,i,h)],'widths':[1,3]});return F.render(v,i,h,fmt)
 if fmt=='html':
  data,mime=F.render(p,i,h,fmt)
  b='<section style="text-align:center;break-after:page;padding-top:20mm"><h1>'+F.e(p['title'])+'</h1>'+''.join('<p><b>'+F.e(x)+':</b> '+F.e(y)+'</p>' for x,y in cover(p,i,h) if x!='Tên sổ')+'</section>'
  return data.replace(b'<body>',b'<body>'+b.encode(),1),mime
 raise ValueError('Định dạng sai')
