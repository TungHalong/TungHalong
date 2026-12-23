import json,sqlite3,tempfile,unittest,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB
import national_drugs_v26 as n,drug_evidence_v26 as e,ingredient_evidence_v26 as ing,quality_v26 as q,skin_library_v26 as skin,auth_v15,backup_v23
from tools.research_head_v26 import run,synthetic
ROOT=Path(__file__).resolve().parents[1]
class V26(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.db=DB(cls.t.name+'/demo.sqlite')
 @classmethod
 def tearDownClass(cls):cls.t.cleanup()
 def test_counts(self):
  with self.db.connect() as c:
   s=n.stats(c);self.assertEqual((s['documentary_observations'],s['distinct_registration_ids'],s['documents'],s['military_name_matches']),(13337,13331,46,174))
   self.assertEqual(c.execute('SELECT count(*) FROM national_additions_v26').fetchone()[0],2148)
   self.assertEqual(c.execute('SELECT count(*) FROM national_dav_v25').fetchone()[0],11189)
   self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
 def test_all_source_hashes(self):
  with self.db.connect() as c:
   for row in c.execute('SELECT row_json,row_sha FROM national_dav_v26'):
    r=n.decode(row);self.assertTrue(r['source_url'].startswith('https://dav.gov.vn/'))
 def test_quarantine(self):
  d=json.loads((ROOT/'data/national_v26/coverage.json').read_text());x=json.loads((ROOT/'data/national_v26/quarantine.json').read_text());self.assertEqual(len(x),63);self.assertEqual(sum(y['expected'] for y in d['documents']),2211);self.assertEqual(sum(y['extracted'] for y in d['documents']),2148)
 def test_coverage_exact(self):
  rows=n.additions()
  for d in n.coverage()['v26_addition']['documents']:
   for a in d['appendices']:self.assertEqual({r['stt'] for r in rows if r['document']==d['document'] and r['appendix']==a['appendix']},set(range(1,a['expected']+1))-set(a['missing']))
 def test_pagination(self):
  self.assertEqual(self.db.post('national_page_v26',{'offset':13336})['total'],13337)
  self.assertEqual(len(self.db.post('national_page_v26',{'offset':13336})['rows']),1)
  self.assertEqual(self.db.post('national_page_v26',{'offset':13337})['rows'],[])
 def test_alias(self):
  r=n.additions()[0];p=self.db.post('national_page_v26',{'query':r['previous_registration_id']});self.assertTrue(any(x['registration_id']==r['registration_id'] for x in p['rows']))
 def test_evidence(self):
  self.assertEqual(self.db.get('PH24')['total'],13337)
  self.assertEqual(self.db.post('drug_evidence_page_v26',{'field':'composition','query':'paracetamol','limit':1})['stats']['clinical_equivalence_verified'],0)
 def test_ing_counts(self):
  self.assertEqual(self.db.get('PH37')['stats'],{'rows':13337,'simple_text_candidates':6636,'manual_review':6701,'component_candidates':7994,'distinct_name_strings':1052,'verified_components':0})
 def test_ing_simple(self):
  p=ing.split('Paracetamol 500mg; Cafein 65 mg');self.assertEqual([x['name_literal'] for x in p],['Paracetamol','Cafein'])
  for s in ('Cefuroxim (dưới dạng cefuroxim axetil) 250mg','Mỗi viên chứa: Paracetamol 500mg','Ibuprofen 100mg/5ml','Paracetamol 500mg + Cafein 65mg','Paracetamol 500mg; chưa rõ','Paracetamol 500mg; Paracetamol 250mg','A 0','1.000mg','Bột dược liệu 10g'):self.assertEqual(ing.split(s),[],s)
 def test_ing_pagination(self):
  a=self.db.post('ingredient_page_v26',{'method':'MANUAL_REVIEW','limit':3});self.assertEqual(a['total'],6701);self.assertEqual(len(a['rows']),3);self.assertTrue(all(not r['parts'] for r in a['rows']))
 def test_ing_hash(self):
  with self.db.connect() as c:
   for row in c.execute("SELECT d.row_json,d.row_sha,s.n FROM ingredient_status_v26 s JOIN national_dav_v26 d ON d.id=s.id"):
    r=n.decode(row[:2]);self.assertEqual(len(ing.split(r['composition'])),row[2])
 def test_roles(self):
  for role in auth_v15.ROLES:
   self.assertIn('PH37',auth_v15.MODULES[role]);self.assertIn('ingredient_page_v26',auth_v15.ACTIONS[role]);self.assertIn('skin_library_v26',auth_v15.ACTIONS[role])
 def test_bad_params(self):
  for action,d in [('national_page_v26',{'offset':True}),('drug_evidence_page_v26',{'field':'bad'}),('ingredient_page_v26',{'method':'x'}),('ingredient_page_v26',{'offset':True}),('ingredient_page_v26',{'query':'x'*161}),('skin_library_v26',{'image':'x'})]:
   with self.assertRaises(ValueError):self.db.post(action,d)
 def test_cards(self):
  self.assertEqual(len(self.db.get('PH10')['cards']),54);r=self.db.post('skin_library_v26',{'flags':dict.fromkeys(skin.FLAGS,'no'),'tags':['nail']});self.assertTrue(any(x['id']=='REF-ONYCHOMYCOSIS' for x in r['cards']));self.assertFalse(r['clinical_clearance'])
 def test_flags(self):
  for k in skin.FLAGS:
   f=dict.fromkeys(skin.FLAGS,'unknown');f[k]='yes';r=self.db.post('skin_library_v26',{'flags':f,'tags':['itch']});self.assertEqual(r['level'],'urgent_review');self.assertEqual(r['cards'],[])
 def test_unknown(self):
  r=self.db.post('skin_library_v26',{'flags':dict.fromkeys(skin.FLAGS,'unknown'),'tags':['itch']});self.assertEqual(r['level'],'incomplete');self.assertEqual(r['cards'],[])
 def test_camera(self):
  r=self.db.get('PH09');self.assertEqual(r['model'],'disabled');self.assertEqual(r['quality_model_v26']['scope'],'synthetic technical multi-label only')
 def test_pixels(self):
  for w,h in [(32,32),(128,72),(128,128)]:
   f,t=q.features([0]*(w*h),w,h);self.assertEqual(f,[0,0,1,0,0,0,0,1,0,1,0,0,0,0,0]);self.assertEqual(len(t),16)
   r=q.assess(f,t,w,h,q.model());self.assertIn('dark_clipping',r['flags']);self.assertFalse(r['clinical_clearance'])
  for a,w,h in [([0],32,32),([float('nan')]*1024,32,32),([256]*1024,32,32)]:
   with self.assertRaises(ValueError):q.features(a,w,h)
 def test_invalid_model(self):
  f,t=q.features([0]*1024,32,32);self.assertIsNone(q.score(f,{}));self.assertIsNone(q.score([float('nan')]*15,q.model()))
 def test_research(self):
  r=run(synthetic());self.assertEqual(r['clinical_gate'],'BLOCKED_UNVALIDATED');self.assertEqual(r['ood_total'],20);self.assertEqual(r['ood_rejected'],20)
 def test_research_leakage(self):
  d=synthetic();d['rows'][-1]['subject']=d['rows'][0]['subject']
  with self.assertRaises(ValueError):run(d)
  d=synthetic();d['rows'][-1]['embedding']=d['rows'][0]['embedding']
  with self.assertRaises(ValueError):run(d)
 def test_backup(self):self.assertIn('national_additions_v26',backup_v23.TABLES)
if __name__=='__main__':unittest.main(verbosity=2)
