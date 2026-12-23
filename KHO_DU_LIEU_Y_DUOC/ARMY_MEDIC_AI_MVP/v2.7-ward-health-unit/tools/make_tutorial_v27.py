"""Create a Vietnamese annotated MP4 tutorial from the executed DEMO trace.
Illustrated UI, not a live browser recording. Requires Pillow and ffmpeg on authoring host only.
"""
import json,sys,subprocess,tempfile,textwrap,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
J=json.loads(Path(sys.argv[1]).read_text());OUT=Path(sys.argv[2]);OUT.parent.mkdir(parents=True,exist_ok=True)
W,H=1600,900
FONT='/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf';BOLD='/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf'
def font(n,b=False):return ImageFont.truetype(BOLD if b else FONT,n)
BG='#1a2630';PANEL='#35444f';SIDE='#3b4a54';CARD='#43515b';INNER='#48565f';GOLD='#d2b779';CREAM='#f2f2ed';MUTED='#c5d1d7';LINE='#667681';GREEN='#b9d4bd';RED='#f3c0a2';WHITE='#ffffff'
logo=Image.open(ROOT/'ui/assets/logo.png').convert('RGBA');logo.thumbnail((57,57),Image.Resampling.LANCZOS)
scenes=[]
def text(d,xy,s,size=21,color=CREAM,bold=False):
 d.text(xy,str(s),font=font(size,bold),fill=color,stroke_width=0)
def wrap(d,s,f,maxw):
 lines=[]
 for line in str(s).split('\n'):
  u=''
  for word in line.split():
   candidate=(u+' '+word).strip()
   if d.textlength(candidate,font=f)<=maxw:u=candidate
   else:
    if u:lines.append(u)
    u=word
  lines.append(u)
 return lines
def para(d,x,y,s,size=21,color=CREAM,bold=False,maxw=480,spacing=6):
 f=font(size,bold)
 for line in wrap(d,s,f,maxw):d.text((x,y),line,font=f,fill=color);y+=size+spacing
 return y
def box(d,x,y,w,h,fill=CARD,outline=None,r=13,width=1):
 d.rounded_rectangle((x,y,x+w,y+h),radius=r,fill=fill,outline=outline,width=width)
def field(d,x,y,w,label,val,focus=False):
 text(d,(x,y),label,16,MUTED);box(d,x,y+27,w,45,INNER,GOLD if focus else LINE,7,3 if focus else 1)
 para(d,x+11,y+37,val,17,CREAM,maxw=w-22,spacing=2)
def btn(d,x,y,label,focus=False,w=None):
 w=w or int(d.textlength(label,font=font(17,True)))+32
 box(d,x,y,w,43,GOLD if focus else INNER,GOLD if focus else LINE,7,2)
 text(d,(x+14,y+9),label,17,'#24333b' if focus else CREAM,True)
 return w
def tag(d,x,y,label,color=GREEN):
 w=int(d.textlength(label,font=font(16,True)))+24;box(d,x,y,w,33,'#263c36' if color==GREEN else '#574937',color,8);text(d,(x+12,y+6),label,16,color,True);return w
def card(d,x,y,w,h,title):
 box(d,x,y,w,h,CARD,LINE,10);text(d,(x+17,y+12),title,20,CREAM,True)
def table(d,x,y,width,heads,rows,weights=None):
 weights=weights or [1]*len(heads);sizes=[int(width*v/sum(weights)) for v in weights];sizes[-1]+=width-sum(sizes)
 d.rectangle((x,y,x+width,y+39),fill='#334550');off=x
 for i,h in enumerate(heads):para(d,off+9,y+9,h,15,MUTED,True,maxw=sizes[i]-15,spacing=1);off+=sizes[i]
 y+=39
 for j,row in enumerate(rows):
  lines=[wrap(d,v,font(16),sizes[i]-18) for i,v in enumerate(row)]
  rh=max(44,max(len(v) for v in lines)*21+18);d.rectangle((x,y,x+width,y+rh),fill=INNER if j%2==0 else '#40515e')
  off=x
  for i,l in enumerate(lines):
   for z,ln in enumerate(l):text(d,(off+9,y+9+21*z),ln,16)
   off+=sizes[i]
  d.line((x,y+rh,x+width,y+rh),fill=LINE,width=1);y+=rh
 return y
