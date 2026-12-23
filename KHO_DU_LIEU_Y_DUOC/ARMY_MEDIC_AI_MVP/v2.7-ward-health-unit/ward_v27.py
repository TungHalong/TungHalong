"""Local unit branding and administrative daily checklist for the V2.7 DEMO."""
import base64,binascii,datetime as dt,re,struct,unicodedata,zlib
import care_v24
DEFAULT={'app_name':'Quân y số','unit':'Ban CHQS phường X','parent':'Cơ quan cấp trên','place':'Phường X','recipient':'Cơ quan cấp trên','logo':'','revision':0}
NOTICE='Chỉ dữ liệu DEMO. Bảng công việc hành chính không phải lệnh điều trị, kết luận sức khỏe hay xác nhận nhiệm vụ thực tế.'
TASKS={
 'visit_log':('clinical','Đối chiếu sổ khám và mã hồ sơ','PH03'),
 'followup':('clinical','Rà soát lịch theo dõi đến hạn','PH33'),
 'referral':('clinical','Đối chiếu phiếu chuyển tuyến chưa nhận','PH35'),
 'skin':('clinical','Kiểm tra giới hạn an toàn Camera / bảng kiểm','PH09'),
 'expiry':('stock','Rà soát lô hết hạn và hạn gần','PH34'),
 'count':('stock','Đối chiếu tồn sổ với kiểm đếm','PH34'),
 'request':('stock','Rà soát yêu cầu kho chưa kết thúc','PH29'),
 'document':('records','Rà soát bản nháp văn bản và sổ','PH28'),
 'backup':('admin','Xác minh bản sao lưu cục bộ','PH32')}
DOMAINS={'admin':{'clinical','stock','records','admin'},'medic':{'clinical','records'},'pharmacy':{'stock','records'},'reviewer':{'clinical','stock','records'}}
ROLE_ACTIONS={'admin':{'ward_brand_save_v27','ward_day_v27','ward_task_v27'},'medic':{'ward_day_v27','ward_task_v27'},'pharmacy':{'ward_day_v27','ward_task_v27'},'reviewer':{'ward_day_v27'}}
ACTIONS=set.union(*ROLE_ACTIONS.values())
SCHEMA="""
CREATE TABLE IF NOT EXISTS ward_brand27(revision INTEGER PRIMARY KEY CHECK(revision>0),app_name TEXT NOT NULL,unit TEXT NOT NULL,parent TEXT NOT NULL,place TEXT NOT NULL,recipient TEXT NOT NULL,logo TEXT NOT NULL,actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS ward_tasks27(id INTEGER PRIMARY KEY,day TEXT NOT NULL,task TEXT NOT NULL,revision INTEGER NOT NULL CHECK(revision>0),state TEXT NOT NULL CHECK(state IN('pending','done','blocked')),actor TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(day,task,revision));
CREATE INDEX IF NOT EXISTS ward_tasks27_day ON ward_tasks27(day,task,revision);
"""
def require(x,m):
 if not x:raise ValueError(m)
def setup(c):
 c.executescript(SCHEMA)
 for table in ('ward_brand27','ward_tasks27'):
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {table}_{op.lower()}_lock BEFORE {op} ON {table} BEGIN SELECT RAISE(ABORT,'ward append-only DEMO'); END")
def clean_text(v,n):
 require(type(v)==str and len(v)<=n*2,'Văn bản không hợp lệ')
 v=unicodedata.normalize('NFC',v.strip())
 require(1<=len(v)<=n and not any(unicodedata.category(x).startswith('C') or x in '<>' for x in v),'Ký tự hoặc độ dài không hợp lệ')
 return v
def png_chunk(k,b):
 return struct.pack('>I',len(b))+k+b+struct.pack('>I',binascii.crc32(k+b)&0xffffffff)
