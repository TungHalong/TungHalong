import sys,tempfile,unittest,sqlite3,json,os,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
import auth_v15 as a,workflows_v15 as w,vault_v15 as vault,registry_v13 as r,dav_v14 as d
PW='Demo-test-passphrase-123!'
class V15(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.db=DB(str(self.root/'db.sqlite'))
 def tearDown(self):self.t.cleanup()
 def post(self,action,d,actor='DEMO-MEDIC'):return self.db.post(action,d,actor)
 def visit(self):
  return self.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={k:'unknown' for k in FLAGS}))['id']
 def draft(self,v,actor='DEMO-MEDIC'):
  return self.post('handover_draft_v15',dict(visit=v,destination='DEMO-TUYEN',situation='DEMO',background='DEMO',assessment='DEMO',recommendation='DEMO'),actor)
 def snap(self):
  with self.db.connect() as c:return c.execute("SELECT id FROM dav_snapshots WHERE expected=55158").fetchone()[0]
 def drug(self,row=1,**kw):
  p=dict(snapshot=self.snap(),row_no=row,form='DEMO-form',route='DEMO-route',release='immediate',ingredients=[dict(name='Demo active',chemical_form='neutral',amount='1',unit='g',basis='unit')],evidence_note='DEMO mock')
  return {**p,**kw}
 def test_all_modules(self):
  for i in range(1,22):self.assertIsNotNone(self.db.get(f'PH{i:02}'))
 def test_cards(self):self.assertEqual(len(self.db.get('PH10')['cards']),33)
 def test_bootstrap(self):
  with self.db.connect() as c:
   a.bootstrap(c,'DEMO-ADMIN',PW)
   row=c.execute('SELECT * FROM local_users').fetchone();self.assertNotEqual(row['pwhash'],PW);self.assertEqual(len(row['salt']),32)
   with self.assertRaises(ValueError):a.bootstrap(c,'DEMO-OTHER',PW)
 def test_password_length(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):a.bootstrap(c,'DEMO-ADMIN','short')
 def test_roles(self):
  self.assertNotIn('PH19',a.MODULES['pharmacy']);self.assertNotIn('user_create',a.ACTIONS['reviewer']);self.assertNotIn('drug_review_v15',a.ACTIONS['pharmacy'])
 def test_sessions(self):
  t=[100.]
  s=a.Sessions(self.db,clock=lambda:t[0],idle=10,lifetime=30)
  s.initialize(dict(setup=s.setup_secret,code='DEMO-ADMIN',password=PW))
  token=s.login('DEMO-ADMIN',PW)['token'];self.assertEqual(s.verify(token)['role'],'admin')
  t[0]+=11;self.assertIsNone(s.verify(token));self.assertIsNone(s.verify('bad'))
 def test_absolute_expiry(self):
  t=[100.]
  s=a.Sessions(self.db,clock=lambda:t[0],idle=20,lifetime=30)
  s.initialize(dict(setup=s.setup_secret,code='DEMO-ADMIN',password=PW));token=s.login('DEMO-ADMIN',PW)['token']
  t[0]+=15;self.assertTrue(s.verify(token));t[0]+=15;self.assertIsNone(s.verify(token))
 def test_login_failure_and_log(self):
  s=a.Sessions(self.db);s.initialize(dict(setup=s.setup_secret,code='DEMO-ADMIN',password=PW))
  with self.assertRaises(PermissionError):s.login('DEMO-ADMIN','Bad-test-password-123')
  with self.db.connect() as c:self.assertEqual(c.execute("SELECT count(*) FROM local_security_log WHERE outcome='denied'").fetchone()[0],1)
 def test_setup_wrong(self):
  s=a.Sessions(self.db)
  with self.assertRaises(ValueError):s.initialize(dict(setup='no',code='DEMO-ADMIN',password=PW))
 def test_user_disable_session(self):
  s=a.Sessions(self.db);s.initialize(dict(setup=s.setup_secret,code='DEMO-ADMIN',password=PW))
  self.post('user_create',dict(code='DEMO-STAFF',role='medic',password=PW),'DEMO-ADMIN')
  token=s.login('DEMO-STAFF',PW)['token'];self.post('user_disable',dict(code='DEMO-STAFF'),'DEMO-ADMIN');self.assertIsNone(s.verify(token))
 def test_last_admin(self):
  with self.db.connect() as c:
   a.bootstrap(c,'DEMO-ADMIN',PW)
   with self.assertRaises(ValueError):a.disable(c,'DEMO-ADMIN','DEMO-OTHER')
 def test_insufficient_chemical(self):
  p=self.drug(ingredients=[dict(name='DEMO',chemical_form='unknown',amount='1',unit='mg',basis='unit')]);id=self.post('drug_record_v15',p,'DEMO-PHARM')['id']
  self.assertEqual(self.post('drug_compare_v15',dict(id=id))['candidates'],[])
 def test_exact_data_match(self):
  x=self.post('drug_record_v15',self.drug(1),'DEMO-PHARM')
  y=self.post('drug_record_v15',self.drug(2,ingredients=[dict(name='Demo active',chemical_form='neutral',amount='1000',unit='mg',basis='unit')]),'DEMO-PHARM')
  res=self.post('drug_compare_v15',dict(id=x['id']));self.assertEqual([z['id'] for z in res['candidates']],[y['id']]);self.assertFalse(res['clinical_approved'])
 def test_salt_form_release_not_match(self):
  x=self.post('drug_record_v15',self.drug(1))['id']
  for p in [self.drug(2,release='extended'),self.drug(3,route='different'),self.drug(4,ingredients=[dict(name='Demo active',chemical_form='salt',amount='1',unit='g',basis='unit')]),self.drug(5,ingredients=[dict(name='Demo active',chemical_form='neutral',amount='1',unit='g',basis='ml')])]:self.post('drug_record_v15',p)
  self.assertEqual(self.post('drug_compare_v15',dict(id=x))['candidates'],[])
 def test_combination_order(self):
  a=dict(name='A',chemical_form='neutral',amount='1',unit='mg',basis='unit');b={**a,'name':'B'}
  p=self.drug(1,ingredients=[a,b]);x=self.post('drug_record_v15',p)['id'];self.post('drug_record_v15',self.drug(2,ingredients=[b,a]));self.assertEqual(len(self.post('drug_compare_v15',dict(id=x))['candidates']),1)
 def test_no_same_reg_match(self):
  a=self.post('drug_record_v15',self.drug(1))['id'];self.post('drug_record_v15',self.drug(1,evidence_note='DEMO different note'));self.assertEqual(self.post('drug_compare_v15',dict(id=a))['candidates'],[])
 def test_profile_idempotent(self):
  a=self.post('drug_record_v15',self.drug());b=self.post('drug_record_v15',self.drug());self.assertEqual(a['id'],b['id']);self.assertTrue(b['replay'])
 def test_independent_drug_review(self):
  x=self.post('drug_record_v15',self.drug(),'DEMO-PHARM')['id'];d=dict(id=x,state='documented',note='DEMO reviewed')
  with self.assertRaises(ValueError):self.post('drug_review_v15',d,'DEMO-PHARM')
  self.assertFalse(self.post('drug_review_v15',d,'DEMO-REVIEW')['clinical_approved'])
  with self.assertRaises(ValueError):self.post('drug_review_v15',d,'DEMO-REVIEW')
 def test_input_unit_unknown(self):
  with self.assertRaises(ValueError):self.post('drug_record_v15',self.drug(ingredients=[dict(name='DEMO',chemical_form='neutral',amount='1',unit='mystery',basis='unit')]))
 def test_lifecycle_hold(self):
  x=self.post('drug_record_v15',self.drug(1))['id'];y=self.post('drug_record_v15',self.drug(2))['id']
  with self.db.connect() as c:reg=c.execute('SELECT reg FROM drug_profiles15 WHERE id=?',(y,)).fetchone()[0];c.execute('INSERT INTO dav_events(reg,event,source,decision,observed) VALUES(?,?,?,?,?)',(reg,'recall','DEMO','DEMO','2026-12-21'))
  self.assertEqual(self.post('drug_compare_v15',dict(id=x))['candidates'][0]['status'],'hold_for_review')
 def test_observation_missing_and_tz(self):
  v=self.visit();p=dict(visit=v,observed='2026-12-21T12:00:00+07:00',code='spo2',unit='%',status='not_measured',value=None,method='DEMO')
  self.post('measurement_v15',p);r=self.post('clinical_read_v15',dict(visit=v));self.assertEqual(r['events'][0]['observed'],'2026-12-21T05:00:00+00:00');self.assertIsNone(r['events'][0]['payload']['value'])
  with self.assertRaises(ValueError):self.post('measurement_v15',{**p,'observed':'2026-12-21T12:00:00'})
 def test_measurement_wrong_unit(self):
  v=self.visit();p=dict(visit=v,observed='2026-12-21T12:00:00+07:00',code='spo2',unit='kg',status='measured',value=98,method='DEMO')
  with self.assertRaises(ValueError):self.post('measurement_v15',p)
 def test_measurement_invalid(self):
  v=self.visit();p=dict(visit=v,observed='2026-12-21T12:00:00+07:00',code='spo2',unit='%',status='measured',value=101,method='DEMO')
  with self.assertRaises(ValueError):self.post('measurement_v15',p)
 def test_allergy_medication_distinct(self):
  v=self.visit();p=dict(visit=v,observed='2026-12-21T12:00:00+07:00',status='unknown',detail='DEMO')
  self.post('allergy_v15',p);self.post('medication_v15',p);self.assertEqual([x['kind'] for x in self.post('clinical_read_v15',dict(visit=v))['events']],['allergy','medication'])
 def test_handover_workflow(self):
  v=self.visit();h=self.draft(v)['id'];p=dict(id=h,note='DEMO')
  with self.assertRaises(ValueError):self.post('handover_send_v15',p)
  with self.assertRaises(ValueError):self.post('handover_review_v15',p)
  self.post('handover_review_v15',p,'DEMO-REVIEW');self.post('handover_send_v15',p)
  with self.assertRaises(ValueError):self.post('handover_receive_v15',p)
  self.post('handover_receive_v15',p,'DEMO-REVIEW')
  h=self.post('handover_read_v15',dict(id=h));self.assertEqual([x['state'] for x in h['history']],['draft','reviewed','simulated_sent','simulated_received'])
  self.assertTrue(h['demo'])
 def test_immutable_version(self):
  v=self.visit();a=self.draft(v);b=self.draft(v);self.assertEqual(b['version'],2)
  with self.assertRaises(ValueError):self.post('handover_review_v15',dict(id=a['id'],note='DEMO'),'DEMO-REVIEW')
  with self.db.connect() as c:
   with self.assertRaises(sqlite3.IntegrityError):c.execute('UPDATE handovers15 SET payload=? WHERE id=?',('bad',a['id']))
 def test_snapshot_does_not_change(self):
  v=self.visit();h=self.draft(v)['id'];self.post('allergy_v15',dict(visit=v,observed='2026-12-21T12:00:00+07:00',status='unknown',detail='DEMO'))
  self.assertEqual(self.post('handover_read_v15',dict(id=h))['document']['events'],[])
  self.assertEqual(self.post('audit_verify_v15',{})['hash_mismatch'],[])
 def test_vault_roundtrip(self):
  f=self.root/'backup.amv';out=self.root/'restored.sqlite';v=self.visit();self.draft(v)
  vault.create(self.db.path,f,PW);self.assertFalse(f.read_bytes().startswith(b'SQLite format'))
  vault.restore(f,out,PW);self.assertEqual(out.stat().st_mode&0o777,0o600)
  with sqlite3.connect(out) as c:self.assertEqual(c.execute('SELECT count(*) FROM handovers15').fetchone()[0],1)
 def test_vault_wrong_pw_and_tamper(self):
  f=self.root/'backup.amv';out=self.root/'restored.sqlite';vault.create(self.db.path,f,PW)
  with self.assertRaises(ValueError):vault.restore(f,out,'Wrong-password-123!')
  self.assertFalse(out.exists());b=bytearray(f.read_bytes());b[-1]^=1;f.write_bytes(b)
  with self.assertRaises(ValueError):vault.restore(f,out,PW)
  self.assertFalse(out.exists())
 def test_vault_refuse_overwrite(self):
  f=self.root/'backup.amv';vault.create(self.db.path,f,PW)
  with self.assertRaises(ValueError):vault.create(self.db.path,f,PW)
  with self.assertRaises(ValueError):vault.restore(f,self.db.path,PW)
if __name__=='__main__':unittest.main(verbosity=2)
