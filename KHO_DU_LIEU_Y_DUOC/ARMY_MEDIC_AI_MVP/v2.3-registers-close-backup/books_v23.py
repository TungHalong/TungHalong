"""V2.3 synthetic registers and period evidence. Not statutory medical forms."""
import json,base64,hashlib,re
from datetime import datetime
import linkage_v22 as L
import reports_v22 as R
import book_formats_v23 as F
VERSION='AM23-register-1.0'
MAX_ROWS=2400
TYPES={
 'VISITS':('SỔ THEO DÕI KHÁM BỆNH','clinical',['ID lượt','Mã DEMO','Ngày giờ UTC','Số phiếu','Số yêu cầu kho'],[1,1.45,2.2,1,1]),
 'EVENTS':('SỔ GHI NHẬN SỰ KIỆN LÂM SÀNG MÔ PHỎNG','clinical',['ID','ID lượt','Loại','Thời điểm ghi UTC','Người ghi'],[1,1,1.6,2.3,1.7]),
 'REFERRALS':('SỔ THEO DÕI PHIẾU CHUYỂN TUYẾN','clinical',['ID','ID lượt','Ngày lập UTC','Nơi nhận DEMO','Trạng thái tại chốt'],[.7,.8,1.8,2.2,1.5]),
 'HANDOVER':('SỔ THEO DÕI BÀN GIAO HỒ SƠ','clinical',['ID sự kiện','ID bản','ID lượt','Phiên bản','Ngày giờ UTC','Trạng thái','Người ghi'],[.8,.8,.8,.9,1.5,1.5,1.5]),
 'MOVEMENTS':('SỔ NHẬP XUẤT THUỐC MÔ PHỎNG','stock',['ID giao dịch','Số ĐK','Mã lô','ĐVT','Ngày giờ UTC','Biến động'],[1,1.55,1.5,.8,2.1,1]),
 'BALANCE':('SỔ TỔNG HỢP TỒN KHO THEO KỲ MÔ PHỎNG','stock',['ID lô','Số ĐK','Mã lô','ĐVT','Đầu kỳ','Nhập kỳ','Xuất kỳ','Cuối kỳ'],[.7,1.5,1.4,.8,.8,.8,.8,.8]),
 'SUPPLY_EVENTS':('SỔ NHẬT KÝ YÊU CẦU VÀ CẤP PHÁT MÔ PHỎNG','stock',['ID sự kiện','ID yêu cầu','Số ĐK','SL yêu cầu','Ngày giờ UTC','Trạng thái','ID biến động'],[.9,.9,1.5,1,1.8,1.7,1]),
 'FLAGS':('SỔ TỔNG HỢP BẢNG KIỂM DẤU HIỆU MÔ PHỎNG','clinical',['Ngày VN','Lượt','Có cờ yes','Không có yes; có unknown','Tất cả no','Không hợp lệ'],[1.4,1,1.2,2.5,1,1.5]),
}
ROLE_TYPES={'admin':set(TYPES),'medic':{k for k,v in TYPES.items() if v[1]=='clinical'},'reviewer':{k for k,v in TYPES.items() if v[1]=='clinical'},'pharmacy':{k for k,v in TYPES.items() if v[1]=='stock'}}
BOOK_ACTIONS={'book_create_v23','book_read_v23','book_review_v23','book_export_v23'}
CLOSE_ACTIONS={'period_check_v23','period_close_v23','period_read_v23'}
ACTIONS=BOOK_ACTIONS|CLOSE_ACTIONS
ROLE_ACTIONS={'admin':ACTIONS,'medic':BOOK_ACTIONS-{'book_review_v23'},'reviewer':BOOK_ACTIONS,'pharmacy':BOOK_ACTIONS}
SCHEMA="""
CREATE TABLE IF NOT EXISTS books23(
 id INTEGER PRIMARY KEY, op_key TEXT UNIQUE NOT NULL, request_digest TEXT NOT NULL,
 kind TEXT NOT NULL, start TEXT NOT NULL, end TEXT NOT NULL, version INTEGER NOT NULL CHECK(version>0),
 supersedes INTEGER UNIQUE REFERENCES books23(id), payload TEXT NOT NULL, digest TEXT NOT NULL,
 source_digest TEXT NOT NULL, creator TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(kind,start,end,version));
CREATE TABLE IF NOT EXISTS book_reviews23(book INTEGER PRIMARY KEY REFERENCES books23(id),actor TEXT NOT NULL,note TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS period_closes23(id INTEGER PRIMARY KEY,op_key TEXT UNIQUE NOT NULL,start TEXT NOT NULL,end TEXT NOT NULL,
 version INTEGER NOT NULL,supersedes INTEGER UNIQUE REFERENCES period_closes23(id),payload TEXT NOT NULL,digest TEXT NOT NULL,creator TEXT NOT NULL,created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,UNIQUE(start,end,version));
CREATE INDEX IF NOT EXISTS books23_scope ON books23(kind,start,end,id);
"""
def setup(c):
 c.executescript(SCHEMA)
 for t in ('books23','book_reviews23','period_closes23'):
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'immutable V23'); END")
def role_ok(role,k):
 if k not in ROLE_TYPES.get(role,set()):raise PermissionError('Không có quyền loại sổ')
