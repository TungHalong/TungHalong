"""Run a deterministic DEMO workflow for a video tutorial. Temporary SQLite only."""
import sys,tempfile,json,base64,hashlib
from pathlib import Path
from datetime import timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
import ward_v27 as W, quality_v26 as Q,backup_v23
def run():
 with tempfile.TemporaryDirectory() as td:
  p=Path(td);db=DB(str(p/'demo.sqlite'));today=W.care_v24.today();ds=str(today)
  def post(a,d,actor='DEMO-ADMIN',role='admin'):return db.post(a,d,actor,role)
  brand=post('ward_brand_save_v27',dict(expected=0,app_name='Quân y số',unit='Ban CHQS phường X',parent='Cơ quan cấp trên',place='Phường X',recipient='Cơ quan cấp trên',logo=None))
  post('patient',dict(code='DEMO-002',group_code='DEMO-A',allergies='Chưa rõ',history='Hồ sơ mô phỏng'), 'DEMO-MEDIC','medic')
  v=post('visit',dict(patient='DEMO-002',symptoms='DEMO biểu hiện tự mô tả',observations='DEMO chưa đo',flags={x:'unknown' for x in FLAGS}),'DEMO-MEDIC','medic')
  e=post('episode_create_v24',dict(op_key='tutorial_ep_0001',visit=v['id'],title='DEMO theo dõi'),'DEMO-MEDIC','medic')
  follow=post('followup_create_v24',dict(op_key='tutorial_fu_0001',id=e['id'],due=str(today+timedelta(days=1)),note='DEMO lịch theo dõi'),'DEMO-MEDIC','medic')
  ref=post('referral',dict(visit=v['id'],destination='DEMO-TUYENTREN',reason='DEMO cần đánh giá chuyên môn'),'DEMO-MEDIC','medic')
  ref2=post('referral_advance_v24',dict(op_key='tutorial_ref_001',id=ref['id'],expected='draft'),'DEMO-MEDIC','medic')
  prod=db.get('PH05')['products'][0]
  post('lot',dict(reg=prod['reg'],lot='DEMO-L01',expiry=str(today+timedelta(days=60)),qty=20,unit='hộp'),'DEMO-PHARM','pharmacy')
  lot=db.get('PH06')[0]
  req=post('case_supply_create_v22',dict(op_key='tutorial_req_001',visit=v['id'],reg=prod['reg'],qty=2,reason='DEMO diễn tập quy trình kho'),'DEMO-MEDIC','medic')
  cnt=post('count_create_v24',dict(op_key='tutorial_count01',items=[dict(id=lot['id'],counted=20)],note='DEMO kiểm đếm'),'DEMO-PHARM','pharmacy')
  a=post('national_page_v26',dict(query='paracetamol',limit=2))
  b=post('ingredient_page_v26',dict(query='paracetamol',method='SIMPLE_TEXT_CANDIDATE',limit=2))
  report=post('report_create_v22',dict(kind='CASE',ref=v['id'],meta=dict(parent='DEMO '+brand['parent'],agency='DEMO '+brand['unit'],place=brand['place'],number='…/…',sign_role='Người lập',recipient='DEMO '+brand['recipient'])),'DEMO-MEDIC','medic')
  exports=[]
  for fmt in ('docx','xlsx','html'):
   ex=post('report_export_v22',dict(id=report['id'],format=fmt),'DEMO-MEDIC','medic')
   raw=base64.b64decode(ex.pop('base64'));assert hashlib.sha256(raw).hexdigest()==ex['sha256'];exports.append(ex)
  post('ward_task_v27',dict(day=ds,task='visit_log',expected=0,state='done'),'DEMO-MEDIC','medic')
  post('ward_task_v27',dict(day=ds,task='referral',expected=0,state='blocked'),'DEMO-MEDIC','medic')
  post('ward_task_v27',dict(day=ds,task='count',expected=0,state='done'),'DEMO-PHARM','pharmacy')
  board=db.get('PH39')
  f,tiles=Q.features([8]*64*64,64,64);cam=Q.assess(f,tiles,1280,720,Q.model())
  bak=backup_v23.create(db,p);assert backup_v23.verify(p/'Backups23',bak['id'])['sha256']==bak['sha256']
  with db.connect() as c:
   assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
   assert not c.execute('PRAGMA foreign_key_check').fetchall()
  return {'scope':'DEMO synthetic records; real documentary lookup; screenshots not live browser','date':ds,'brand':{k:v for k,v in brand.items() if k!='logo'},'visit':v,'episode':e,'followup':follow,'followup_due':str(today+timedelta(days=1)),'referral':ref2,'lot':lot,'request':req,'count':cnt,'national':{k:a[k] for k in ('total','stats','rows')},'ingredients':{k:b[k] for k in ('total','stats','rows')},'report':report,'exports':exports,'board':board,'camera':cam,'backup_verified':True,'backup_counts':bak['counts']}
if __name__=='__main__':
 out=Path(sys.argv[1]);out.write_text(json.dumps(run(),ensure_ascii=False,indent=2));print('PASS tutorial workflow, real DB, report formats, public documentary rows, synthetic QA, backup')
