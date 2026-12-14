"""Build standalone and bundled versions using the existing offline V6 user interface."""
from build import NEW,OLD,HERE,read,write,encode
import json
db=read(NEW/'atlas.json')
stat=db['stats7']
s=(OLD/'index.html').read_text(encoding='utf-8')
def replace(a,b):
    global s
    if a not in s:raise RuntimeError('V6 template changed: '+a[:60])
    s=s.replace(a,b)
def asset(name):
    return (HERE/name).read_text(encoding='utf-8')
for a,b in [
    ('<title>V6','<title>V7'),('1000 · V6</b>','1000 · V7</b>'),
    ('Dữ liệu 13/12/2026','Dữ liệu '+db['date']),('13.12.2026',db['date'].replace('/','.')),
    ('4.416</b>',f"{stat['specs']:,}".replace(',','.')+'</b>'),
    ('4416 giá trị chính',f"{stat['specs']:,}".replace(',','.')+' giá trị chính'),
    ('589 sơ đồ cho 444 thiết bị',f"{stat['measures']} sơ đồ cho {stat['measured']} thiết bị"),
    ('Gói V6 có phiếu','Gói V7 có phiếu'),('gói ZIP của V6.','gói ZIP của V7.'),
    ('V6 đã đối chiếu kích thước','V7 đã nhập số đo của 162 hồ sơ và tách riêng 43 hồ sơ chờ đối chiếu. V6 đã đối chiếu kích thước'),
    ('281 mẫu có khung 3D',str(stat['boxes'])+' mẫu có khung 3D'),
    ('4 mô hình mới','4 mẫu Neobotix'),('để xem Neobotix','để xem mô hình'),
    ('data-read6="1">Nguồn số đo','data-read6="1">Nguồn V6'),
    ('Mở Nguồn số đo để xem 36 hồ sơ vừa đối chiếu','Mở Nguồn V6 để xem 36 hồ sơ đã đối chiếu'),
    ('<button id="neo6">','<button id="ledger7">Sổ nguồn V7 · '+str(stat['reviewed'])+' hồ sơ</button><button id="neo6">'),
    ('<button id="new6">',f"""<button id="browse7">{stat['recorded']} đã nhập số đo</button><button id="hold7">{stat['review']} chờ đối chiếu</button><button id="gap7">{stat['pending']-stat['review']} cần tìm số đo</button><button id="new6">"""),
    ('r.mix6','(r.mix6||r.mix7)'),
    ('r.fields6?.includes(f)?','''r.fields7?.includes(f)?'<span class="fieldMark">V7</span>':r.fields6?.includes(f)?'''),
    ('r.update6?.url,cite5(r)','r.update6?.url,r.research7?.note,r.research7?.url,r.research7?.extra,r.research7?.reason,DB.notes7[r.id]?.note,cite5(r)'),
    ('+noteBox(r)+updates(r)','+researchNote7(r)+noteBox(r)+updates(r)'),
    ('(r.update6?out(r.update6.url',"""(r.research7?out(r.research7.url,'Nguồn V7 ↗','ghost'):'')+(r.update6?out(r.update6.url"""),
    ('+(!m&&r.update6?',"""+(!m&&r.research7?'<p class="lnote">'+e(r.research7.note)+'</p>':'')+(!m&&r.update6?"""),
    ('[r.update6?.note,r.info]',"[r.research7?.status==='recorded'?r.research7.note:'',r.research7?.status==='review'?'Số đo V7 đang chờ đối chiếu.':'',DB.notes7[r.id]?.note,r.update6?.note,r.info]"),
    ("c.source_ids.map(ref=>out(source(ref).url,e(source(ref).publisher)+' ↗')).join(' · ')+","c.source_ids.map(ref=>out(source(ref).url,e(source(ref).publisher)+' ↗')).join(' · ')+extraNote7(id)+"),
    ("'Lưu ý V6']]", "'Lưu ý V6','Số đo V7','Nguồn V7','Nguồn bổ sung','Ghi chú V7','Lý do chờ']]"),
    ('r.structure?.source,r.update6?.note])',"""r.structure?.source,r.update6?.note,({review:'Chờ đối chiếu',recorded:'Đã nhập'})[r.research7?.status],r.research7?.url||DB.notes7[r.id]?.url,r.research7?.extra,r.research7?.note||DB.notes7[r.id]?.note,r.research7?.reason])"""),
    ('Atlas_V6_','Atlas_V7_'),
    ('<h3>Tính năng mới ở V6</h3>','<h3>Số đo và nguồn V7</h3><p>Mở Sổ nguồn V7 để tra theo mã, tên, hãng hoặc nguồn. Có thể lọc theo nhóm và xuất các cấu hình đang xem. Hồ sơ chờ đối chiếu chỉ hiển thị số tham khảo trong phần ghi chú và sổ nguồn. Chỉ những cấu hình đủ ba chiều mới có khung. Mỗi khung biểu diễn kích thước, không mô tả cấu tạo. Ký hiệu ≈ chỉ giá trị xấp xỉ. Các trục X, Y, Z giữ thứ tự của tài liệu khi chưa rõ cách gọi dài, rộng, cao.</p><h3>Công cụ V6</h3>'),
    ('</head>','<style>'+asset('ledger7.css')+'</style></head>'),
    ('function details(id,keep=false){',asset('detail7.js')+'\nfunction details(id,keep=false){'),
    ('function list6(){',asset('study7.js')+'\nfunction list6(){')]:
    replace(a,b)
for marker in ('const DB=','const DIM5='):
    i=s.index(marker)+len(marker)
    val,end=json.JSONDecoder().raw_decode(s,i)
    if marker=='const DB=':val=db
    else:
        val={f.stem:f.read_text(encoding='utf-8')for f in sorted((NEW/'So_do_kich_thuoc').glob('*.svg'))}
        assert len(val)==stat['measures']
    s=s[:i]+encode(val).replace('</','<\\/')+s[end:]
assert s.count('FULL=false,PACK=true;')==1
write('index.html',s)
(NEW.parent/'Atlas_1000_V7.html').write_text(s.replace('FULL=false,PACK=true;','FULL=false,PACK=false;'),encoding='utf-8')
print('Built V7',len(s))