def template(k):
 t,domain,h,w=TYPES[k]
 p={'template_version':VERSION,'kind':k,'title':t,'domain':domain,'headers':h,'widths':w,'authority':'DEMO - tham chiếu NĐ 30/2020/NĐ-CP, chưa có mẫu chuyên ngành được duyệt'}
 return {**p,'sha256':L.sha(p)}
def query(c,sql,args):
 r=c.execute(sql+' LIMIT ?',(*args,MAX_ROWS+1)).fetchall()
 L.require(len(r)<=MAX_ROWS,'Quá 2.400 dòng; chia kỳ, không cắt bỏ dữ liệu')
 return [list(x) for x in r]
def source(c,k,a,b):
 ab=(a,b)
 if k=='VISITS':
  rows=query(c,"SELECT v.id,v.patient,v.created,(SELECT count(*) FROM referrals r WHERE r.visit=v.id),(SELECT count(*) FROM case_supply22 s WHERE s.visit=v.id) FROM visits v WHERE date(v.created,'+7 hours') BETWEEN ? AND ? ORDER BY v.created,v.id",ab)
  note='Lượt lập trong kỳ; số liên kết tại thời điểm tạo sổ (có thể tăng sau kỳ).'
 elif k=='EVENTS':
  rows=query(c,"SELECT id,visit,kind,created,actor FROM clinical_events15 WHERE date(created,'+7 hours') BETWEEN ? AND ? ORDER BY created,id",ab)
  note='Lọc ngày ghi vào hệ thống, không phải thời điểm quan sát; xem chi tiết tại hồ sơ lượt. Không xuất nội dung bệnh.'
 elif k=='REFERRALS':
  rows=query(c,"SELECT id,visit,created,destination,state FROM referrals WHERE date(created,'+7 hours') BETWEEN ? AND ? ORDER BY created,id",ab)
  note='Phiếu lập trong kỳ; trạng thái hiện tại tại thời điểm tạo sổ, không phải lịch sử cuối kỳ.'
 elif k=='HANDOVER':
  rows=query(c,"SELECT e.id,h.id,h.visit,h.version,e.created,e.state,e.actor FROM handover_events15 e JOIN handovers15 h ON h.id=e.handover WHERE date(e.created,'+7 hours') BETWEEN ? AND ? ORDER BY e.created,e.id",ab)
  note='Sự kiện chuyển trạng thái ghi trong kỳ; không cộng như số người bệnh.'
 elif k=='MOVEMENTS':
  rows=query(c,"SELECT m.id,l.reg,l.lot,l.unit,m.at,m.delta FROM movements m JOIN lots l ON l.id=m.lot_id WHERE date(m.at,'+7 hours') BETWEEN ? AND ? ORDER BY m.at,m.id",ab)
  note='Mỗi dòng là một biến động sổ mô phỏng; số âm là xuất/giảm; không cộng số lượng giữa các ĐVT.'
 elif k=='BALANCE':
  rows=query(c,"""SELECT l.id,l.reg,l.lot,l.unit,
   SUM(CASE WHEN date(m.at,'+7 hours')<? THEN m.delta ELSE 0 END),
   SUM(CASE WHEN date(m.at,'+7 hours')>=? AND m.delta>0 THEN m.delta ELSE 0 END),
   SUM(CASE WHEN date(m.at,'+7 hours')>=? AND m.delta<0 THEN -m.delta ELSE 0 END),SUM(m.delta)
   FROM lots l JOIN movements m ON m.lot_id=l.id WHERE date(m.at,'+7 hours')<=? GROUP BY l.id ORDER BY l.id""",(a,a,a,b))
  note='Tồn theo sổ đến hết ngày VN; đầu + nhập - xuất = cuối; không phải kiểm đếm vật chất; chỉ lô có biến động đến cuối kỳ.'
 elif k=='SUPPLY_EVENTS':
  rows=query(c,"SELECT h.id,s.id,s.reg,s.qty,h.created,h.state,h.movement FROM supply_history22 h JOIN case_supply22 s ON s.id=h.request WHERE date(h.created,'+7 hours') BETWEEN ? AND ? ORDER BY h.created,h.id",ab)
  note='Sự kiện theo thời điểm ghi; nhiều sự kiện có thể thuộc một yêu cầu; không phải đơn thuốc.'
 elif k=='FLAGS':
  raw=query(c,"SELECT date(created,'+7 hours'),flags FROM visits WHERE date(created,'+7 hours') BETWEEN ? AND ? ORDER BY created,id",ab)
  by={}
  for day,flag in raw:
   z=by.setdefault(day,[0,0,0,0,0]);z[0]+=1
   try:
    d=json.loads(flag)
    valid=type(d)==dict and set(d)==set(R.FLAG_LABELS) and all(v in ('yes','no','unknown') for v in d.values())
   except (TypeError,ValueError):valid=False
   if not valid:z[4]+=1
   elif 'yes' in d.values():z[1]+=1
   elif 'unknown' in d.values():z[2]+=1
   else:z[3]+=1
  rows=[[day,*z] for day,z in sorted(by.items())]
  note='Phân nhóm loại trừ lẫn nhau theo cờ do người dùng nhập; không phải chẩn đoán, mức độ bệnh hoặc kết luận an toàn.'
 else:raise ValueError('Sổ không tồn tại')
 return {'kind':k,'start':a,'end':b,'rows':rows,'template_sha256':template(k)['sha256'],'note':note}