def normalize_logo(s):
 """Accept only validated, small noninterlaced RGB(A) PNG. Rebuild chunks, remove metadata."""
 require(type(s)==str and len(s)<=720000,'Logo quá lớn')
 if not s:return ''
 try:b=base64.b64decode(s,validate=True)
 except (ValueError,binascii.Error):raise ValueError('Logo phải là PNG base64')
 require(b.startswith(b'\x89PNG\r\n\x1a\n') and len(b)<=540000,'Logo PNG không hợp lệ')
 pos=8;header=None;idats=[];ended=False;between=False
 while pos<len(b):
  require(pos+12<=len(b),'PNG thiếu dữ liệu')
  n=struct.unpack_from('>I',b,pos)[0];k=b[pos+4:pos+8];v=b[pos+8:pos+8+n];end=pos+12+n
  require(end<=len(b) and re.fullmatch(b'[A-Za-z]{4}',k) and (binascii.crc32(k+v)&0xffffffff)==struct.unpack_from('>I',b,pos+8+n)[0],'PNG sai CRC/cấu trúc')
  if header is None:
   require(k==b'IHDR' and n==13,'PNG thiếu IHDR')
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',v)
   require(1<=w<=320 and 1<=h<=320 and depth==8 and color in (2,6) and comp==filt==inter==0,'Logo PNG RGB/RGBA 8-bit, tối đa 320×320')
   header=v
  elif k==b'IDAT':
   require(not between and n>0,'IDAT không hợp lệ');idats.append(v)
  elif k==b'IEND':
   require(n==0 and idats and end==len(b),'PNG không kết thúc đúng');ended=True;break
  else:
   require(k in (b'sRGB',b'gAMA',b'cHRM',b'pHYs',b'iCCP',b'tEXt',b'iTXt',b'zTXt',b'bKGD',b'tIME',b'eXIf'),'PNG có chunk không được phép')
   if idats:between=True
  pos=end
 require(ended,'PNG thiếu IEND')
 stride=1+w*(4 if color==6 else 3);expected=h*stride
 try:
  z=zlib.decompressobj();raw=z.decompress(b''.join(idats),expected+1)
  require(z.eof and not z.unused_data and not z.unconsumed_tail and len(raw)==expected and all(raw[i]<=4 for i in range(0,len(raw),stride)),'PNG dữ liệu pixel không hợp lệ')
 except zlib.error:raise ValueError('PNG không giải nén được')
 clean=b'\x89PNG\r\n\x1a\n'+png_chunk(b'IHDR',header)+png_chunk(b'IDAT',zlib.compress(raw,6))+png_chunk(b'IEND',b'')
 require(len(clean)<=540000,'Logo vượt giới hạn')
 return base64.b64encode(clean).decode('ascii')
def brand(c):
 r=c.execute('SELECT revision,app_name,unit,parent,place,recipient,logo FROM ward_brand27 ORDER BY revision DESC LIMIT 1').fetchone()
 return dict(r) if r else dict(DEFAULT)
def save_brand(c,d,actor):
 require(set(d)=={'expected','app_name','unit','parent','place','recipient','logo'},'Sai trường cấu hình')
 old=brand(c);require(type(d['expected'])==int and d['expected']==old['revision'],'Cấu hình vừa thay đổi; tải lại')
 vals=[clean_text(d[k],n) for k,n in [('app_name',48),('unit',80),('parent',80),('place',55),('recipient',80)]]
 logo=old['logo'] if d['logo'] is None else normalize_logo(d['logo'])
 c.execute('INSERT INTO ward_brand27(revision,app_name,unit,parent,place,recipient,logo,actor) VALUES(?,?,?,?,?,?,?,?)',(old['revision']+1,*vals,logo,actor))
 return brand(c)
def day_arg(s):
 require(type(s)==str and re.fullmatch(r'\d{4}-\d{2}-\d{2}',s),'Ngày YYYY-MM-DD')
 d=dt.date.fromisoformat(s);require(dt.date(2020,1,1)<=d<=care_v24.today()+dt.timedelta(days=31),'Ngày ngoài phạm vi')
 return s
