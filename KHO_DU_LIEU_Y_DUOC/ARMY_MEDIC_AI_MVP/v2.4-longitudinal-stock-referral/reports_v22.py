"""Immutable DEMO report snapshots. Draft administrative layout, not official medical forms."""
import json,hashlib,re
from datetime import datetime,date
import linkage_v22 as L
import report_formats_v22 as F
TYPES={
 'EPISODE':('PHIẾU TỔNG HỢP ĐỢT THEO DÕI MÔ PHỎNG','episode'),
 'STOCK_COUNT':('BIÊN BẢN KIỂM ĐẾM TỒN THỰC TẾ MÔ PHỎNG','count'),
 'REFERRAL_HISTORY':('PHIẾU LỊCH SỬ CHUYỂN TUYẾN MÔ PHỎNG','referral'),
 'CASE':('PHIẾU TỔNG HỢP LƯỢT KHÁM','visit'),
 'VISIT_LOG':('SỔ THEO DÕI KHÁM BỆNH','period'),
 'REFERRAL':('PHIẾU TÓM TẮT CHUYỂN TUYẾN','referral'),
 'HANDOVER':('BIÊN BẢN BÀN GIAO HỒ SƠ','handover'),
 'STOCK':('BIÊN BẢN ĐỐI CHIẾU TỒN KHO','current'),
 'SUPPLY':('SỔ THEO DÕI YÊU CẦU VÀ CẤP PHÁT MÔ PHỎNG','period'),
 'ISSUE':('PHIẾU XÁC NHẬN CẤP PHÁT MÔ PHỎNG','request'),
 'PERIOD':('BÁO CÁO TÌNH HÌNH CÔNG TÁC QUÂN Y','period')}
CLINICAL={'EPISODE','REFERRAL_HISTORY','CASE','VISIT_LOG','REFERRAL','HANDOVER','PERIOD'}
LOGISTICS={'STOCK_COUNT','STOCK','SUPPLY','ISSUE'}
ROLE_TYPES={'admin':set(TYPES),'medic':CLINICAL,'reviewer':CLINICAL|{'STOCK_COUNT'},'pharmacy':LOGISTICS}
ACTIONS={'report_create_v22','report_read_v22','report_export_v22','report_review_v22'}
ROLE_ACTIONS={r:(ACTIONS if r in ('admin','reviewer') else ACTIONS-{'report_review_v22'}) for r in ROLE_TYPES}
SCHEMA="""
CREATE TABLE IF NOT EXISTS reports22(id INTEGER PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,
 digest TEXT NOT NULL, creator TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS report_reviews22(report INTEGER PRIMARY KEY REFERENCES reports22(id), actor TEXT NOT NULL,
 note TEXT NOT NULL, created TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE INDEX IF NOT EXISTS reports22_kind ON reports22(kind,id);
"""
def setup(c):
 c.executescript(SCHEMA)
 for t in ('reports22','report_reviews22'):
  for op in ('UPDATE','DELETE'):
   c.execute(f"CREATE TRIGGER IF NOT EXISTS {t}_{op.lower()}_lock BEFORE {op} ON {t} BEGIN SELECT RAISE(ABORT,'immutable report'); END")
def role_ok(role,kind):
 if kind not in ROLE_TYPES.get(role,set()):raise PermissionError('Không có quyền loại báo cáo')