def pulse(d,x,y,n):
 d.ellipse((x-17,y-17,x+17,y+17),fill=GOLD,outline='#fff5d5',width=3)
 text(d,(x-6,y-13),str(n),17,'#24333b',True)
# 1280-ish illustrated application area, matching V2.7 colors, labels, and executed state.
def make_frame(chapter,title,steps,caption,active,render,duration=12):
 im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
 d.rectangle((0,0,W,90),fill='#20313d');im.paste(logo,(33,16),logo)
 text(d,(108,17),'QUÂN Y SỐ',28,CREAM,True);text(d,(108,52),'BAN CHQS PHƯỜNG X  /  HẠ LONG UI  /  V2.7',15,MUTED)
 text(d,(1082,23),'HƯỚNG DẪN SỬ DỤNG',19,GOLD,True);text(d,(1082,50),'GIAO DIỆN MINH HỌA • DỮ LIỆU DEMO',14,MUTED)
 text(d,(35,113),chapter.upper(),17,GOLD,True);y=para(d,35,150,title,34,CREAM,True,355,7)
 y+=24
 for i,step in enumerate(steps,1):
  d.ellipse((36,y+1,67,y+32),fill=GOLD);text(d,(45,y+3),str(i),18,'#24333b',True)
  y=para(d,82,y,step,22,CREAM,False,300,5)+24
 # display
 sx,sy,sw,sh=420,113,1145,653
 box(d,sx,sy,sw,sh,PANEL,LINE,16,2);d.rectangle((sx+2,sy+14,sx+sw-2,sy+69),fill=SIDE)
 im.paste(logo,(sx+15,sy+8),logo)
 text(d,(sx+78,sy+10),'Quân y số',24,CREAM,True);text(d,(sx+78,sy+39),'Ban CHQS phường X',16,MUTED)
 tag(d,sx+835,sy+19,'V2.7 · DEMO OFFLINE')
 d.rectangle((sx+2,sy+70,sx+203,sy+sh-2),fill=SIDE);text(d,(sx+16,sy+84),'PHÂN HỆ NGHIỆP VỤ',12,MUTED,True)
 box(d,sx+12,sy+111,177,31,INNER,LINE,5);text(d,(sx+22,sy+115),'Tìm phân hệ…',14,MUTED)
 nav=[('PH01','Tổng quan'),('PH39','Điều hành ngày'),('PH02','Hồ sơ sức khỏe'),('PH03','Khám bệnh'),('PH33','Đợt theo dõi'),('PH35','Chuyển tuyến'),('PH06','Tủ thuốc'),('PH23','Kho DAV'),('PH37','Thành phần'),('PH09','Camera'),('PH28','Văn bản'),('PH32','Sao lưu'),('PH38','Cấu hình')]
 if active and active not in [a for a,b in nav]:nav[-1]=(active,'Phân hệ đang mở')
 for k,(id,label) in enumerate(nav):
  yy=sy+150+k*35
  if id==active:box(d,sx+8,yy,185,31,'#546169',GOLD,6,2)
  text(d,(sx+14,yy+5),id,12,MUTED);text(d,(sx+60,yy+4),label,14,CREAM,id==active)
 cx,cy=sx+224,sy+90
 render(d,cx,cy,sw-246,sh-108,im)
 # footer caption with high contrast and framing
 d.rectangle((0,792,W,H),fill='#111e27');d.rectangle((35,811,40,866),fill=GOLD)
 para(d,58,810,caption,22,CREAM,False,1445,5)
 text(d,(35,872),'Hướng dẫn trực quan từ luồng DEMO đã chạy · Không phải bản quay màn hình Mac M1 · Không dùng dữ liệu người bệnh thật',14,MUTED)
 scenes.append((im,duration,caption))
