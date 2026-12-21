"""Standalone live loopback verification, synthetic account and public data."""
from test_http_v15 import SecureHTTP
class V19HTTP(SecureHTTP):
 def test_v19_read(self):
  self.bad(401,'PH24')
  for token in (self.admin,self.medic,self.pharm,self.rev):
   self.assertEqual(self.req('PH24',None,token)['total'],9168)
   self.assertEqual(self.req('national_page_v19',{'scope':'FOREIGN','limit':1},token)['total'],2214)
   j=self.req('drug_evidence_page_v19',{'query':'paracetamol','field':'composition','limit':2},token);self.assertGreater(j['total'],0)
   a,b=j['rows'];r=self.req('drug_evidence_compare_v19',{'left':a['evidence_id'],'right':b['evidence_id']},token);self.assertEqual(r['clinical_equivalence'],'NOT_ESTABLISHED')
 def test_v19_denial(self):
  self.bad(403,'drug_evidence_write_v19',{},self.admin)
  self.bad(400,'drug_evidence_page_v19',{'approved':True},self.medic)
  self.bad(400,'drug_evidence_compare_v19',{'left':'x','right':'y'},self.pharm)
  self.bad(400,'national_page_v19',{'limit':101},self.admin)
  self.bad(403,'drug_evidence_page_v19',{},self.medic,'https://evil.invalid')
if __name__=='__main__':
 import unittest
 suite=unittest.TestSuite(V19HTTP(x) for x in ('test_v19_read','test_v19_denial'))
 res=unittest.TextTestRunner(verbosity=2).run(suite)
 raise SystemExit(0 if res.wasSuccessful() else 1)
