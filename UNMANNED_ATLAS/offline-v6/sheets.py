"""Generate the Neobotix supplement using rendered images and source notes."""
import json, os
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as color
from reportlab.lib.utils import ImageReader

root=Path("dist/Atlas_1000_V6")
font_dir=Path(os.getenv('NOTO_DIR','/usr/share/fonts/truetype/noto'))
for name,weight in [('N','Regular'),('B','Bold')]:
    fm.registerFont(TTFont(name,str(font_dir/f'NotoSans-{weight}.ttf')))
navy='#103248'
teal='#006d69'
light='#edf4f6'
slate='#466172'
w,h=1080,764
c=Canvas(str(root/'Atlas_1000_V6_Neobotix.pdf'),pagesize=(w,h))
c.setTitle("Atlas 1000 V6 | Bốn robot di động Neobotix")
c.setAuthor("Atlas 1000")
def box(x,y,b,d,bg,rad=0):
    c.setFillColor(color(bg))
    c.roundRect(x,h-y-d,b,d,rad,stroke=0,fill=1)
def txt(x,y,s,size=14,ink=navy,f='N',align='left'):
    c.setFillColor(color(ink))
    c.setFont(f,size)
    {'left':c.drawString,'right':c.drawRightString,'center':c.drawCentredString}[align](x,h-y,s)
def note(x,y,text,b,sz=14):
    buf=''
    for word in text.split()+['']:
        s=(buf+' '+word).strip()
        if not word or fm.stringWidth(s,'N',sz)>b:
            txt(x,y,buf,sz,slate)
            buf=word
            y+=sz*1.47
        else:buf=s
    return y
def fit(folder,x,y,b,d):
    image=ImageReader(str(root/folder/(uid+'.png')))
    iw,ih=image.getSize()
    scale=min(b/iw,d/ih)
    pw,ph=iw*scale,ih*scale
    c.drawImage(image,x+(b-pw)/2,h-y-(d+ph)/2,pw,ph,mask='auto')
def link(x,y,s,url):
    txt(x,y,s,12,teal,'B')
    length=fm.stringWidth(s,'B',12)
    box(x,y+3,length,.75,teal)
    c.linkURL(url,(x,h-y-5,x+length,h-y+14),relative=0,thickness=0)
db=json.loads((root/'atlas.json').read_text())
rows={r['id']:r for r in db['items']}
for i,uid in enumerate(db['labOrder'][29:],1):
    r=rows[uid]
    m=r['structure']
    data=r['update6']
    box(0,0,w,96,navy)
    box(0,0,10,96,'#38BAA9')
    txt(39,30,"ATLAS 1000    /    V6      •      ROBOT DI ĐỘNG",13,'#8ee7d4','B')
    txt(39,73,r['name'],32,'#ffffff','B')
    txt(1040,34,uid,16,'#ffffff','B','right')
    txt(1040,72,f"NEOBOTIX     /     0{i}   —   04",13,'#c8e3e6','B','right')
    box(36,116,472,328,light,9)
    fit('Anh_3D',45,121,454,242)
    for j,label in enumerate(m['labels']):
        x=57+223*(j%2)
        y=390+29*(j//2)
        box(x,y-12,14,14,['#306196','#09978A','#EA8829','#AC527B'][j],3)
        txt(x+23,y,label,13.5,navy,'B')
    txt(539,140,'Kích thước theo tài liệu hãng',19,navy,'B')
    txt(539,164,'Dài × rộng × cao, tính bằng milimét',13,slate)
    y=194
    for k in data['configs']:
        txt(539,y,k['label'],13,navy)
        txt(1043,y,' × '.join(map(str,k['mm'])),15,teal,'B','right')
        box(539,y+11,504,1,'#cfdde1')
        y+=38
    txt(539,y,'Kích thước bao của mô hình GLB',13,navy)
    txt(1043,y,' × '.join(format(x,'.1f').replace('.',',') for x in m['dims']),15,navy,'B','right')
    y+=35
    txt(539,y,'Lưu ý khi đối chiếu',14,teal,'B')
    end=note(539,y+23,data['note'],502,13.5)
    assert end<432,(uid,end)
    txt(539,437,'Hình mô phỏng phục vụ học tập. Chưa đo trên thiết bị thực.',13,slate)
    box(36,465,1008,234,light,8)
    fit('Hinh_chieu',39,469,1002,190)
    for x,t in zip([320,540,760],['Nhìn từ trên','Nhìn theo chiều dài','Nhìn từ bên']):
        txt(x,682,t,12,navy,'B','center')
    link(37,733,'Tài liệu kích thước',data['url'])
    link(192,733,'Mô hình nguồn trên GitHub',m['source'])
    txt(1043,733,'Lưới 3D © 2021 Neobotix GmbH   /   MIT     •     Các hình chiếu có tỷ lệ riêng.',12,slate,'N','right')
    c.showPage()
c.save()

# Keep the upstream credit with the supplement even when viewed independently.
import fitz
file=root/'Atlas_1000_V6_Neobotix.pdf'
with fitz.open(file) as doc:
    doc.embfile_add('LICENSE_Neobotix.txt',(root/'Nguon/LICENSE_Neobotix.txt').read_bytes())
    body=doc.tobytes(garbage=4,deflate=True)
file.write_bytes(body)
