"""Live loopback authentication and new read-only route tests; simulated inputs."""
from test_http_v15 import SecureHTTP
import skin_review_v20 as skin
class V20HTTP(SecureHTTP):
 def test_new_routes(self):
  for p in ('PH25','PH26'):self.bad(401,p)
  for t in (self.admin,self.medic,self.pharm,self.rev):
   self.assertEqual(self.req('PH23',None,t)['stats']['documentary_observations'],11189)
   self.assertEqual(self.req('PH24',None,t)['total'],11189)
   self.assertEqual(self.req('PH22',None,t)['stats']['company_observations'],30)
   self.assertEqual(self.req('PH25',None,t)['total'],94)
   self.assertEqual(self.req('PH26',None,t)['ai_gate'],'BLOCKED_UNVALIDATED')
 def test_exact(self):
  row=self.req('PH25',None,self.pharm)['rows'][0]
  j=self.req('withdrawal_page_v20',{'query':row['registration_number'],'limit':1},self.pharm)
  self.assertGreater(j['total'],0);self.assertEqual(j['rows'][0]['registration_number'],row['registration_number'])
  self.assertEqual(j['current_status'],'NOT_VERIFIED')
  for data in ({'query':'123'},{'limit':101},{'approve':True}):self.bad(400,'withdrawal_page_v20',data,self.medic)
  self.bad(403,'withdrawal_write_v20',{},self.admin)
  self.bad(403,'withdrawal_page_v20',{},self.medic,'https://evil.invalid')
 def test_skin_gate(self):
  d={'flags':{k:'no' for k in skin.FLAGS},'observations':{k:'unknown' for k in skin.OPTIONS}}
  self.assertEqual(self.req('skin_review_v20',d,self.medic)['level'],'incomplete')
  d['flags']['breathing']='yes'
  j=self.req('skin_review_v20',d,self.medic)
  self.assertEqual(j['level'],'urgent_review');self.assertFalse(j['clinical_clearance']);self.assertFalse(j['stored']);self.assertIsNone(j['diagnosis'])
  self.bad(400,'skin_review_v20',{**d,'image':'DEMO'},self.medic)
  self.bad(401,'skin_review_v20',d)
if __name__=='__main__':
 import unittest
 suite=unittest.TestSuite(V20HTTP(x) for x in ('test_new_routes','test_exact','test_skin_gate'))
 res=unittest.TextTestRunner(verbosity=2).run(suite)
 raise SystemExit(0 if res.wasSuccessful() else 1)