def metadata(m):
 L.fields(m,{'parent','agency','place','number','sign_role','recipient'})
 out={k:L.txt(m,k,100 if k in ('parent','agency','recipient') else 60) for k in m}
 for k in ('parent','agency','recipient'):L.require(out[k].startswith('DEMO'),'Chỉ tên đơn vị DEMO')
 L.require(out['number']=='…/…' or re.fullmatch(r'DEMO-[A-Z0-9/-]{1,35}',out['number']),'Chỉ số DEMO')
 return out
def opkey(d):
 k=L.txt(d,'op_key',80);L.require(re.fullmatch(r'[A-Za-z0-9_-]{12,80}',k),'Mã thao tác sai');return k
def book_payload(k,a,b,src,m,actor,version,prev,note):
 t=template(k)
 rows=src['rows'];heads=t['headers'];widths=t['widths']
 # Data is immutable canonical source; visual groups are logical bundles, not guaranteed one print page.
 displayed=[]
 for row in rows:
  v=list(row)
  if k=='EVENTS':v[2]={'measurement':'Sinh hiệu','allergy':'Dị ứng','medication':'Thuốc đã khai'}.get(v[2],v[2])
  if k in ('REFERRALS','HANDOVER','SUPPLY_EVENTS'):
   ind={'REFERRALS':4,'HANDOVER':5,'SUPPLY_EVENTS':5}[k];v[ind]=R.state(v[ind])
  displayed.append(v)
 sections=[R.kv('Thông tin mở sổ',[('Mã mẫu',t['kind']),('Phiên bản mẫu',VERSION),('SHA-256 mẫu',t['sha256']),('Lần chốt',version),('Thay cho bản ID',prev),('Lý do',note),('Số dòng dữ liệu',len(rows)),('Quy ước','Ngày Việt Nam UTC+7; giờ trong bảng gốc UTC.'),('Phạm vi',src['note']),('SHA-256 nguồn',L.sha(src))])]
 for start in range(0,max(1,len(rows)),40):
  label=f'Phần dữ liệu {start//40+1:03d} · dòng {start+1}–{min(start+40,len(rows))}' if rows else 'Phần dữ liệu · không phát sinh'
  sections.append(R.sec(label,heads,displayed[start:start+40],widths))
 return {'schema':'AM23/BOOK/1','kind':k,'title':t['title'],'scope':{'start':a,'end':b},'meta':m,'creator':actor,'created_vn':R.local_time(),'sections':sections,'ref_prefix':'AM23','book':{'template':t,'revision':version,'supersedes':prev,'row_count':len(rows),'source_digest':L.sha(src),'note':note},'notice':'DỰ THẢO NỘI BỘ - DỮ LIỆU DEMO. Không phải sổ quân y chính thức, không dùng điều trị/cấp thuốc thực tế.'}
