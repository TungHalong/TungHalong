import json,sqlite3,tempfile,unittest,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB
import national_drugs_v25 as n,drug_evidence_v25 as e,quality_v25 as q,skin_library_v25 as skin,auth_v15,backup_v23
from tools.evaluate_skin_v25 import evaluate
ROOT=Path(__file__).resolve().parents[1]
class V25(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.db=DB(cls.t.name+'/demo.sqlite')
 @classmethod
 def tearDownClass(cls):cls.t.cleanup()
 def test_counts(self):
  with self.db.connect() as c:
   s=n.stats(c);self.assertEqual((s['documentary_observations'],s['distinct_registration_ids'],s['documents'],s['military_name_matches']),(11189,11184,42,149))
   self.assertEqual(c.execute('SELECT count(*) FROM national_additions_v25').fetchone()[0],2021)
   self.assertEqual(c.execute('SELECT count(*) FROM national_dav_v20').fetchone()[0],9168)
   self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
 def test_every_new_record(self):
  with self.db.connect() as c:
   for r in c.execute('SELECT row_json,row_sha FROM national_additions_v25'):
    x=n.decode(r);self.assertTrue(x['source_url'].startswith('https://dav.gov.vn/'));self.assertEqual(x['event'],'RENEWAL');self.assertTrue(x['previous_registration_id'])
 def test_coverage(self):
  self.assertEqual(len(list((ROOT/'data/national_v25').glob('records_*.json'))),15)
  self.assertEqual(len(json.loads((ROOT/'data/national_v25/quarantine.json').read_text())),2)
 def test_pagination(self):
  self.assertEqual(self.db.post('national_page_v25',{'offset':11188})['total'],11189)
  self.assertEqual(len(self.db.post('national_page_v25',{'offset':11188})['rows']),1)
  self.assertEqual(self.db.post('national_page_v25',{'offset':11189})['rows'],[])
 def test_search(self):
  with self.db.connect() as c:
   row=n.decode(c.execute('SELECT row_json,row_sha FROM national_additions_v25 LIMIT 1').fetchone())
   p=n.overview(c,row['previous_registration_id']);self.assertTrue(any(x['evidence_id']==row['evidence_id'] for x in p['rows']))
   self.assertGreater(e.page(c,row['registration_id'],'registration_id')['total'],0)
 def test_roles(self):
  for role in auth_v15.ROLES:
   self.assertIn('PH36',auth_v15.MODULES[role]);self.assertIn('skin_library_v25',auth_v15.ACTIONS[role]);self.assertIn('national_page_v25',auth_v15.ACTIONS[role])
 def test_bad_queries(self):
  for action,d in [('national_page_v25',{'offset':True}),('drug_evidence_page_v25',{'field':'bad'}),('national_page_v25',{'photo':'x'}),('skin_library_v25',{'image':'x'})]:
   with self.assertRaises(ValueError):self.db.post(action,d)
 def test_cards(self):
  self.assertEqual(len(self.db.get('PH10')['cards']),47)
  f=dict.fromkeys(skin.FLAGS,'no')
  r=self.db.post('skin_library_v25',{'flags':f,'tags':['itch','scale']});self.assertGreater(len(r['cards']),3);self.assertIsNone(r['diagnosis']);self.assertFalse(r['clinical_clearance'])
 def test_red_flags(self):
  for k in skin.FLAGS:
   f=dict.fromkeys(skin.FLAGS,'unknown');f[k]='yes';r=self.db.post('skin_library_v25',{'flags':f,'tags':['itch']});self.assertEqual(r['level'],'urgent_review');self.assertEqual(r['cards'],[])
 def test_unknown(self):
  r=self.db.post('skin_library_v25',{'flags':dict.fromkeys(skin.FLAGS,'unknown'),'tags':[]});self.assertEqual(r['level'],'incomplete')
 def test_camera_lock(self):
  r=self.db.get('PH09');self.assertEqual(r['model'],'disabled');self.assertEqual(r['quality_model_v25']['scope'],'synthetic technical quality only')
 def test_backup_table(self):self.assertIn('national_additions_v25',backup_v23.TABLES)
 def test_quality(self):
  for w,h in [(32,32),(96,62),(128,128)]:
   f=q.features([0]*(w*h),w,h);self.assertEqual(f,[0,0,1,0,0,0,1,0])
  for a,w,h in [([0],32,32),([float('nan')]*1024,32,32),([256]*1024,32,32)]:
   with self.assertRaises(ValueError):q.features(a,w,h)
 def test_synthetic_evaluation(self):
  d={'classes':['SYN-A','SYN-B'],'rows':[{'subject':'SYN-1','group':'SYN-G1','truth':'SYN-A','prediction':'SYN-A','probabilities':{'SYN-A':.9,'SYN-B':.1}},{'subject':'SYN-2','group':'SYN-G2','truth':'SYN-B','prediction':'ABSTAIN','probabilities':{'SYN-A':.5,'SYN-B':.5}}],'training_subject_tokens':['SYN-3'],'validation_subject_tokens':[],'model_sha256':'a'*64,'dataset_sha256':'b'*64,'mode':'SYNTHETIC_ONLY'}
  r=evaluate(d);self.assertEqual(r['coverage'],.5);self.assertEqual(r['clinical_gate'],'BLOCKED_UNVALIDATED')
  d['training_subject_tokens'].append('SYN-1')
  with self.assertRaises(ValueError):evaluate(d)
if __name__=='__main__':unittest.main(verbosity=2)
