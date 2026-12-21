import unittest,sys,tempfile,subprocess,socket,time,json,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];PW='DEMO-http-passphrase-123!'
class SecureHTTP(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory()
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  cls.base=f'http://127.0.0.1:{port}'
  cls.proc=subprocess.Popen([sys.executable,str(ROOT/'app.py'),'--no-browser','--port',str(port),'--db',cls.tmp.name+'/test.sqlite'],stdout=subprocess.PIPE,text=True)
  line=cls.proc.stdout.readline();setup=cls.proc.stdout.readline().strip().split(': ',1)[1]
  for _ in range(50):
   try:cls.req('session');break
   except OSError:time.sleep(.1)
  cls.req('setup',dict(setup=setup,code='DEMO-ADMIN',password=PW))
  cls.admin=cls.req('login',dict(code='DEMO-ADMIN',password=PW))['token']
  for code,role in [('DEMO-MEDIC','medic'),('DEMO-PHARM','pharmacy'),('DEMO-REVIEW','reviewer')]:
   cls.req('user_create',dict(code=code,role=role,password=PW),cls.admin)
  cls.medic=cls.req('login',dict(code='DEMO-MEDIC',password=PW))['token']
  cls.pharm=cls.req('login',dict(code='DEMO-PHARM',password=PW))['token']
  cls.rev=cls.req('login',dict(code='DEMO-REVIEW',password=PW))['token']
 @classmethod
 def tearDownClass(cls):
  cls.proc.terminate();cls.proc.wait(timeout=5);cls.proc.stdout.close();cls.tmp.cleanup()
 @classmethod
 def req(cls,path,data=None,token=None,origin=None):
  headers={}
  if token:headers['X-Token']=token
  if data is not None:headers.update({'Content-Type':'application/json','Origin':origin or cls.base})
  return json.load(urllib.request.urlopen(urllib.request.Request(cls.base+'/api/'+path,data=json.dumps(data).encode() if data is not None else None,headers=headers),timeout=10))
 def bad(self,n,*args):
  with self.assertRaises(urllib.error.HTTPError) as e:self.req(*args)
  self.assertEqual(e.exception.code,n)
 def test_national_no_auth(self):self.bad(401,'PH23')
 def test_national_roles(self):
  for token in (self.admin,self.medic,self.pharm,self.rev):self.assertEqual(self.req('PH23',None,token)['stats']['documentary_observations'],11189)
 def test_national_page(self):
  j=self.req('national_page_v18',{'scope':'FOREIGN','limit':3},self.pharm);self.assertEqual((j['total'],len(j['rows'])),(617,3))
 def test_national_denials(self):
  self.bad(400,'national_page_v18',{'limit':101},self.pharm);self.bad(400,'national_page_v18',{'approved':True},self.medic);self.bad(403,'national_write_v18',{},self.admin)
 def test_national_no_static(self):
  with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(self.base+'/data/national_v18/records_01.json')
 def test_market_no_auth(self):self.bad(401,'PH22')
 def test_market_all_roles(self):
  for token in (self.admin,self.medic,self.pharm,self.rev):
   j=self.req('PH22',None,token);self.assertEqual(j['stats']['documentary_observations'],1938);self.assertEqual(j['stats']['current_verified'],0)
 def test_market_reg_filter(self):
  j=self.req('market_page_v17',{'query':'VD-34362-20','limit':5},self.pharm);self.assertEqual(j['rows'][0]['event'],'WITHDRAWAL')
 def test_market_invalid(self):
  self.bad(400,'market_page_v17',{'limit':101},self.medic);self.bad(400,'market_page_v17',{'approved':True},self.pharm)
 def test_market_write_denied(self):self.bad(403,'market_write_v17',{},self.admin)
 def test_market_source_not_static(self):
  with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(self.base+'/data/market_v17/dav_124_1.json')
 def test_military_no_auth(self):self.bad(401,'PH21')
 def test_military_all_roles(self):
  for token in (self.admin,self.medic,self.pharm,self.rev):self.assertEqual(self.req('PH21',None,token)['stats']['source_observations'],43)
 def test_military_read_filter(self):
  x=self.req('mil_drug_page_v16',{'org':'COPHAVINA150','limit':3},self.medic);self.assertEqual((x['total'],len(x['groups'])),(17,3))
 def test_military_invalid_input(self):self.bad(400,'mil_drug_page_v16',{'limit':0},self.medic)
 def test_military_write_denied(self):self.bad(403,'mil_dav_write_v16',{'name':'DEMO'},self.admin)
 def test_no_free_token(self):self.assertNotIn('token',self.req('session'))
 def test_no_auth(self):self.bad(401,'PH19')
 def test_wrong_token(self):self.bad(401,'PH19',None,'fake')
 def test_pharmacy_clinical_denied(self):self.bad(403,'PH19',None,self.pharm)
 def test_medic_admin_denied(self):self.bad(403,'PH20',None,self.medic)
 def test_medic_write_drug_denied(self):self.bad(403,'drug_record_v15',{},self.medic)
 def test_pharmacy_read_clinical_denied(self):self.bad(403,'clinical_read_v15',dict(visit=1),self.pharm)
 def test_reviewer_cannot_create_user(self):self.bad(403,'user_create',dict(code='DEMO-X',role='admin',password=PW),self.rev)
 def test_cross_origin(self):self.bad(403,'login',dict(code='DEMO-ADMIN',password=PW),None,'https://evil.invalid')
 def test_review_read_allowed(self):self.assertIn('handovers',self.req('PH19',None,self.rev))
 def test_admin_metadata_not_secrets(self):
  j=self.req('PH20',None,self.admin);self.assertNotIn('pwhash',json.dumps(j));self.assertNotIn(PW,json.dumps(j))
 def test_actor_ignores_client(self):
  v=self.req('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={x:'unknown' for x in ['breathing','consciousness','shock','major_bleeding','rapid_deterioration']}),self.medic)['id']
  self.req('visit_note',dict(visit=v,actor='DEMO-FORGED',note='DEMO'),self.medic)
  j=self.req('handover_summary',dict(visit=v),self.medic);self.assertEqual(j['notes'][0]['actor'],'DEMO-MEDIC')
 def test_logout(self):
  t=self.req('login',dict(code='DEMO-MEDIC',password=PW))['token'];self.req('logout',{},t);self.bad(401,'PH19',None,t)
 def test_second_setup_denied(self):self.bad(400,'setup',dict(setup='wrong',code='DEMO-X',password=PW))
 def test_local_assets(self):
  for p in ('/','/app.js','/quality_v14.js'):
   with urllib.request.urlopen(self.base+p) as r:self.assertEqual(r.status,200);self.assertIn("frame-ancestors 'none'",r.headers['Content-Security-Policy'])
 def test_audit_records_denied(self):
  self.bad(403,'PH19',None,self.pharm);j=self.req('PH20',None,self.admin);self.assertTrue(any(x['outcome']=='denied' and x['actor']=='DEMO-PHARM' for x in j['security_log']))
if __name__=='__main__':unittest.main(verbosity=2)
