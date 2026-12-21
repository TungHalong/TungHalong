import sys,unittest,urllib.request,urllib.error
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from test_http_v15 import SecureHTTP
import skin_library_v26 as skin
class V26HTTP(SecureHTTP):
 def test_new_data(self):
  for t in (self.admin,self.medic,self.pharm,self.rev):
   self.assertEqual(self.req('national_page_v26',{'limit':1},t)['total'],13337)
   self.assertGreater(self.req('national_page_v26',{'query':'paracetamol','limit':1},t)['total'],0)
   self.assertEqual(self.req('drug_evidence_page_v26',{'limit':1},t)['total'],13337)
   self.assertEqual(self.req('ingredient_page_v26',{'limit':1},t)['total'],13337)
   self.assertEqual(self.req('PH37',None,t)['stats']['manual_review'],6701)
   self.assertEqual(self.req('PH36',None,t)['clinical_ai'],'BLOCKED_UNVALIDATED')
  self.bad(401,'PH36');self.bad(401,'PH37');self.bad(401,'national_page_v26',{})
  self.bad(403,'skin_library_v26',{},self.medic,'https://evil.invalid')
 def test_camera_no_upload(self):
  self.bad(400,'skin_library_v26',{'image':'DEMO'},self.medic)
  self.bad(403,'camera_upload',{'pixels':[0]},self.admin)
  with urllib.request.urlopen(self.base+'/camera_v26.js') as resp:
   self.assertIn('camera=(self)',resp.headers['Permissions-Policy']);self.assertIn("connect-src 'self'",resp.headers['Content-Security-Policy']);self.assertIn(b'getUserMedia',resp.read())
  with self.assertRaises(urllib.error.HTTPError):urllib.request.urlopen(self.base+'/data/quality_model_v26.json')
 def test_red_flag(self):
  f=dict.fromkeys(skin.FLAGS,'unknown');f['nonblanching_fever']='yes'
  r=self.req('skin_library_v26',{'flags':f,'tags':['face']},self.medic)
  self.assertEqual(r['level'],'urgent_review');self.assertEqual(r['cards'],[]);self.assertIsNone(r['diagnosis'])
if __name__=='__main__':
 suite=unittest.TestSuite(V26HTTP(x) for x in ['test_new_data','test_camera_no_upload','test_red_flag'])
 res=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not res.wasSuccessful())
