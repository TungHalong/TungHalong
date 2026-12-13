"""Build integrated and single-file editions using a local, trusted V5 source."""
from catalog import *
import re

def bundle(db):
    s=load(OLD/'index.html')
    st=db['stats6']
    def literal(obj):return dump(obj).replace('</','<\\/')
    def replace(a,b,required=True):
        nonlocal s
        if required and a not in s:raise ValueError('Template drift: '+a[:70])
        s=s.replace(a,b)
    for token in ['const DB=',',MESH=',',THUMB=','const DIM5=']:
        start=s.index(token)+len(token)
        obj,end=json.JSONDecoder().raw_decode(s,start)
        if token=='const DB=':obj=db
        if token==',MESH=':obj['originals'].update(read(OUT/'mesh.json'))
        if token==',THUMB=':
            for f in OUT.glob('*.webp'):obj[f.stem]=base64.b64encode(f.read_bytes()).decode()
        if token=='const DIM5=':
            for f in (NEW/'So_do_kich_thuoc').glob('*.svg'):
                if f.stem.split('_')[0] in changes:obj[f.stem]=load(f)
        s=s[:start]+literal(obj)+s[end:]
    replace('</style>',load(CODE/'ui.css')+'\n</style>')
    replace('V5 · ATLAS 1000','V6 · ATLAS 1000')
    replace('1000 · V5</b>','1000 · V6</b>')
    replace('Dữ liệu 12/12/2026','Dữ liệu 13/12/2026')
    replace('Thư viện ngoại tuyến  /  Tư liệu, hình chiếu và cấu tạo','Thư viện ngoại tuyến  /  Robot dân sự và nghiên cứu')
    replace('4.344</b>',f"{st['specs']:,}".replace(',','.')+'</b>')
    replace('29</b> mô hình riêng',str(st['models'])+'</b> mô hình riêng')
    replace('29 mô hình riêng',str(st['models'])+' mô hình riêng')
    replace('251 mẫu có khung 3D',str(st['boxes'])+' mẫu có khung 3D')
    replace('29 mô hình theo thiết bị',str(st['models'])+' mô hình theo thiết bị')
    replace('ATLAS 1000   /   12.12.2026','ATLAS 1000   /   13.12.2026')
    replace('Gói V5 có phiếu cấu tạo cho 29 mẫu','Gói V6 có phiếu cấu tạo cho 33 mẫu')
    replace('Gói ZIP của V5','Gói ZIP của V6',False)
    replace('gói ZIP của V5','gói ZIP của V6')
    replace("xem 29 mẫu có thể","xem 33 mẫu có thể")
    replace("PACK?'29 video","PACK?'33 video")
    replace('Trong phòng 3D có 15 mẫu','Trong phòng 3D có 19 mẫu')
    replace('544 sơ đồ cho 412 thiết bị',f"{st['measures']} sơ đồ cho {st['measured']} thiết bị")
    replace('4.344 giá trị chính, mỗi hồ sơ có 2–19 trường.',str(st['specs'])+' giá trị chính.')
    s=re.sub(r"line\('Mức xác minh','[^']*'\)", "line('Mức xác minh','V6 đã đối chiếu kích thước của 36 hồ sơ với 31 tài liệu hãng. Hai hồ sơ MP-500 và MPO-500 giữ song song số liệu khác nhau để đối chiếu. Việc có đường dẫn nguồn không bảo đảm mọi thông số đều đã được kiểm chứng.')",s)
    replace('<h3>Tư liệu và hình chiếu</h3>','<h3>Tính năng mới ở V6</h3><p>Chọn 4 mô hình mới để xem Neobotix. Mở Nguồn số đo để xem 36 hồ sơ vừa đối chiếu. Bốn ô phân loại áp dụng theo nhóm, từ khóa và loại thiết bị đang chọn. Xuất CSV áp dụng cho toàn bộ kết quả lọc. Rà soát cho phép lưu và sao lưu ý kiến về 23 đề xuất. Bốn bài học tham khảo và 12 câu tự kiểm tra chờ biên tập viên duyệt.</p><h3>Tư liệu và hình chiếu</h3>')
    replace('<div class="quick">','<div class="quick"><button id="new6">36 hồ sơ V6</button><button data-read6="1">Nguồn số đo</button><button id="verify6">Rà soát 23 đề xuất</button><button id="learn6">Học liệu bổ sung</button>')
    replace('<button id="sources5">','<button id="neo6">4 mô hình mới</button><button id="sources5">')
    replace('Tra cứu 134 nguồn</button>','134 nguồn V5</button>')
    replace('Chọn Tra cứu 134 nguồn','Chọn 134 nguồn V5')
    replace('<main class="wrap">','<main class="wrap"><section id="break6" aria-label="Lọc theo mức độ hình học"></section>')
    replace('Chọn dấu + để so sánh tối đa 4 hồ sơ</p>','Chọn dấu + để so sánh tối đa 4 hồ sơ</p><button id="csv6">Xuất CSV ↓</button>')
    replace('function render(){','function render(){\n if(window.refreshAtlas6)window.refreshAtlas6();')
    replace('r.info,cite5(r)','r.info,r.update6?.note,r.update6?.url,cite5(r)')
    replace('r.mix4||r.mix5','r.mix4||r.mix5||r.mix6')
    replace('!r.mix4&&!r.mix5','!r.mix4&&!r.mix5&&!r.mix6')
    replace("['cp','ut'].includes", "['cp','ut','hus','neo'].includes")
    replace('V4 · Lưới từ hãng','Lưới từ hãng')
    replace("!['v3','hus'].includes","!['v3','hus','neo'].includes")
    replace("r.structure?.lic==='hus'","['hus','neo'].includes(r.structure?.lic)")
    replace("r.fields5?.[f]?","r.fields6?.includes(f)?'<span class=\"fieldMark\">V6</span>':r.fields5?.[f]?")
    notice="""(r.update6?'<div class="brief5 '+(r.measures.some(z=>z.conflict)?'flag5':'')+'"><b>V6 · Đối chiếu kích thước</b><p>'+e(r.update6.note)+'</p>'+out(r.update6.url,'Xem nguồn số đo ↗')+'</div>':'')"""
    replace('noteBox(r)+updates(r)',notice+'+noteBox(r)+updates(r)')
    replace("r.fields5?'Dấu V5 mở", "r.update6?'Mở số cạnh từng giá trị để đối chiếu. Dữ liệu V6 gắn với cấu hình được ghi trong mục kích thước.':r.fields5?'Dấu V5 mở")
    replace("+(m?out(m.source,", "+(r.update6?out(r.update6.url,'Nguồn số đo ↗','ghost'):'')+(m?out(m.source,")
    replace("+'<div class=\"links\">'+links+'<button class=\"solid\" data-profile=", "+(!m&&r.update6?'<p class=\"lnote\">'+e(r.update6.note)+'</p>':'')+'<div class=\"links\">'+links+'<button class=\"solid\" data-profile=")
    replace("html+=tr('Điều kiện, ghi chú',r=>e(r.info||'—'))", "html+=tr('Điều kiện, ghi chú',r=>e([r.update6?.note,r.info].filter(Boolean).join(' ')||'—'))")
    for expr in ['id','r.id']:
        replace("Atlas_1000_V5_Cau_tao_2D_3D.pdf#page='+(DB.labOrder.indexOf("+expr+")+2)", "'+sheetUrl6("+expr+")")
    replace('function figureLinks(r){',"""function sheetUrl6(id){const n=DB.labOrder.indexOf(id);return n<29?'Atlas_1000_V5_Cau_tao_2D_3D.pdf#page='+(n+2):'Atlas_1000_V6_Neobotix.pdf#page='+(n-28)}
function figureLinks(r){""")
    # Keep source for the original education modules in the upstream branch.
    names=[CODE/'core.mjs',RESEARCH/'2026-12-12-learning-pack/grade-study.mjs',RESEARCH/'2026-12-12-reference-intake/reference-intake.mjs',CODE/'ui.js']
    extension='\n'.join(load(x).replace('export function ','function ') for x in names)
    replace("$('banner').src=pic('v5_rosbot3');opts();run();",';(function(){\n'+extension+"\n})();\n$('banner').src=pic('neo_mpo_500');opts();run();")
    replace('const priority=DB.labOrder;',"""const priority=[...DB.labOrder.slice(29),...DB.labOrder.slice(0,29)];""")
    put(NEW/'index.html',s)
    put(NEW.parent/'Atlas_1000_V6.html',s.replace('FULL=false,PACK=true;','FULL=false,PACK=false;'))

if __name__=='__main__':
    verify()
    changes={x['id'] for x in read('updates.json')}
    for f in OLD.iterdir():
        if f.name in ['Kiem_thu','SHA256.txt','BAT_DAU.txt','index.html']:continue
        if f.is_dir():shutil.copytree(f,NEW/f.name,dirs_exist_ok=True)
        else:NEW.mkdir(exist_ok=True,parents=True);shutil.copy2(f,NEW/f.name)
    for folder in ['Video','GLB','Hinh_chieu','So_do','Anh_3D']:
        shutil.copytree(OUT/folder,NEW/folder,dirs_exist_ok=True)
    shutil.copyfile(SRC/'LICENSE',NEW/'Nguon/LICENSE_Neobotix.txt')
    shutil.copyfile(CODE/'neobotix-source.json',NEW/'Nguon/Neobotix.json')
    db=read(OLD/'atlas.json')
    items=supplement(db)
    print(db['stats6'])
    tables(db,items);put(NEW/'atlas.json',dump(db))
    bundle(db)
    (NEW/'Kiem_thu').mkdir(exist_ok=True)

