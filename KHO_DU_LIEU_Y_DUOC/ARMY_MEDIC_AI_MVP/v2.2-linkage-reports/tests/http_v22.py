from test_http_v15 import SecureHTTP
import unittest
class V22HTTP(SecureHTTP):
 def test_linkage(self):
  self.bad(401,'PH27');self.bad(403,'PH27',None,self.pharm)
  v=self.req('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags={x:'unknown' for x in ['breathing','consciousness','shock','major_bleeding','rapid_deterioration']}),self.medic)['id']
  self.req('lot',dict(reg='890100221626',lot='DEMO-HTTP',expiry='2030-01-01',qty=10,unit='DEMO'),self.pharm)
  i=self.req('case_supply_create_v22',dict(visit=v,reg='890100221626',qty=2,reason='DEMO',op_key='http-request-0001'),self.medic)['id']
  self.bad(403,'case_supply_issue_v22',dict(id=i,note='DEMO'),self.medic)
  lot=self.req('PH29',None,self.pharm)['lots'][0]['id']
  self.req('case_supply_review_v22',dict(id=i,lot=lot,note='DEMO'),self.pharm)
  r=self.req('case_supply_issue_v22',dict(id=i,note='DEMO'),self.pharm);self.assertEqual(r['state'],'issued')
  self.assertEqual(self.req('case_read_v22',dict(visit=v),self.medic)['supply'][0]['movement'],r['movement'])
  self.bad(403,'case_read_v22',dict(visit=v),self.pharm)
  self.assertNotIn('visits',self.req('PH29',None,self.pharm))
  m=dict(parent='DEMO',agency='DEMO',place='Hạ Long',number='…/…',sign_role='DEMO',recipient='DEMO')
  j=self.req('report_create_v22',dict(kind='CASE',meta=m,ref=v),self.medic)
  self.bad(403,'report_export_v22',dict(id=j['id'],format='docx'),self.pharm)
  self.assertTrue(self.req('report_export_v22',dict(id=j['id'],format='docx'),self.medic)['base64'])
  self.assertEqual(self.req('report_review_v22',dict(id=j['id'],note='DEMO'),self.rev)['state'],'reviewed_draft')
  self.bad(403,'report_export_v22',dict(id=j['id'],format='docx'),self.medic,'https://evil.invalid')
if __name__=='__main__':
 suite=unittest.TestSuite([V22HTTP('test_linkage')]);r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
