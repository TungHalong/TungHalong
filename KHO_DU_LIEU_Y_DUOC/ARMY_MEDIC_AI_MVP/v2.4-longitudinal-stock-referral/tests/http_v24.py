import unittest,uuid
from test_http_v15 import SecureHTTP
class V24HTTP(SecureHTTP):
 def op(self,a,d,token):return self.req(a,{'op_key':str(uuid.uuid4()),**d},token)
 def test_domains(self):
  self.bad(401,'PH33');self.bad(403,'PH33',None,self.pharm);self.bad(403,'PH34',None,self.medic);self.bad(403,'PH35',None,self.pharm)
  self.assertIn('sources',self.req('PH34',None,self.pharm))
  self.bad(403,'episode_create_v24',{},self.rev)
 def test_episode_referral(self):
  v=self.req('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={x:'unknown' for x in ['breathing','consciousness','shock','major_bleeding','rapid_deterioration']}),self.medic)['id']
  e=self.op('episode_create_v24',dict(visit=v,title='DEMO'),self.medic)['id']
  self.assertEqual(self.req('episode_read_v24',dict(id=e),self.rev)['visits'][0]['id'],v)
  self.bad(403,'episode_read_v24',dict(id=e),self.pharm)
  i=self.req('referral',dict(visit=v,destination='DEMO-UP',reason='DEMO'),self.medic)['id']
  self.op('referral_advance_v24',dict(id=i,expected='draft'),self.medic)
  self.bad(400,'referral_advance_v24',dict(op_key=str(uuid.uuid4()),id=i,expected='draft'),self.medic)
  self.assertEqual(self.req('referral_history_v24',dict(id=i),self.rev)['events'][-1]['actor'],'DEMO-MEDIC')
 def test_stock_count(self):
  self.req('lot',dict(reg='890100221626',lot='DEMO-HTTP24',expiry='2035-01-01',qty=9,unit='DEMO'),self.pharm)
  p=self.req('PH34?q=DEMO-HTTP24',None,self.pharm);i=p['lots'][0]['id']
  j=self.op('count_create_v24',dict(items=[dict(id=i,counted=8)],note='DEMO'),self.pharm)['id']
  self.bad(403,'count_read_v24',dict(id=j),self.medic)
  self.bad(400,'count_review_v24',dict(id=j,op_key=str(uuid.uuid4()),note='DEMO'),self.pharm)
  self.op('count_review_v24',dict(id=j,note='DEMO'),self.admin)
  self.assertEqual(self.req('count_read_v24',dict(id=j),self.pharm)['payload']['rows'][0]['difference'],-1)
  self.bad(403,'count_read_v24',dict(id=j),self.pharm,'https://evil.invalid')
if __name__=='__main__':
 s=unittest.TestSuite(V24HTTP(n) for n in ['test_domains','test_episode_referral','test_stock_count']);r=unittest.TextTestRunner(verbosity=2).run(s);raise SystemExit(not r.wasSuccessful())
