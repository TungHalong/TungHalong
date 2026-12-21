"""Offline, deterministic, inert OOXML/HTML reports. No dependencies or external links."""
import io,zipfile,html,re
from datetime import datetime
from xml.sax.saxutils import escape
XML='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
S='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
def safe(x):return re.sub(r'[^\x09\x0a\x0d\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]','�',str('' if x is None else x))
def e(x):return escape(safe(x),{'"':'&quot;',"'":'&apos;'})
def date_line(p):
 d=datetime.fromisoformat(p['created_vn']);return f"{p['meta']['place']}, ngày {d.day:02d} tháng {d.month:02d} năm {d.year}"
def scope(p):
 s=p['scope'];return ('Kỳ: '+s['start']+' đến '+s['end']) if 'start' in s else ('Mã hồ sơ nguồn: '+str(s['ref'])) if 'ref' in s else 'Thời điểm chốt: '+p['created_vn']
def wide(p):return max(len(s['headers']) for s in p['sections'])>=7
def zpack(parts):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',zipfile.ZIP_DEFLATED) as z:
  for path,content in sorted(parts.items()):
   info=zipfile.ZipInfo(path,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,XML+content)
 return b.getvalue()
def rels(pairs):return '<Relationships xmlns="'+PKG+'">'+''.join(f'<Relationship Id="rId{i}" Type="{R}/{kind}" Target="{e(target)}"/>' for i,(kind,target) in enumerate(pairs,1))+'</Relationships>'
def types(overrides):return '<Types xmlns="'+CT+'"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'+''.join(f'<Override PartName="/{p}" ContentType="{t}"/>' for p,t in overrides)+'</Types>'
def wp(t='',sz=26,bold=False,align='left',line=False,italic=False,space=100,keep=False):
 p=f'<w:p><w:pPr>'+('<w:keepNext/>' if keep else '')+f'<w:spacing w:after="{space}"/><w:jc w:val="{align}"/>'+('<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="2" w:color="000000"/></w:pBdr>' if line else '')+'</w:pPr>'
 return p+'<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman"/>'+('<w:b/>' if bold else '')+('<w:i/>' if italic else '')+f'<w:color w:val="000000"/><w:sz w:val="{sz}"/></w:rPr>'+ '<w:br/>'.join('<w:t xml:space="preserve">'+e(x)+'</w:t>' for x in safe(t).splitlines() or [''])+'</w:r></w:p>'
def wt(rows,widths,border=True,header=True,tail_keep=False):
 b=''.join(f'<w:{k} w:val="single" w:sz="4" w:color="000000"/>' for k in ['top','left','bottom','right','insideH','insideV']) if border else ''.join(f'<w:{k} w:val="nil"/>' for k in ['top','left','bottom','right','insideH','insideV'])
 r='<w:tbl><w:tblPr><w:tblW w:w="'+str(sum(widths))+'" w:type="dxa"/><w:tblLayout w:type="fixed"/><w:tblBorders>'+b+'</w:tblBorders></w:tblPr><w:tblGrid>'+''.join(f'<w:gridCol w:w="{w}"/>' for w in widths)+'</w:tblGrid>'
 for j,row in enumerate(rows):
  r+='<w:tr><w:trPr>'+('<w:tblHeader/>' if header and j==0 else '')+'<w:cantSplit/>'+'</w:trPr>'
  for v,w in zip(row,widths):
   r+=f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>'+ (v if not border else wp(v,22 if len(widths)>5 else 24,header and j==0,'center' if header and j==0 else 'left',space=60,keep=tail_keep and j==len(rows)-1))+'</w:tc>'
  r+='</w:tr>'
 return r+'</w:tbl>'
def widths(total,weights):
 v=[int(total*x/sum(weights)) for x in weights];v[-1]+=total-sum(v);return v
def emptyrow(s):
 return ['Không có dữ liệu' if k==max(range(len(s['widths'])),key=lambda j:s['widths'][j]) else '' for k in range(len(s['headers']))]
