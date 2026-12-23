import csv,json,sqlite3,tempfile,unittest
from pathlib import Path
from app import DB
import auth_v15 as auth
import military_drugs_v16 as m
class MilitaryTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.db=DB(self.t.name+'/test.sqlite')
  self.rows=json.loads(m.SOURCE.read_text())
 def tearDown(self):self.t.cleanup()
 def test_counts(self):
  s=self.db.get('PH21')['stats'];self.assertEqual((s['source_observations'],s['linked_groups'],s['source_documents'],s['explicit_registration_aliases']),(43,40,14,24))
 def test_manufacturer_counts(self):
  s=self.db.get('PH21')['stats'];self.assertEqual(s['per_manufacturer'],{'APHARMA120':26,'COPHAVINA150':17})
 def test_supply_never_inferred(self):
  self.assertTrue(all(r['current_status']==r['supply_status']=='not_verified' for r in self.rows));self.assertEqual(self.db.get('PH21')['stats']['military_supply_verified'],0)
 def test_csv_matches_json(self):
  with m.SOURCE.with_suffix('.csv').open(encoding='utf-8-sig',newline='') as f:
   rows=list(csv.DictReader(f))
  self.assertEqual(rows,[{k:str(v) for k,v in r.items()} for r in self.rows])
 def test_old_new_registration(self):
  a=self.db.get('PH21','VD-30852-18')['groups'];self.assertEqual(len(a),1);self.assertEqual(a[0]['observations'],2);self.assertIn('893100411024',a[0]['aliases'])
 def test_new_to_old_search(self):
  g=self.db.get('PH21','893100411124')['groups'][0];self.assertEqual(g['representative']['name'],'Berberin');self.assertIn('VD-30853-18',g['aliases'])
 def test_no_unknown_substitution(self):
  self.assertEqual(self.db.get('PH21','DEMO-DOES-NOT-EXIST')['total'],0)
 def test_accent_insensitive(self):
  self.assertEqual(self.db.get('PH21','thuoc mo boi da')['groups'][0]['representative']['name'],'Osapain')
 def test_multi_active_search(self):
  names=[g['representative']['name'] for g in self.db.get('PH21','paracetamol ibuprofen')['groups']]
  self.assertIn('Aphaxan',names);self.assertIn('Ecolbu 650',names)
 def test_org_filter(self):
  r=self.db.post('mil_drug_page_v16',{'org':'COPHAVINA150','query':'','offset':0,'limit':50})
  self.assertEqual(r['total'],17);self.assertTrue(all(g['representative']['org_code']=='COPHAVINA150' for g in r['groups']))
 def test_distinct_registrant(self):
  r=self.db.get('PH21','Erogyl')['groups'][0]['representative'];self.assertNotEqual(r['registrant'],r['manufacturer'])
 def test_source_required_and_safe(self):
  for url in ('http://dav.gov.vn/a.pdf','https://dav.gov.vn.evil.invalid/a.pdf','https://dav.gov.vn@evil.invalid/a.pdf','https://dav.gov.vn/a.html'):
   with self.assertRaises(ValueError):m.validate({**self.rows[0],'source_url':url})
 def test_unknown_manufacturer_denied(self):
  with self.assertRaises(ValueError):m.validate({**self.rows[0],'manufacturer':'Ampharco USA'})
 def test_invalid_registration(self):
  with self.assertRaises(ValueError):m.validate({**self.rows[0],'registration':123456789012})
 def test_invalid_renewal(self):
  with self.assertRaises(ValueError):m.validate({**self.rows[0],'previous_registration':''})
 def test_reject_claim(self):
  with self.assertRaises(ValueError):m.validate({**self.rows[0],'current_status':'active'})
 def test_filter_bad_input(self):
  for d in [{'org':'bad'},{'limit':1000},{'offset':-1},{'query':'a'*201},{'limit':True}]:
   with self.assertRaises(ValueError):self.db.post('mil_drug_page_v16',d)
 def test_paging(self):
  a=self.db.post('mil_drug_page_v16',{'limit':5,'offset':0});b=self.db.post('mil_drug_page_v16',{'limit':5,'offset':5})
  self.assertEqual(len(a['groups']),5);self.assertFalse({x['group_id'] for x in a['groups']}&{x['group_id'] for x in b['groups']})
 def test_seed_idempotent(self):
  DB(self.db.path);self.assertEqual(self.db.get('PH21')['stats']['source_observations'],43)
 def test_modified_evidence_not_overwritten(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):m.load(c,[{**self.rows[0],'name':'changed'}])
  self.assertEqual(self.db.get('PH21')['stats']['source_observations'],43)
 def test_duplicate_evidence_id(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):m.load(c,[self.rows[0],self.rows[0]])
 def test_db_tamper_detection(self):
  with self.db.connect() as c:c.execute("UPDATE mil_dav_evidence SET name='tampered' WHERE evidence_id=?",(self.rows[0]['evidence_id'],))
  with self.assertRaises(ValueError):self.db.get('PH21')
 def test_collision_flag(self):
  r=self.rows[0];g=m.group_rows([{**r,'registration':'893100410825'},{**r,'registration':'893100410824'}]);self.assertTrue(g[0]['link_conflict'])
 def test_no_inventory_change(self):
  self.assertEqual(len(self.db.get('PH05')['products']),13);self.assertEqual(self.db.get('PH06'),[])
 def test_ph05_integrated(self):
  self.assertEqual(self.db.get('PH05','VD-30852-18')['military_dav']['total'],1)
 def test_roles_read_only(self):
  for role in auth.ROLES:self.assertIn('PH21',auth.MODULES[role]);self.assertIn('mil_drug_page_v16',auth.ACTIONS[role]);self.assertNotIn('mil_dav_write_v16',auth.ACTIONS[role])
 def test_standalone_sqlite(self):
  p=Path(self.t.name)/'public.sqlite';stats=m.export_sqlite(p);self.assertEqual(stats['source_observations'],43)
  with sqlite3.connect(p) as c:
   self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok');self.assertEqual(c.execute("SELECT count(*) FROM sqlite_master WHERE type='table' AND name='patients'").fetchone()[0],0)
  with self.assertRaises(ValueError):m.export_sqlite(p)
if __name__=='__main__':unittest.main()