def task_latest(c,day,key):
 r=c.execute('SELECT revision,state,actor,created FROM ward_tasks27 WHERE day=? AND task=? ORDER BY revision DESC LIMIT 1',(day,key)).fetchone()
 return dict(r) if r else {'revision':0,'state':'pending','actor':'','created':''}
def day_view(c,role,day=''):
 require(role in DOMAINS,'Vai trò không hợp lệ')
 day=day_arg(str(care_v24.today()) if day=='' else day)
 today=str(care_v24.today())
 count=lambda q,args=():c.execute(q,args).fetchone()[0]
 metrics=[]
 def add(label,q,args,mod,context='Ngày chọn'):
  metrics.append({'label':label,'count':count(q,args),'module':mod,'context':context})
 if role in ('admin','medic','reviewer'):
  add('Lượt khám ghi trong ngày',"SELECT count(*) FROM visits WHERE date(created,'+7 hours')=?",(day,),'PH03')
  add('Phiếu chuyển chưa nhận',"SELECT count(*) FROM referrals WHERE state!='simulated_received'",(),'PH35','Hiện tại')
  add('Lịch theo dõi đến hạn / quá hạn',"SELECT count(*) FROM followups24 f WHERE f.due<=? AND NOT EXISTS(SELECT 1 FROM followup_resolutions24 r WHERE r.followup=f.id)",(today,),'PH33','Hiện tại')
 if role in ('admin','pharmacy'):
  add('Lô tồn đã hết hạn / đến hạn',"SELECT count(*) FROM lots WHERE qty>0 AND expiry<=?",(today,),'PH34','Hiện tại')
  add('Lô tồn hạn gần (30 ngày)',"SELECT count(*) FROM lots WHERE qty>0 AND expiry>? AND expiry<=date(?,'+30 days')",(today,today),'PH34','Hiện tại')
  add('Yêu cầu kho đang xử lý',"SELECT count(*) FROM case_supply22 s WHERE (SELECT state FROM supply_history22 h WHERE h.request=s.id ORDER BY id DESC LIMIT 1) IN ('draft','reviewed')",(),'PH29','Hiện tại')
 if role=='admin':add('Văn bản chưa rà soát','SELECT count(*) FROM reports22 r WHERE NOT EXISTS(SELECT 1 FROM report_reviews22 v WHERE v.report=r.id)',(),'PH28','Hiện tại')
 tasks=[{'key':k,'domain':dom,'label':label,'module':mod,**task_latest(c,day,k)} for k,(dom,label,mod) in TASKS.items() if dom in DOMAINS[role]]
 return {'day':day,'today':today,'tasks':tasks,'metrics':metrics,'editable':role!='reviewer','notice':NOTICE}
def task(c,d,actor,role):
 require(set(d)=={'day','task','expected','state'},'Sai trường công việc')
 day=day_arg(d['day']);k=d['task'];require(type(k)==str and k in TASKS,'Công việc không hợp lệ')
 if TASKS[k][0] not in DOMAINS[role]:raise PermissionError('Không có quyền nhóm công việc')
 old=task_latest(c,day,k);require(type(d['expected'])==int and d['expected']==old['revision'],'Công việc vừa thay đổi; tải lại')
 require(d['state'] in ('pending','done','blocked') and d['state']!=old['state'],'Trạng thái mới không hợp lệ')
 c.execute('INSERT INTO ward_tasks27(day,task,revision,state,actor) VALUES(?,?,?,?,?)',(day,k,old['revision']+1,d['state'],actor))
 return day_view(c,role,day)
def process(c,a,d,actor,role):
 if a not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Không có quyền')
 if a=='ward_brand_save_v27':return save_brand(c,d,actor)
 if a=='ward_day_v27':
  require(set(d)=={'day'},'Sai trường ngày');return day_view(c,role,d['day'])
 if a=='ward_task_v27':return task(c,d,actor,role)
 raise ValueError('Không hỗ trợ')