def title_screen(d,x,y,w,h,im):
 text(d,(x,y),'Tổng quan',30,CREAM,True);text(d,(x,y+45),'Bảng điều hành dữ liệu mô phỏng',17,MUTED)
 card(d,x,y+78,w,140,'Bắt đầu công việc')
 for i,(label,sel) in enumerate([('Điều hành ngày',True),('Hồ sơ sức khỏe',False),('Tủ thuốc',False),('Camera mẫu',False),('Văn bản',False),('Đổi tên / logo',False)]):
  btn(d,x+16+(i%3)*285,y+118+(i//3)*50,label,sel,270)
 stats=[('Chứng cứ thuốc DAV','13.337'),('Số đăng ký phân biệt','13.331'),('Thẻ bệnh học','54')]
 for i,(label,v) in enumerate(stats):
  xx=x+i*int(w/3);card(d,xx,y+240,int(w/3)-12,114,label);text(d,(xx+17,y+282),v,33,GOLD,True)
 card(d,x,y+379,w,89,'Giới hạn sử dụng');para(d,x+17,y+419,'Chỉ hồ sơ DEMO. Không chẩn đoán tự động, không cấp phát thật.',18,RED,maxw=w-34)
make_frame('01 / Bắt đầu','Làm quen với Quân y số',['Mở ứng dụng V2.7 trên Mac M1.','Dùng menu nhóm hoặc ô Tìm phân hệ.','Tất cả dữ liệu nghiệp vụ trong video là DEMO.'],'39 phân hệ · SQLite ngoại tuyến · Kế thừa dữ liệu V2.6. Các chỉ số hồ sơ và thao tác đều minh họa, không phải dữ liệu quân nhân thật.','PH01',title_screen,10)
def login(d,x,y,w,h,im):
 text(d,(x,y),'Khởi tạo tài khoản',30,CREAM,True);text(d,(x,y+43),'BẢO MẬT CỤC BỘ',14,GOLD,True)
 card(d,x,y+75,w,365,'Quản trị lần đầu')
 para(d,x+18,y+120,'Sao chép mã một lần từ hộp thoại khởi tạo trên Mac; không tiết lộ mã hoặc mật khẩu.',19,maxw=w-44)
 field(d,x+18,y+183,w-38,'Mã khởi tạo một lần','••••••••••••••••••',True);field(d,x+18,y+268,410,'Mã DEMO','DEMO-ADMIN');field(d,x+458,y+268,400,'Mật khẩu (12–128 ký tự)','••••••••••••');btn(d,x+18,y+356,'Khởi tạo',True)
make_frame('02 / Cài đặt','Khởi tạo lần đầu',['Giải nén ZIP, kéo tệp .app vào Applications.','Mở ứng dụng và sao chép mã một lần.','Tạo tài khoản DEMO-ADMIN; lần sau đăng nhập.'],'Bộ cài chỉ dành cho Apple Silicon, chưa ký/notarize và chưa kiểm thử trên Mac vật lý. Không tắt Gatekeeper.','',login,14)
def brand(d,x,y,w,h,im):
 text(d,(x,y),'Cấu hình đơn vị',30,CREAM,True);card(d,x,y+53,w,455,'Nhận diện đơn vị')
 im.paste(logo,(x+21,y+100),logo);text(d,(x+95,y+96),'Quân y số',25,CREAM,True);text(d,(x+95,y+130),'Ban CHQS phường X',17,MUTED)
 field(d,x+17,y+172,410,'Tên phần mềm','Quân y số');field(d,x+440,y+172,430,'Tên đơn vị','Ban CHQS phường X',True)
 field(d,x+17,y+253,410,'Cơ quan cấp trên','Cơ quan cấp trên');field(d,x+440,y+253,430,'Địa danh','Phường X')
 field(d,x+17,y+334,410,'Nơi nhận mặc định','Cơ quan cấp trên');field(d,x+440,y+334,430,'Đổi logo (PNG/JPEG ≤ 2 MB)','Chọn tệp logo')
 btn(d,x+17,y+420,'Lưu cấu hình',True);text(d,(x+200,y+431),'Phiên bản cấu hình: 1',16,GREEN)
make_frame('03 / PH38','Đổi tên và logo',['Đăng nhập quản trị, chọn PH38.','Nhập tên phần mềm, tên đơn vị, cơ quan cấp trên và địa danh.','Chọn logo PNG/JPEG hoặc giữ logo mặc định; bấm Lưu cấu hình.'],'Cấu hình lưu trong SQLite. PH28 và PH30 tự điền tên đơn vị vào văn bản nháp mới; bản chốt cũ không đổi.','PH38',brand,15)
def board(d,x,y,w,h,im):
 text(d,(x,y),'Điều hành ngày',30,CREAM,True)
 card(d,x,y+55,w,110,'Điều hành công việc ngày');field(d,x+18,y+94,230,'Ngày Việt Nam',J['date']);btn(d,x+265,y+122,'Xem ngày',True)
 text(d,(x+440,y+98),'2/9 đã hoàn thành',20,GREEN,True);box(d,x+440,y+139,410,11,'#32414a');box(d,x+440,y+139,91,11,GOLD)
 for i,m in enumerate([J['board']['metrics'][0],J['board']['metrics'][1],J['board']['metrics'][5]]):
  xx=x+i*300;card(d,xx,y+180,285,87,m['label'] if len(m['label'])<28 else m['label'][:26]+'…');text(d,(xx+18,y+217),m['count'],29,GOLD,True)
 card(d,x,y+284,w,238,'Danh sách công việc (trích)')
 table(d,x+15,y+329,w-30,['Nhóm','Việc cần rà soát','Trạng thái'],[['Hồ sơ','Đối chiếu sổ khám và mã hồ sơ','Hoàn thành'],['Hồ sơ','Đối chiếu phiếu chuyển tuyến chưa nhận','Cần xử lý'],['Kho','Đối chiếu tồn sổ với kiểm đếm','Hoàn thành']],[1,3,1.4])
make_frame('04 / PH39','Điều hành mỗi ngày',['Chọn ngày Việt Nam → Xem ngày.','Kiểm tra chỉ số liên thông với hồ sơ, chuyển tuyến, kho.','Chọn Chưa làm / Hoàn thành / Cần xử lý để lưu trạng thái.'],'Chỉ số “Hiện tại” không phải trạng thái lịch sử của ngày chọn. Checklist hành chính không xác nhận tình trạng lâm sàng.','PH39',board,15)
def visit(d,x,y,w,h,im):
 text(d,(x,y),'Hồ sơ sức khỏe → Khám bệnh',28,CREAM,True)
 card(d,x,y+53,w,160,'PH02 · Hồ sơ mới (chỉ mã DEMO)')
 field(d,x+15,y+94,410,'Mã','DEMO-002',True);field(d,x+440,y+94,410,'Nhóm','DEMO-A');btn(d,x+15,y+165,'Thêm hồ sơ',True)
 card(d,x,y+230,w,284,'PH03 · Lượt khám giả lập')
 field(d,x+15,y+272,410,'Mã hồ sơ','DEMO-002');field(d,x+440,y+272,410,'Triệu chứng giả lập','DEMO biểu hiện tự mô tả')
 field(d,x+15,y+353,410,'Sinh hiệu / quan sát giả lập','DEMO chưa đo');field(d,x+440,y+353,410,'Bảng kiểm dấu hiệu nguy hiểm','Chưa rõ',True)
 btn(d,x+15,y+443,'Lưu lượt khám',True);tag(d,x+240,y+449,'ID lượt: 1 · Chưa đủ thông tin',RED)
make_frame('05 / PH02 → PH03','Ghi hồ sơ và lượt khám',['Tạo mã DEMO-002, nhóm DEMO-A trong PH02.','Mở PH03, chọn mã và ghi biểu hiện mô phỏng.','Rà soát đủ bảng kiểm, chọn Chưa rõ nếu thiếu thông tin.'],'Không nhập họ tên, bệnh án thực. Kết quả bảng kiểm không kết luận an toàn; dấu hiệu nguy hiểm cần được xử lý theo quy trình chuyên môn.','PH03',visit,14)
def follow(d,x,y,w,h,im):
 text(d,(x,y),'Đợt theo dõi sức khỏe',30,CREAM,True)
 card(d,x,y+58,w,185,'PH33 · Mở đợt từ lượt khám')
 field(d,x+18,y+104,290,'ID lượt khám','1',True);field(d,x+330,y+104,535,'Nội dung','DEMO theo dõi');btn(d,x+18,y+193,'Mở đợt',True)
 card(d,x,y+260,w,246,'Liên kết lịch theo dõi')
 field(d,x+18,y+304,285,'ID đợt','1');field(d,x+327,y+304,285,'Ngày lịch',J['followup_due']);field(d,x+635,y+304,230,'Ghi chú','DEMO lịch')
 btn(d,x+18,y+385,'Lập lịch theo dõi',True);table(d,x+18,y+438,w-36,['ID lịch','Mã đợt','Ngày','Trạng thái'],[['1','1',J['followup_due'],'Đã lập lịch']])
make_frame('06 / PH27 · PH33','Liên thông hồ sơ',['Mở PH27 để xem hồ sơ theo ID lượt.','Tại PH33 tạo đợt theo dõi từ lượt khám đã có.','Lập lịch và liên kết lượt tái khám khi thực hiện mô phỏng.'],'Mỗi lượt chỉ thuộc một đợt và phải cùng mã hồ sơ. Chốt hành chính không đồng nghĩa khỏi bệnh.','PH33',follow,13)
def ref(d,x,y,w,h,im):
 text(d,(x,y),'Chuyển tuyến và lịch sử',30,CREAM,True)
 card(d,x,y+55,w,185,'PH12 · Tạo phiếu chuyển tuyến nháp')
 field(d,x+18,y+98,180,'ID lượt','1');field(d,x+214,y+98,310,'Nơi nhận DEMO','DEMO-TUYENTREN');field(d,x+540,y+98,335,'Lý do','DEMO cần đánh giá')
 btn(d,x+18,y+185,'Tạo nháp',True)
 card(d,x,y+256,w,249,'PH35 · Lịch sử chuyển tuyến')
 for i,(a,b) in enumerate([('Nháp','draft'),('Đã gửi mô phỏng','simulated_sent'),('Đã nhận mô phỏng','simulated_received')]):
  xx=x+17+i*288;box(d,xx,y+318,270,61,'#50665b' if i==1 else INNER,GOLD if i==1 else LINE,8,2);text(d,(xx+14,y+336),a,17,GREEN if i<2 else MUTED,True)
 text(d,(x+18,y+401),'Phiếu #1 · Trạng thái trong lần diễn tập: đã gửi mô phỏng',17,GREEN,True)
 btn(d,x+18,y+448,'Xem lịch sử',True)
make_frame('07 / PH12 · PH35','Theo dõi chuyển tuyến',['Tạo phiếu nháp từ ID lượt khám.','Mở PH35 kiểm tra lịch sử, trạng thái nguồn.','Ghi nhận gửi / nhận mô phỏng theo thứ tự.'],'Phần mềm không tự gửi hồ sơ tới tuyến trên và không thay thế quy trình liên lạc cấp cứu hoặc chuyển viện thực tế.','PH35',ref,13)
def dav(d,x,y,w,h,im):
 text(d,(x,y),'Kho DAV toàn quốc',30,CREAM,True)
 card(d,x,y+54,w,152,'Tra cứu')
 field(d,x+18,y+101,360,'Tên / thành phần / số đăng ký','paracetamol',True);field(d,x+397,y+101,325,'Tên cơ sở sản xuất','(tất cả)');btn(d,x+740,y+128,'Tra cứu',True,130)
 card(d,x,y+222,w,286,f"{J['national']['total']} dòng chứng cứ phù hợp · trích 2 dòng")
 rows=[[r['trade_name'],r['composition'],r['registration_id'],r['document']] for r in J['national']['rows']]
 table(d,x+15,y+272,w-30,['Biệt dược','Thành phần nguyên văn','Số ĐK','Quyết định'],rows,[1.4,1.5,1.4,1.5])
 para(d,x+18,y+404,'Nguồn DAV lịch sử; cần đối chiếu hiệu lực, thu hồi và từng lô. Không xác nhận thuốc thay thế hoặc khả năng cung ứng.',17,RED,maxw=w-36)
make_frame('08 / PH23 · PH24','Tra cứu thuốc Việt Nam',['Nhập tên thuốc, thành phần hoặc số đăng ký.','Có thể lọc tên cơ sở sản xuất và Dược quân đội.','Mở dòng chứng cứ để xem quyết định, số cũ/mới và nguồn.'],'Kho có 13.337 dòng chứng cứ lịch sử. Kết quả tìm mẫu được lấy từ SQLite thật; không dùng làm chỉ định hoặc quyết định mua/cấp thuốc.','PH23',dav,15)
def ingredient(d,x,y,w,h,im):
 text(d,(x,y),'Đối soát thành phần',30,CREAM,True)
 card(d,x,y+54,w,150,'PH37 · Tìm theo thành phần')
 field(d,x+18,y+96,350,'Tên / thành phần / số ĐK','paracetamol',True);field(d,x+387,y+96,350,'Trạng thái','Ứng viên chuỗi đơn giản');btn(d,x+751,y+124,'Tìm',True,120)
 card(d,x,y+222,w,274,f"{J['ingredients']['total']} dòng phù hợp · trích 2 dòng")
 rows=[[r['trade_name'],r['composition'],r['parts'][0]['name_literal'],r['parts'][0]['strength_literal'],'Chưa xác minh'] for r in J['ingredients']['rows']]
 table(d,x+15,y+269,w-30,['Biệt dược','Nguyên văn','Ứng viên','Hàm lượng literal','Thẩm định'],rows,[1.3,1.4,1.1,1.1,1.1])
 para(d,x+18,y+410,'Ứng viên tách chuỗi, không quy đổi liều, không xác nhận tương đương điều trị.',17,RED,maxw=w-36)
make_frame('09 / PH37','Kiểm tra thành phần thuốc',['Lọc ứng viên tách chuỗi hoặc dữ liệu cần kiểm tra thủ công.','Đọc nguyên văn hoạt chất, hàm lượng và số đăng ký.','Đối chiếu với nguồn DAV; không tự suy ra tương đương.'],'7.994 ứng viên chuỗi thành phần từ 6.636 dòng chứng cứ; 6.701 dòng còn cần rà soát thủ công.','PH37',ingredient,13)
def stock(d,x,y,w,h,im):
 text(d,(x,y),'Quản lý tủ thuốc và kiểm đếm',28,CREAM,True)
 card(d,x,y+54,w,244,'PH06 · Nhập lô mô phỏng')
 field(d,x+18,y+96,410,'Số GPLH',J['lot']['reg'],True);field(d,x+445,y+96,410,'Lô DEMO',J['lot']['lot'])
 field(d,x+18,y+176,260,'Hạn dùng',J['lot']['expiry']);field(d,x+296,y+176,260,'Số lượng','20');field(d,x+574,y+176,281,'Đơn vị','hộp')
 btn(d,x+18,y+252,'Nhập lô',True)
 card(d,x,y+315,w,188,'PH34 · Kiểm đếm tồn')
 table(d,x+16,y+363,w-32,['ID lô','Lô','Tồn sổ','Kiểm đếm','Lệch'],[['1','DEMO-L01','20','20','0']],[1,1.7,1,1.4,1])
 tag(d,x+20,y+458,'Bản kiểm #1 · Chưa thay đổi tồn')
make_frame('10 / PH06 · PH34','Quản lý tủ thuốc',['Nhập lô DEMO có số đăng ký, hạn và đơn vị.','Tại PH34 rà soát hạn dùng và ghi kiểm đếm.','Đối chiếu chênh lệch; lưu bản kiểm để rà soát độc lập.'],'Dữ liệu lô và số lượng là mô phỏng; kiểm đếm không tự sửa tồn hoặc xác nhận cấp phát.','PH06',stock,15)
def req(d,x,y,w,h,im):
 text(d,(x,y),'Yêu cầu kho liên thông',30,CREAM,True)
 card(d,x,y+53,w,250,'PH29 · Tạo yêu cầu mô phỏng')
 field(d,x+18,y+100,238,'ID lượt','1');field(d,x+273,y+100,370,'Số ĐK',J['lot']['reg']);field(d,x+660,y+100,200,'SL yêu cầu','2')
 field(d,x+18,y+180,842,'Lý do','DEMO diễn tập quy trình kho');btn(d,x+18,y+258,'Tạo yêu cầu',True)
 card(d,x,y+320,w,186,'Tách người lập / rà soát / cấp phát')
 table(d,x+16,y+371,w-32,['ID yêu cầu','ID lượt','Trạng thái','Người lập'],[['1','1','Nháp','DEMO-MEDIC']])
 para(d,x+18,y+456,'Cần tài khoản khác người lập để rà soát / cấp phát mô phỏng.',17,RED,maxw=w-36)
make_frame('11 / PH29','Liên kết yêu cầu kho',['Chọn lượt khám rồi tạo yêu cầu kho DEMO.','Người quản lý kho rà soát lô phù hợp và tồn.','Tách người lập và người rà soát; kiểm tra nhật ký.'],'Luồng giữ số lượng và giao dịch theo chứng cứ. Không tạo đơn thuốc hoặc cấp phát thật.','PH29',req,12)
def camera(d,x,y,w,h,im):
 text(d,(x,y),'Camera da liễu – thử nghiệm',30,CREAM,True)
 card(d,x,y+56,w,442,'PH09 · Camera thử nghiệm cục bộ')
 para(d,x+17,y+98,'☑ Tôi chỉ sử dụng vật mẫu, ảnh tổng hợp không định danh.',17,CREAM,maxw=w-36)
 btn(d,x+17,y+137,'Mở camera',False);btn(d,x+193,y+137,'Chụp khung hình',False);btn(d,x+430,y+137,'Xóa ảnh / tắt camera',True)
 box(d,x+18,y+201,315,204,'#080808',LINE,8);text(d,(x+34,y+215),'Ảnh tổng hợp tối',16,MUTED)
 for i in range(16):
  xx=x+365+(i%4)*119;yy=y+201+(i//4)*51;box(d,xx,yy,110,43,'#6b4c37',GOLD,5);text(d,(xx+11,yy+10),'Cờ kỹ thuật',15,CREAM)
 para(d,x+17,y+420,'Cảnh báo: vùng ảnh tối và thiếu chi tiết (kết quả từ mô hình QA V2.6).',18,RED,True,maxw=w-36)
 btn(d,x+17,y+458,'Bảng kiểm PH26');btn(d,x+230,y+458,'Thư viện PH36')
make_frame('12 / PH09 · PH26 · PH36','Sử dụng Camera an toàn',['Chỉ dùng vật mẫu hoặc ảnh tổng hợp; xác nhận trước khi mở camera.','Chụp/chọn ảnh và đọc cờ lỗi kỹ thuật.','Xóa ảnh, tắt camera; tham khảo bảng kiểm và thư viện.'],'AI chẩn đoán bệnh da vẫn bị khóa. Camera giữ ảnh mẫu cục bộ và chỉ kiểm tra lỗi ảnh, không xác nhận bệnh hay mức độ tổn thương.','PH09',camera,15)
def report(d,x,y,w,h,im):
 text(d,(x,y),'Trung tâm văn bản',30,CREAM,True)
 card(d,x,y+55,w,264,'PH28 · Lập bản chốt văn bản nội bộ')
 field(d,x+17,y+96,440,'Loại văn bản','PHIẾU TỔNG HỢP LƯỢT KHÁM');field(d,x+475,y+96,180,'ID nguồn','1');field(d,x+674,y+96,183,'Số nháp','…/…')
 field(d,x+17,y+177,440,'Đơn vị lập','DEMO Ban CHQS phường X',True);field(d,x+475,y+177,382,'Địa danh','Phường X')
 btn(d,x+17,y+259,'Tạo bản chốt',True)
 card(d,x,y+337,w,168,'Bản chốt #1 · DRAFT')
 btn(d,x+17,y+398,'Tải Word DOCX',True);btn(d,x+233,y+398,'Tải Excel XLSX');btn(d,x+450,y+398,'Tải bản in HTML/PDF')
 text(d,(x+17,y+461),'03 định dạng đã xuất và kiểm tra SHA-256 trong lượt DEMO.',17,GREEN,True)
make_frame('13 / PH28 · PH30 · PH31','Xuất sổ và văn bản',['Chọn loại văn bản, ID nguồn hoặc kỳ báo cáo.','Kiểm tra thông tin mặc định từ PH38 rồi tạo bản chốt.','Tải DOCX, XLSX hoặc HTML; mở HTML để in PDF.'],'Bản chốt không sửa trực tiếp; PH30 lập sổ, PH31 đối soát kỳ. Mẫu DEMO chưa nghiệm thu thể thức văn bản ngành.','PH28',report,15)
def backup(d,x,y,w,h,im):
 text(d,(x,y),'Sao lưu và phục hồi',30,CREAM,True)
 card(d,x,y+57,w,184,'PH32 · Sao lưu ngoại tuyến')
 btn(d,x+18,y+110,'Tạo bản sao lưu',True);btn(d,x+250,y+110,'Xác minh');btn(d,x+438,y+110,'Phục hồi thành bản sao')
 box(d,x+18,y+170,w-36,46,'#354f43',GREEN,7);text(d,(x+33,y+181),'Đã xác minh SHA-256 và toàn vẹn SQLite của bản sao DEMO',18,GREEN,True)
 card(d,x,y+257,w,220,'Kết thúc công việc')
 table(d,x+18,y+306,w-36,['Việc kiểm tra','Trạng thái'],[['Kiểm tra bản nháp / sổ','Rà soát'],['Sao lưu cục bộ','Đã xác minh'],['Dừng ứng dụng ở PH20','Thao tác thủ công']],[2.4,1.4])
make_frame('14 / PH32 · PH20','Sao lưu và kết thúc',['Quản trị chọn Tạo bản sao lưu, sau đó Xác minh.','Phục hồi thành tệp riêng để tránh ghi đè dữ liệu đang dùng.','Dừng ứng dụng ở PH20 và đóng thẻ trình duyệt.'],'Không gửi bản sao lưu lên GitHub hoặc dịch vụ mạng. SQLite chưa mã hóa ở mức ứng dụng; bảo vệ thư mục dữ liệu trên máy.','PH32',backup,14)
def last(d,x,y,w,h,im):
 text(d,(x,y),'Quân y số · Ban CHQS phường X',30,CREAM,True)
 for i,(a,b) in enumerate([('39 phân hệ','Điều hành, hồ sơ, kho, bệnh học, văn bản'),('13.337 chứng cứ DAV','Dữ liệu lịch sử; cần kiểm nguồn hiện hành'),('100% offline ở runtime','Loopback + SQLite, không có API mạng khám bệnh'),('Camera QA','Chỉ ảnh mẫu, không chẩn đoán')]):
  xx=x+(i%2)*450;yy=y+71+(i//2)*145;card(d,xx,yy,435,128,a);para(d,xx+16,yy+51,b,18,MUTED,maxw=400)
 card(d,x,y+377,w,112,'Bắt đầu với dữ liệu mô phỏng');para(d,x+17,y+423,'Cấu hình đơn vị → Điều hành ngày → Hồ sơ → Kho → Văn bản → Sao lưu',19,GOLD,True,maxw=w-32)
make_frame('15 / Tổng kết','Quy trình sử dụng',['Bắt đầu từ PH38 và PH39.','Dùng hồ sơ DEMO để thực hành nghiệp vụ.','Kiểm tra dữ liệu, bản chốt và backup trước khi kết thúc.'],'Kết thúc hướng dẫn. Phiên bản này là bản kỹ thuật DEMO, chưa kiểm định lâm sàng và chưa chạy trên Mac M1 thật.','PH01',last,10)
def srt_time(t):
 n=int(round(t*1000));h,n=divmod(n,3600000);m,n=divmod(n,60000);s,n=divmod(n,1000);return f'{h:02}:{m:02}:{s:02},{n:03}'
with tempfile.TemporaryDirectory() as td:
 p=Path(td);clips=[];srt=[];t=0
 for i,(im,dur,caption) in enumerate(scenes):
  png=p/f'{i:02}.png';im.save(png);clip=p/f'{i:02}.mp4'
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-i',str(png),'-t',str(dur),'-vf','fps=24,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','21','-threads','2','-movflags','+faststart',str(clip)],check=True);clips.append(clip)
  srt.append(f'{i+1}\n{srt_time(t)} --> {srt_time(t+dur)}\n{caption}\n');t+=dur
  if i in (0,2,3,7,11,12):im.save(OUT.parent/f'preview_{i:02}.png')
  print(f'Frame {i+1}/{len(scenes)} {dur}s',flush=True)
 con=p/'concat.txt';con.write_text(''.join(f"file '{x}'\n" for x in clips))
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(con),'-c','copy','-movflags','+faststart',str(OUT)],check=True)
 OUT.with_suffix('.srt').write_text('\n'.join(srt),encoding='utf-8')
 print('PASS',len(scenes),'chapters',t,'seconds',OUT)