def local_time():return datetime.now(L.VN).isoformat(timespec='seconds')
def period(d):
 a,b=d.get('start'),d.get('end')
 L.require(type(a)==type(b)==str and re.fullmatch(r'\d{4}-\d{2}-\d{2}',a) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',b),'Ngày ISO yyyy-mm-dd')
 start,end=date.fromisoformat(a),date.fromisoformat(b)
 L.require(0<=(end-start).days<=366,'Kỳ báo cáo tối đa 367 ngày; ngày bắt đầu <= ngày kết thúc')
 return a,b
def lines(c,q,args=()):
 a=c.execute(q+' LIMIT 401',args).fetchall();L.require(len(a)<=400,'Quá 400 dòng, chọn kỳ ngắn hơn. Không xuất thiếu.')
 return [list(x) for x in a]
def sec(title,heads,rows,widths=None):
 L.require(len(rows)<=400,'Quá 400 dòng, không xuất thiếu')
 L.require(all(len(r)==len(heads) for r in rows),'Bảng sai cấu trúc')
 return {'title':title,'headers':heads,'rows':rows,'widths':widths or [1]*len(heads)}
def kv(title,pairs):return sec(title,['Nội dung','Thông tin'],[list(x) for x in pairs],[1,3])
STATES={'draft':'Nháp','reviewed':'Đã rà soát','issued':'Đã ghi cấp phát mô phỏng','cancelled':'Đã hủy','rejected':'Đã từ chối','simulated_sent':'Đã gửi mô phỏng','simulated_received':'Đã nhận mô phỏng'}
FLAG_LABELS={'breathing':'Khó thở nghiêm trọng','consciousness':'Thay đổi ý thức/co giật','shock':'Dấu hiệu sốc/ngất','major_bleeding':'Chảy máu nhiều','rapid_deterioration':'Diễn biến xấu nhanh'}
def state(v):return STATES.get(v,v)
def flag_text(raw):
 try:
  flags=json.loads(raw)
  return '; '.join(FLAG_LABELS.get(k,k)+': '+{'yes':'Có','no':'Không','unknown':'Chưa rõ'}.get(v,str(v)) for k,v in flags.items())
 except (ValueError,TypeError,AttributeError):return 'Dữ liệu bảng kiểm không hợp lệ, cần đối soát'
def case_sections(c,i):
 x=L.dossier(c,i);v=x['visit'];p=x['patient']
 return [kv('I. Thông tin lượt khám',[('Mã hồ sơ',p['code']),('Nhóm',p['group_code']),('ID lượt khám',v['id']),('Thời điểm (UTC)',v['created']),('Dị ứng ghi nhận',p['allergies']),('Tiền sử ghi nhận',p['history']),('Triệu chứng mô phỏng',v['symptoms']),('Quan sát',v['observations']),('Bảng kiểm',flag_text(v['flags']))]),
 sec('II. Sự kiện ghi nhận',['ID','Loại','Thời điểm UTC','Nội dung ghi nhận'],[[z['id'],{'measurement':'Sinh hiệu','allergy':'Dị ứng','medication':'Thuốc đã khai'}.get(z['kind'],z['kind']),z['observed'],json.dumps(z['payload'],ensure_ascii=False)] for z in x['events']],[.6,1.1,1.65,3]),
 sec('III. Ghi chú',['ID','Người ghi','Nội dung'],[[z['id'],z['actor'],z['note']] for z in x['notes']],[.6,1.3,4]),
 sec('IV. Chuyển tuyến',['ID','Nơi nhận DEMO','Lý do','Trạng thái'],[[z['id'],z['destination'],z['reason'],state(z['state'])] for z in x['referrals']],[.6,1.5,2.5,1.6]),
 sec('V. Bàn giao',['ID','Phiên bản','Trạng thái','Người lập'],[[z['id'],z['version'],state(z['state']),z['actor']] for z in x['handovers']]),
 sec('VI. Liên kết kho mô phỏng',['ID yêu cầu','Số ĐK','SL','Trạng thái','ID giao dịch'],[[z['id'],z['reg'],z['qty'],state(z['state']),z['movement']] for z in x['supply']],[1.1,2, .7,1.7,1.1])]
def build(c,kind,d,actor):
 mode=TYPES[kind][1];meta=d['meta'];L.fields(meta,{'parent','agency','place','number','sign_role','recipient'})
 clean={k:L.txt(meta,k,100 if k in ('parent','agency','recipient') else 60) for k in ('parent','agency','place','number','sign_role','recipient')}
 for k in ('parent','agency','recipient'):L.require(clean[k].startswith('DEMO'),'Tên đơn vị/nơi nhận phải là DEMO')
 # Refuse official numbers; internal draft references only.
 L.require(clean['number']=='…/…' or re.fullmatch(r'DEMO-[A-Z0-9/-]{1,35}',clean['number']),'Số văn bản chỉ DEMO hoặc …/…')
 if mode=='period':L.fields(d,{'kind','meta','start','end'});a,b=period(d);scope={'start':a,'end':b}
 elif mode=='current':L.fields(d,{'kind','meta'});scope={}
 else:L.fields(d,{'kind','meta','ref'});i=L.num(d,'ref');scope={'ref':i}
 if kind=='EPISODE':
  import care_v24 as C
  x=C.read(c,i);e=x['episode']
  sections=[kv('Thông tin đợt',[('Mã đợt',i),('Mã hồ sơ',e['patient']),('Nội dung',e['title']),('Mở UTC',e['created']),('Chốt hành chính UTC',e['closed'] or 'Chưa chốt'),('Giới hạn',C.NOTICE)]),
   sec('Các lượt liên kết',['ID lượt','Thời điểm UTC','Biểu hiện đã ghi','Quan sát'],[[v['id'],v['created'],v['symptoms'],v['observations']] for v in x['visits']],[.7,1.7,2.1,2.1]),
   sec('Lịch theo dõi',['ID','Ngày VN','Trạng thái','Lượt liên kết','Ghi chú'],[[f['id'],f['due'],f['status'],f['resolution_visit'],f['note']] for f in x['followups']],[.6,1.2,1.3,1.0,2.2]),
   sec('Sự kiện',['ID','ID lượt','Loại','Ghi nhận UTC','Nội dung'],[[v['id'],v['visit'],v['kind'],v['observed'],json.dumps(v['payload'],ensure_ascii=False)] for v in x['clinical_events']],[.6,.6,1,1.6,2.6]),
   sec('Ghi chú',['ID','ID lượt','Người ghi','Nội dung'],[[z['id'],z['visit'],z['actor'],z['note']] for z in x['visit_notes']]),
   sec('Phiếu chuyển tuyến',['ID','ID lượt','Nơi nhận','Trạng thái'],[[z['id'],z['visit'],z['destination'],state(z['state'])] for z in x['referrals']]),
   sec('Yêu cầu kho',['ID','ID lượt','Số đăng ký','Số lượng','Trạng thái'],[[z['id'],z['visit'],z['reg'],z['qty'],state(z['state'])] for z in x['supply']]),
   sec('Bàn giao',['ID','ID lượt','Phiên bản','Trạng thái'],[[z['id'],z['visit'],z['version'],state(z['state'])] for z in x['handovers']])]
 elif kind=='STOCK_COUNT':
  import warehouse_v24 as W
  x=W.count_read(c,i);p=x['payload']
  sections=[kv('Thông tin bản kiểm',[('ID',i),('Người lập',p['actor']),('Ngày VN',p['today']),('SHA-256',x['digest']),('Rà soát',x['review']['actor'] if x['review'] else 'Chưa'),('Nguồn còn khớp khi xuất','Có' if x['source_current'] else 'Không'),('Lô đã đổi',', '.join(map(str,x['drift_lots'])) or 'Không'),('Ghi chú',p['note']),('Giới hạn',x['notice'])]),
   sec('Chi tiết từng lô',['ID','Số ĐK','Lô','ĐVT','Tồn ghi','Kiểm đếm','Lệch đếm','Lệch sổ'],[[v['snapshot']['id'],v['snapshot']['reg'],v['snapshot']['lot'],v['snapshot']['unit'],v['snapshot']['qty'],v['counted'],v['difference'],v['ledger_difference']] for v in p['rows']],[.65,1.5,1.3,.7,.8,.8,.8,.8])]
 elif kind=='REFERRAL_HISTORY':
  import care_v24 as C
  x=C.ref_history(c,i);r=x['referral']
  sections=[kv('Thông tin phiếu',[('ID',i),('ID lượt',r['visit']),('Nơi nhận DEMO',r['destination']),('Trạng thái hiện tại',state(r['state'])),('Nguồn lịch sử khớp','Có' if x['consistent'] else 'Không'),('Lịch sử trước nâng cấp','Chưa biết' if x['prior_history_unknown'] else 'Không áp dụng'),('Lưu ý',x['notice'])]),
   sec('Sự kiện đã ghi',['ID','Trạng thái','Loại nguồn','Tác nhân','Thời điểm UTC'],[[v['id'],state(v['state']),v['kind'],v['actor'],v['created']] for v in x['events']],[.6,1.5,1.3,1.3,1.6])]
 elif kind=='CASE':sections=case_sections(c,i)
 elif kind=='REFERRAL':
  x=c.execute('SELECT * FROM referrals WHERE id=?',(i,)).fetchone();L.require(x,'Không có phiếu chuyển tuyến')
  sections=[kv('Thông tin phiếu',[('ID phiếu',i),('ID lượt khám',x['visit']),('Nơi nhận',x['destination']),('Lý do',x['reason']),('Trạng thái mô phỏng',state(x['state'])),('Thời điểm UTC',x['created'])])]+case_sections(c,x['visit'])[:2]
 elif kind=='HANDOVER':
  x=c.execute('SELECT * FROM handovers15 WHERE id=?',(i,)).fetchone();L.require(x,'Không có hồ sơ bàn giao')
  import workflows_v15 as W
  p=json.loads(x['payload']);L.require(W.digest(p)==x['digest'],'Bản bàn giao không khớp hash')
  sections=[kv('Thông tin hồ sơ đóng băng',[('ID hồ sơ',i),('ID lượt khám',x['visit']),('Phiên bản',x['version']),('Nơi nhận',p['destination']),('Mã SHA-256',x['digest']),*[(label,p['sbar'][k]) for k,label in [('situation','S - Tình huống'),('background','B - Bối cảnh'),('assessment','A - Nhận định đã ghi'),('recommendation','R - Đề xuất đã ghi')]]]),
   sec('Lịch sử trạng thái',['Trạng thái','Người thực hiện','Ghi chú','Thời điểm UTC'],[[state(z[0]),*z[1:]] for z in lines(c,'SELECT state,actor,note,created FROM handover_events15 WHERE handover=? ORDER BY id',(i,))],[1.4,1.3,2.4,1.6])]
 elif kind=='VISIT_LOG':
  arows=lines(c,"SELECT v.id,v.patient,v.created,(SELECT count(*) FROM referrals r WHERE r.visit=v.id),(SELECT count(*) FROM case_supply22 s WHERE s.visit=v.id) FROM visits v WHERE date(v.created,'+7 hours') BETWEEN ? AND ? ORDER BY v.id",(a,b))
  sections=[kv('Tổng hợp',[('Số lượt',len(arows)),('Số hồ sơ phân biệt',len({z[1] for z in arows})),('Quy ước thời gian','Lọc theo ngày Việt Nam (UTC+7); cột thời điểm gốc UTC')]),sec('Chi tiết lượt khám',['ID lượt','Mã hồ sơ','Thời điểm UTC','Phiếu chuyển','Yêu cầu kho'],arows,[1,1.7,2,1.2,1.2])]
 elif kind=='STOCK':
  arows=lines(c,"""SELECT l.id,l.reg,l.lot,l.expiry,l.unit,l.qty,COALESCE(sum(m.delta),0),l.qty-COALESCE(sum(m.delta),0) FROM lots l LEFT JOIN movements m ON m.lot_id=l.id GROUP BY l.id ORDER BY l.id""")
  sections=[kv('Kết quả đối chiếu',[('Số lô',len(arows)),('Số lô lệch sổ',sum(z[-1]!=0 for z in arows)),('Căn cứ','Đối chiếu tồn hệ thống với tổng biến động; không phải kiểm đếm vật chất')]),
   sec('Chi tiết',['ID','Số ĐK','Lô','Hạn dùng','ĐVT','Tồn','Sổ','Lệch'],arows,[.6,1.6,1.4,1.3,.9,.7,.7,.7])]
 elif kind=='SUPPLY':
  arows=lines(c,"""SELECT s.id,s.visit,s.reg,s.qty,h.state,h.lot,h.movement FROM case_supply22 s JOIN supply_history22 h ON h.id=(SELECT max(id) FROM supply_history22 WHERE request=s.id) WHERE date(s.created,'+7 hours') BETWEEN ? AND ? ORDER BY s.id""",(a,b))
  sections=[kv('Tổng hợp',[('Số yêu cầu lập trong kỳ',len(arows)),('Số yêu cầu trạng thái issued tại thời điểm chốt',sum(z[4]=='issued' for z in arows)),('Quy ước','Trạng thái hiện tại của yêu cầu lập trong kỳ, không phải trạng thái lịch sử cuối kỳ. Không tổng số lượng khác đơn vị.')]),
   sec('Chi tiết',['ID yêu cầu','ID lượt','Số ĐK','SL yêu cầu','Trạng thái','ID lô','ID sổ'],[[*z[:4],state(z[4]),*z[5:]] for z in arows],[1,1,1.8,1,1.4,.8,.8])]
 elif kind=='ISSUE':
  x=L.req(c,i);h=L.last(c,i);L.require(h['state']=='issued','Chưa cấp phát mô phỏng')
  lot=c.execute('SELECT * FROM lots WHERE id=?',(h['lot'],)).fetchone();m=c.execute('SELECT * FROM movements WHERE id=?',(h['movement'],)).fetchone()
  L.require(lot and m and lot['reg']==x['reg'] and m['lot_id']==lot['id'] and m['delta']==-x['qty'],'Sổ kho không khớp')
  sections=[kv('Chứng từ đối chiếu',[('ID yêu cầu',i),('ID lượt khám',x['visit']),('Số đăng ký',x['reg']),('Mã lô',lot['lot']),('Hạn dùng',lot['expiry']),('Số lượng mô phỏng',x['qty']),('Đơn vị',lot['unit']),('ID biến động',m['id']),('Người lập',x['maker']),('Người ghi cấp phát',h['actor']),('Thời điểm UTC',h['created'])])]
 else:
  visits=lines(c,"SELECT id,patient,flags FROM visits WHERE date(created,'+7 hours') BETWEEN ? AND ? ORDER BY id",(a,b))
  refs=lines(c,"SELECT r.id,r.state FROM referrals r WHERE date(r.created,'+7 hours') BETWEEN ? AND ? ORDER BY r.id",(a,b))
  urgent=sum('yes' in json.loads(z[2]).values() for z in visits)
  issued=c.execute("SELECT count(*) FROM supply_history22 WHERE state='issued' AND date(created,'+7 hours') BETWEEN ? AND ?",(a,b)).fetchone()[0]
  sections=[kv('I. Chỉ tiêu hoạt động',[('Lượt khám trong kỳ',len(visits)),('Hồ sơ phân biệt có lượt khám',len({z[1] for z in visits})),('Lượt có ít nhất một cờ yes',urgent),('Phiếu chuyển tuyến lập trong kỳ',len(refs)),('Giao dịch cấp phát mô phỏng ghi trong kỳ',issued)]),
   sec('II. Trạng thái hiện tại của phiếu lập trong kỳ',['Trạng thái','Số phiếu'],[[state(k),sum(z[1]==k for z in refs)] for k in ('draft','simulated_sent','simulated_received')],[2,1]),
   kv('III. Ghi chú',[('Phạm vi','Lọc kỳ theo ngày Việt Nam UTC+7; không phải thống kê chẩn đoán/dịch tễ'),('Đề xuất','Cần người có thẩm quyền kiểm tra trước khi sử dụng hoặc phát hành.')])]
 return {**({'ref_prefix':'AM24'} if kind in ('EPISODE','STOCK_COUNT','REFERRAL_HISTORY') else {}),'schema':'AM22/1','kind':kind,'title':TYPES[kind][0],'scope':scope,'meta':clean,'creator':actor,'created_vn':local_time(),'sections':sections,'notice':'BẢN DỰ THẢO - DỮ LIỆU MÔ PHỎNG. Không phải biểu mẫu quân y chính thức, không dùng chẩn đoán hoặc điều trị. Chưa ký/đóng dấu.'}
def overview(c,role):
 visible=sorted(ROLE_TYPES.get(role,set()));marks=','.join('?'*len(visible))
 reports=L.rows(c,f"""SELECT r.id,r.kind,r.digest,r.creator,r.created,CASE WHEN v.report IS NULL THEN 'draft' ELSE 'reviewed_draft' END AS state
 FROM reports22 r LEFT JOIN report_reviews22 v ON v.report=r.id WHERE r.kind IN ({marks}) ORDER BY r.id DESC LIMIT 200""",visible)
 return {'types':[{'kind':k,'title':TYPES[k][0],'mode':TYPES[k][1]} for k in visible],'reports':reports,'notice':'Bản dự thảo, chỉ kiểm tra nội bộ; không có xác nhận pháp lý hoặc ký số.'}
def load(c,i,role):
 x=c.execute('SELECT * FROM reports22 WHERE id=?',(i,)).fetchone();L.require(x,'Không có báo cáo');role_ok(role,x['kind'])
 p=json.loads(x['payload']);L.require(L.sha(p)==x['digest'],'Hash báo cáo không khớp')
 return dict(x),p
def process(c,action,d,actor,role):
 if action not in ROLE_ACTIONS.get(role,set()):raise PermissionError('Không có quyền xuất/duyệt')
 if action=='report_create_v22':
  k=d.get('kind');L.require(k in TYPES,'Loại biểu mẫu không hợp lệ');role_ok(role,k)
  p=build(c,k,d,actor);h=L.sha(p);L.require(len(L.canon(p).encode())<=2_000_000,'Báo cáo quá lớn, thu hẹp phạm vi')
  i=c.execute('INSERT INTO reports22(kind,payload,digest,creator) VALUES(?,?,?,?)',(k,L.canon(p),h,actor)).lastrowid
  return {'id':i,'digest':h,'state':'draft','sections':len(p['sections'])}
 i=L.num(d,'id');x,p=load(c,i,role)
 if action=='report_read_v22':
  L.fields(d,{'id'});review=c.execute('SELECT actor,note,created FROM report_reviews22 WHERE report=?',(i,)).fetchone()
  return {'id':i,'digest':x['digest'],'payload':p,'review':dict(review) if review else None}
 if action=='report_review_v22':
  L.fields(d,{'id','note'});L.require(actor!=x['creator'],'Cần người kiểm tra độc lập')
  note=L.txt(d,'note',500);L.require(note.startswith('DEMO'),'Ghi chú DEMO')
  c.execute('INSERT INTO report_reviews22(report,actor,note) VALUES(?,?,?)',(i,actor,note));return {'id':i,'state':'reviewed_draft'}
 if action=='report_export_v22':
  L.fields(d,{'id','format'});fmt=d['format'];L.require(fmt in ('docx','xlsx','html'),'Định dạng không hỗ trợ')
  import base64
  prefix='AM24' if x['kind'] in ('EPISODE','STOCK_COUNT','REFERRAL_HISTORY') else 'AM22'
  content,mime=F.render(p,i,x['digest'],fmt)
  return {'id':i,'filename':f'{prefix}-{i:06d}-{x["kind"]}.{fmt}','mime':mime,'base64':base64.b64encode(content).decode(),'sha256':hashlib.sha256(content).hexdigest(),'snapshot_sha256':x['digest']}
 raise ValueError('Không hỗ trợ')