def load(c,i,role):
 r=c.execute('SELECT * FROM books23 WHERE id=?',(i,)).fetchone();L.require(r,'Không có bản sổ');role_ok(role,r['kind']);p=json.loads(r['payload'])
 L.require(L.sha(p)==r['digest'] and p['book']['source_digest']==r['source_digest'] and p['kind']==r['kind'] and p['scope']=={'start':r['start'],'end':r['end']} and p['book']['revision']==r['version'] and p['book']['supersedes']==r['supersedes'] and p['creator']==r['creator'],'Bản sổ không khớp mã băm/siêu dữ liệu')
 return dict(r),p
def overview(c,role,q=''):
 kinds=sorted(ROLE_TYPES.get(role,set()));marks=','.join('?' for _ in kinds)
 if not kinds:raise PermissionError('Không có quyền đọc sổ')
 return {'types':[template(k) for k in kinds],'books':L.rows(c,f"""SELECT b.id,b.kind,b.start,b.end,b.version,b.supersedes,b.creator,b.digest,b.created,CASE WHEN r.book IS NULL THEN 'draft' ELSE 'reviewed' END AS state FROM books23 b LEFT JOIN book_reviews23 r ON r.book=b.id WHERE b.kind IN ({marks}) ORDER BY b.id DESC LIMIT 200""",kinds),'limit':MAX_ROWS,'notice':'Sổ mô phỏng có bìa, các phần dữ liệu, lần chốt và phiên bản mẫu. Không phải biểu mẫu chính thức.'}
def check_period(c,a,b):
 checks=[]
 for k in TYPES:
  src=source(c,k,a,b);h=L.sha(src)
  r=c.execute("SELECT b.*,v.actor AS reviewer FROM books23 b LEFT JOIN book_reviews23 v ON v.book=b.id WHERE kind=? AND start=? AND end=? ORDER BY version DESC LIMIT 1",(k,a,b)).fetchone()
  status='missing';i=None;digest=None
  if r:
   i=r['id'];digest=r['digest'];load(c,i,'admin')
   status='drift' if r['source_digest']!=h else 'unreviewed' if not r['reviewer'] else 'ok'
  checks.append({'kind':k,'rows':len(src['rows']),'book':i,'digest':digest,'source_digest':h,'state':status})
 recon=L.reconcile(c)
 return {'start':a,'end':b,'checks':checks,'stock_reconciliation':recon,'ready':all(x['state']=='ok' for x in checks) and recon['ok'],'notice':'Chốt bằng chứng theo kỳ, không khóa toàn bộ nguồn. Kiểm tra lại có thể báo thay đổi. Đối chiếu tồn hiện tại không phải kiểm kê vật chất.'}
def close_overview(c):
 return {'closes':L.rows(c,'SELECT id,start,end,version,supersedes,digest,creator,created FROM period_closes23 ORDER BY id DESC LIMIT 100'),'notice':'Chỉ quản trị viên; đủ 8 sổ đúng kỳ, đã rà soát độc lập và không lệch dữ liệu mới được chốt.'}