def docx(p,i,h):
 prefix=p.get('ref_prefix','AM22');m=p['meta'];land=wide(p);pw,ph=(16838,11906) if land else (11906,16838);avail=pw-1701-850
 body=wt([[wp(m['parent'],24,False,'center')+wp(m['agency'],26,True,'center',True)+wp('Số: '+m['number'],26,False,'center'),wp('CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM',24,True,'center')+wp('Độc lập - Tự do - Hạnh phúc',26,True,'center',True)+wp(date_line(p),26,False,'center',italic=True)]],widths(avail,[.36,.64]),False,False)
 body+=wp(p['title'],28,True,'center',space=140)+wp(scope(p),26,False,'center')+wp(p['notice'],24,True,'center')+wp(f'Mã bản chốt: {prefix}-{i:06d} · Người lập: {p["creator"]}',22)+wp('SHA-256: '+h,20)
 for k,s in enumerate(p['sections']):
  tail=k==len(p['sections'])-1
  body+=wp(s['title'],26,True,space=100,keep=True)+wt([s['headers']]+(s['rows'] or [emptyrow(s)]),widths(avail,s['widths']),tail_keep=tail)+wp('',4,space=0,keep=tail)
 body+=wt([[wp('Nơi nhận:',24,True,italic=True)+wp('- '+m['recipient'],24)+wp('- Lưu hồ sơ DEMO.',24),wp('NGƯỜI LẬP',26,True,'center')+wp(m['sign_role'],24,True,'center')+wp('',26,space=0)+wp('',20,space=0)+wp('(Ký, ghi rõ họ tên)',24,False,'center',italic=True)]],widths(avail,[.47,.53]),False,False)
 body+=f'<w:sectPr><w:headerReference w:type="default" r:id="rId2"/><w:pgSz w:w="{pw}" w:h="{ph}"'+(' w:orient="landscape"' if land else '')+'/><w:pgMar w:top="1134" w:right="850" w:bottom="1134" w:left="1701" w:header="500" w:footer="500" w:gutter="0"/><w:titlePg/></w:sectPr>'
 base='application/vnd.openxmlformats-officedocument.wordprocessingml.'
 return zpack({'[Content_Types].xml':types([('word/document.xml',base+'document.main+xml'),('word/styles.xml',base+'styles+xml'),('word/header1.xml',base+'header+xml')]),'_rels/.rels':rels([('officeDocument','word/document.xml')]),'word/_rels/document.xml.rels':rels([('styles','styles.xml'),('header','header1.xml')]),'word/document.xml':f'<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{body}</w:body></w:document>','word/styles.xml':f'<w:styles xmlns:w="{W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="26"/></w:rPr></w:rPrDefault></w:docDefaults></w:styles>','word/header1.xml':f'<w:hdr xmlns:w="{W}"><w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:fldSimple w:instr=" PAGE "><w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/><w:sz w:val="26"/></w:rPr><w:t>2</w:t></w:r></w:fldSimple></w:p></w:hdr>'})
def xc(v,j,r,s):
 cell=f'<c r="{chr(65+j)}{r}" s="{s}"'
 return cell+f'><v>{v}</v></c>' if type(v)==int else cell+' t="inlineStr"><is><t xml:space="preserve">'+e(v)+'</t></is></c>'
