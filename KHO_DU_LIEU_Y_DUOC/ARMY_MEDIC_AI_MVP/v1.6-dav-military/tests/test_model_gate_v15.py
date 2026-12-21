import hashlib,unittest
from model_gate_v15 import audit_manifest,gate_status
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def fixture():
 return [{'subject_token':h(s+l),'image_sha256':h('image'+s+l),'label':l,'split':s} for s in ['train','validation','test'] for l in ['synthetic_a','synthetic_b']]
class GateTests(unittest.TestCase):
 def audit(self,r):return audit_manifest(r,['synthetic_a','synthetic_b'])
 def test_clean(self):
  a=self.audit(fixture());self.assertTrue(a['manifest_checks_pass']);self.assertFalse(a['clinical_enabled'])
 def test_subject_leak(self):
  r=fixture();r[4]['subject_token']=r[0]['subject_token'];self.assertIn('subject_split_leakage',self.audit(r)['issues'])
 def test_image_leak(self):
  r=fixture();r[4]['image_sha256']=r[0]['image_sha256'];self.assertIn('image_split_leakage',self.audit(r)['issues'])
 def test_label_conflict(self):
  r=fixture();r[5]['image_sha256']=r[0]['image_sha256'];self.assertIn('image_label_conflict',self.audit(r)['issues'])
 def test_extra_field(self):
  r=fixture();r[0]['patient_name']='synthetic';self.assertIn('invalid_fields',self.audit(r)['issues'])
 def test_invalid_hash(self):
  r=fixture();r[0]['subject_token']='bad';self.assertIn('invalid_value',self.audit(r)['issues'])
 def test_missing_class(self):self.assertIn('missing_split_label',self.audit(fixture()[:-1])['issues'])
 def test_gate_never_enabled(self):self.assertFalse(gate_status()['clinical_enabled'])
 def test_empty(self):
  with self.assertRaises(ValueError):self.audit([])
if __name__=='__main__':unittest.main()
