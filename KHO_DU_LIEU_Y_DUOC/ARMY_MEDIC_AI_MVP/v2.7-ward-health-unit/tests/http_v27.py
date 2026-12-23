import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from test_http_v15 import SecureHTTP
class HTTP27(SecureHTTP):
 def test_ward_auth(self):
  self.bad(401,'PH38');self.bad(401,'PH39')
  j=self.req('PH01',None,self.pharm);self.assertNotIn('visits',j['counts']);self.assertEqual(j['catalog_summary']['reference_cards'],54)
  for t in (self.admin,self.medic,self.pharm,self.rev):
   self.assertIn('revision',self.req('PH38',None,t));self.assertIn('tasks',self.req('PH39',None,t))
 def test_brand_update(self):
  j=self.req('PH38',None,self.admin);d={**j,'expected':j['revision'],'unit':'Ban CHQS phường DEMO'};del d['revision']
  self.bad(403,'ward_brand_save_v27',d,self.medic);self.bad(403,'ward_brand_save_v27',d,self.admin,'https://invalid.example')
  j=self.req('ward_brand_save_v27',d,self.admin);self.assertEqual(j['unit'],'Ban CHQS phường DEMO');self.assertEqual(self.req('PH38',None,self.pharm)['unit'],j['unit'])
  self.bad(400,'ward_brand_save_v27',d,self.admin)
 def test_role_task(self):
  day=self.req('PH39',None,self.medic)['day'];d=dict(day=day,task='visit_log',expected=0,state='done')
  self.bad(403,'ward_task_v27',d,self.pharm);self.bad(403,'ward_task_v27',d,self.rev)
  j=self.req('ward_task_v27',d,self.medic);self.assertTrue(any(x['actor']=='DEMO-MEDIC' and x['state']=='done' for x in j['tasks']))
  self.bad(400,'ward_task_v27',d,self.medic)
 def test_session_version(self):self.assertEqual(self.req('session')['version'],'2.7')
if __name__=='__main__':
 suite=unittest.TestSuite(HTTP27(x) for x in ['test_ward_auth','test_brand_update','test_role_task','test_session_version']);r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