def xlsx(p,i,h):
 prefix=p.get('ref_prefix','AM22');parts={};names=[];ov=[];m=p['meta']
 for n,s in enumerate(p['sections'],1):
  N=len(s['headers']);last=chr(64+N);names.append(f'Phan {n:02d}');rows=[];merges=[]
  def row(vals,style,height,merge=False):
   k=len(rows)+1;rows.append(f'<row r="{k}" ht="{height}" customHeight="1">'+''.join(xc(v,j,k,style) for j,v in enumerate(vals))+'</row>')
   if merge and N>1:merges.append(f'A{k}:{last}{k}')
  for t in (m['parent']+' — '+m['agency'],'CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM','Độc lập - Tự do - Hạnh phúc','Số: '+m['number']+' · '+date_line(p),p['title'],scope(p),p['notice'],f'{prefix}-{i:06d} · '+h,s['title']):row([t],1,44 if t in (p['notice'],f'{prefix}-{i:06d} · '+h) else 24,True)
  row(s['headers'],2,32)
  cols=[max(9, min(64,78*v/sum(s['widths']))) for v in s['widths']]
  for vs in s['rows'] or [['Không có dữ liệu']+['']*(N-1)]:
   height=min(409,max(25,max((len(safe(v))//max(6,int(c*.85))+1+safe(v).count('\n'))*16 for v,c in zip(vs,cols))))
   row(vs,3,height)
  row(['Nơi nhận: '+m['recipient']+' · Lưu hồ sơ DEMO.'],0,32,True);row(['NGƯỜI LẬP — '+m['sign_role']+' (Ký, ghi rõ họ tên)'],1,64,True)
  path=f'xl/worksheets/sheet{n}.xml';ov.append((path,'application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml'))
  parts[path]=f'<worksheet xmlns="{S}"><sheetPr><pageSetUpPr fitToPage="1"/></sheetPr><sheetViews><sheetView workbookViewId="0"><pane ySplit="10" topLeftCell="A11" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>'+''.join(f'<col min="{j}" max="{j}" width="{c:.1f}" customWidth="1"/>' for j,c in enumerate(cols,1))+'</cols><sheetData>'+''.join(rows)+'</sheetData><mergeCells count="'+str(len(merges))+'">'+''.join(f'<mergeCell ref="{r}"/>' for r in merges)+'</mergeCells><pageMargins left="1.1811" right="0.5906" top="0.7874" bottom="0.7874" header="0.3" footer="0.3"/><pageSetup paperSize="9" orientation="'+('landscape' if N>=7 else 'portrait')+'" fitToWidth="1" fitToHeight="0"/><headerFooter differentFirst="1"><oddHeader>&amp;C&amp;P</oddHeader><firstHeader></firstHeader></headerFooter></worksheet>'
 base='application/vnd.openxmlformats-officedocument.spreadsheetml.'
 parts['[Content_Types].xml']=types(ov+[('xl/workbook.xml',base+'sheet.main+xml'),('xl/styles.xml',base+'styles+xml')])
 parts['_rels/.rels']=rels([('officeDocument','xl/workbook.xml')]);parts['xl/_rels/workbook.xml.rels']=rels([('worksheet',f'worksheets/sheet{j}.xml') for j in range(1,len(names)+1)]+[('styles','styles.xml')])
 parts['xl/workbook.xml']=f'<workbook xmlns="{S}" xmlns:r="{R}"><sheets>'+''.join(f'<sheet name="{name}" sheetId="{j}" r:id="rId{j}"/>' for j,name in enumerate(names,1))+'</sheets><definedNames>'+''.join(f'<definedName name="_xlnm.Print_Titles" localSheetId="{j}">\'{name}\'!$10:$10</definedName>' for j,name in enumerate(names))+'</definedNames></workbook>'
 parts['xl/styles.xml']=f'<styleSheet xmlns="{S}"><fonts count="2"><font><sz val="13"/><name val="Times New Roman"/></font><font><b/><sz val="13"/><name val="Times New Roman"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border><border><left style="thin"/><right style="thin"/><top style="thin"/><bottom style="thin"/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4">'+''.join(f'<xf numFmtId="0" fontId="{f}" fillId="0" borderId="{b}" xfId="0" applyAlignment="1"><alignment horizontal="{a}" vertical="top" wrapText="1"/></xf>' for f,b,a in [(0,0,'left'),(1,0,'center'),(1,1,'center'),(0,1,'left')])+'</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>'
 return zpack(parts)
def html_report(p,i,h):
 prefix=p.get('ref_prefix','AM22');m=p['meta'];b=f'<header><div>{e(m["parent"])}<br><b>{e(m["agency"])}</b><br>Số: {e(m["number"])}</div><div><b>CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM<br><u>Độc lập - Tự do - Hạnh phúc</u></b><br><i>{e(date_line(p))}</i></div></header><h1>{e(p["title"])}</h1><p class="center">{e(scope(p))}</p><p class="notice">{e(p["notice"])}</p><p class="digest">{prefix}-{i:06d} · {e(p["creator"])} · SHA-256: {e(h)}</p>'
 for s in p['sections']:
  b+='<h2>'+e(s['title'])+'</h2><table><colgroup>'+''.join(f'<col style="width:{v/sum(s["widths"])*100:.2f}%">' for v in s['widths'])+'</colgroup><thead><tr>'+''.join('<th>'+e(v)+'</th>' for v in s['headers'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(v)+'</td>' for v in row)+'</tr>' for row in s['rows'] or [emptyrow(s)])+'</tbody></table>'
 b+=f'<footer><div><b>Nơi nhận:</b><br>- {e(m["recipient"])}<br>- Lưu hồ sơ DEMO.</div><div class="center"><b>NGƯỜI LẬP<br>{e(m["sign_role"])}</b><p style="margin-top:50px">(Ký, ghi rõ họ tên)</p></div></footer>'
 return ('<!doctype html><html lang="vi"><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'"><title>'+e(p['title'])+'</title><style>@page{size:A4 '+('landscape' if wide(p) else 'portrait')+';margin:20mm 15mm 20mm 30mm}body{font:13pt "Times New Roman",serif;color:#000;max-width:+'+('252' if wide(p) else '165')+'mm;margin:12mm auto}header,footer{display:grid;grid-template-columns:36% 64%;text-align:center;gap:0}footer{text-align:left;margin-top:12mm;break-inside:avoid}h1{font-size:14pt;text-align:center}h2{font-size:13pt;break-after:avoid}table{width:100%;border-collapse:collapse;table-layout:fixed;font-size:12pt}th,td{border:1px solid black;padding:4px;overflow-wrap:anywhere;white-space:pre-wrap}thead{display:table-header-group}tr{break-inside:avoid}.center,.notice{text-align:center}.notice{font-weight:bold}.digest{font-size:10pt;overflow-wrap:anywhere}@media print{body{max-width:none;margin:0}}</style><body>'+b+'</body></html>').replace('max-width:+','max-width:').encode('utf-8')
def render(p,i,h,fmt):
 if fmt=='docx':return docx(p,i,h),'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
 if fmt=='xlsx':return xlsx(p,i,h),'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
 if fmt=='html':return html_report(p,i,h),'text/html;charset=utf-8'
 raise ValueError('Unsupported format')