def process(c,action,d,actor,role):
 if action not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Không có quyền')
 if action=='book_create_v23':
  L.fields(d,{'kind','start','end','meta','op_key','supersedes','note'})
  k=d['kind'];L.require(k in TYPES,'Loại sổ sai');role_ok(role,k);a,b=R.period(d);m=metadata(d['meta']);key=opkey(d);note=L.txt(d,'note',200);L.require(note.startswith('DEMO'),'Lý do DEMO')
  prev=d['supersedes'];L.require(prev is None or type(prev)==int and prev>0,'Mã bản trước sai')
  material={'kind':k,'a':a,'b':b,'meta':m,'supersedes':prev,'note':note,'actor':actor};req=L.sha(material)
  old=c.execute('SELECT id,request_digest,digest FROM books23 WHERE op_key=?',(key,)).fetchone()
  if old:
   L.require(old['request_digest']==req,'Khóa thao tác đã dùng nội dung khác');return {'id':old['id'],'digest':old['digest'],'replay':True}
  latest=c.execute('SELECT id,version FROM books23 WHERE kind=? AND start=? AND end=? ORDER BY version DESC LIMIT 1',(k,a,b)).fetchone()
  L.require((not latest and prev is None) or (latest and prev==latest['id']),'Cần chỉ định đúng bản mới nhất để tạo bản sửa')
  v=1 if not latest else latest['version']+1;src=source(c,k,a,b);p=book_payload(k,a,b,src,m,actor,v,prev,note);raw=L.canon(p);L.require(len(raw.encode())<=3_000_000,'Sổ quá lớn, chia kỳ');h=L.sha(p)
  i=c.execute('INSERT INTO books23(op_key,request_digest,kind,start,end,version,supersedes,payload,digest,source_digest,creator) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(key,req,k,a,b,v,prev,raw,h,L.sha(src),actor)).lastrowid
  return {'id':i,'digest':h,'version':v,'rows':len(src['rows'])}
 if action in BOOK_ACTIONS:
  i=L.num(d,'id');r,p=load(c,i,role)
  if action=='book_read_v23':
   L.fields(d,{'id'});review=c.execute('SELECT actor,note,created FROM book_reviews23 WHERE book=?',(i,)).fetchone()
   return {'id':i,'payload':p,'digest':r['digest'],'review':dict(review) if review else None,'current_source_matches':r['source_digest']==L.sha(source(c,r['kind'],r['start'],r['end']))}
  if action=='book_review_v23':
   L.fields(d,{'id','note'});note=L.txt(d,'note',300);L.require(note.startswith('DEMO') and actor!=r['creator'],'Rà soát độc lập, ghi chú DEMO');L.require(r['source_digest']==L.sha(source(c,r['kind'],r['start'],r['end'])),'Nguồn đã đổi, lập phiên bản mới');c.execute('INSERT INTO book_reviews23(book,actor,note) VALUES(?,?,?)',(i,actor,note));return {'id':i,'state':'reviewed'}
  if action=='book_export_v23':
   L.fields(d,{'id','format'});fmt=d['format'];L.require(fmt in ('docx','xlsx','html'),'Định dạng sai');content,mime=F.render(p,i,r['digest'],fmt)
   return {'id':i,'filename':f'AM23-{i:06d}-{r["kind"]}.{fmt}','mime':mime,'base64':base64.b64encode(content).decode(),'sha256':hashlib.sha256(content).hexdigest(),'snapshot_sha256':r['digest']}
 if action=='period_check_v23':
  L.fields(d,{'start','end'});return check_period(c,*R.period(d))
 if action=='period_close_v23':
  L.fields(d,{'start','end','op_key','supersedes','note'});a,b=R.period(d);key=opkey(d);note=L.txt(d,'note',300);L.require(note.startswith('DEMO'),'Ghi chú DEMO');prev=d['supersedes'];L.require(prev is None or type(prev)==int and prev>0,'Mã chốt trước sai')
  req=L.sha({'a':a,'b':b,'prev':prev,'note':note,'actor':actor})
  old=c.execute('SELECT id,payload,digest FROM period_closes23 WHERE op_key=?',(key,)).fetchone()
  if old:
   L.require(L.sha(json.loads(old['payload']))==old['digest'] and json.loads(old['payload'])['request_digest']==req,'Khóa thao tác không khớp');return {'id':old['id'],'digest':old['digest'],'replay':True}
  L.require(b<=datetime.now(L.VN).date().isoformat(),'Không chốt kỳ kết thúc trong tương lai');ck=check_period(c,a,b);L.require(ck['ready'],'Còn sổ thiếu/chưa rà soát/thay đổi hoặc lỗi đối chiếu')
  latest=c.execute('SELECT id,version FROM period_closes23 WHERE start=? AND end=? ORDER BY version DESC LIMIT 1',(a,b)).fetchone()
  L.require((not latest and prev is None) or (latest and prev==latest['id']),'Chỉ định đúng bản chốt mới nhất')
  p={'schema':'AM23/CLOSE/1','evidence':ck,'request_digest':req,'supersedes':prev,'version':1 if not latest else latest['version']+1,'note':note,'actor':actor,'time_vn':R.local_time()};h=L.sha(p)
  i=c.execute('INSERT INTO period_closes23(op_key,start,end,version,supersedes,payload,digest,creator) VALUES(?,?,?,?,?,?,?,?)',(key,a,b,p['version'],prev,L.canon(p),h,actor)).lastrowid;return {'id':i,'digest':h,'state':'closed_evidence'}
 if action=='period_read_v23':
  L.fields(d,{'id'});i=L.num(d,'id');r=c.execute('SELECT * FROM period_closes23 WHERE id=?',(i,)).fetchone();L.require(r,'Không có bản chốt');p=json.loads(r['payload']);L.require(L.sha(p)==r['digest'],'Bản chốt sai mã băm');now=check_period(c,r['start'],r['end']);return {'id':i,'digest':r['digest'],'payload':p,'current_matches':L.sha(now)==L.sha(p['evidence']),'current':now}
 raise ValueError('Không hỗ trợ')
