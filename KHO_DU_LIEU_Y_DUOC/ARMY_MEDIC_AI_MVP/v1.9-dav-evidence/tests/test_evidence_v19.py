import sqlite3,unittest,tempfile
from pathlib import Path
import national_drugs_v19 as n, drug_evidence_v19 as e, auth_v15 as a, app
class Evidence(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=sqlite3.connect(':memory:');n.setup(cls.c);e.setup(cls.c)
 @classmethod
 def tearDownClass(cls):cls.c.close()
 def test_exact_total(self):
  self.assertEqual(n.stats(self.c)['documentary_observations'],8217);self.assertEqual(e.stats(self.c)['rows'],8217)
 def test_increase(self):
  cov=n.coverage()['v19_addition'];self.assertEqual(sum(x['extracted'] for x in cov['documents']),2599);self.assertEqual(cov['quarantine_count'],4)
 def test_reg_and_scope(self):
  s=n.stats(self.c);self.assertEqual((s['distinct_registration_ids'],s['documents'],s['foreign'],s['military_name_matches']),(8213,34,2214,96))
 def test_integrity(self):self.assertEqual(self.c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
 def test_field(self):
  j=e.page(self.c,'paracetamol','composition');self.assertGreater(j['total'],0)
  self.assertTrue(all('paracetamol' in n.fold(r['composition']) for r in j['rows']))
 def test_blank_and_pagination(self):
  self.assertEqual(e.page(self.c,offset=8216)['total'],8217)
  self.assertEqual(len(e.page(self.c,offset=8216)['rows']),1);self.assertEqual(e.page(self.c,offset=8217)['rows'],[])
 def test_literal(self):
  r=e.page(self.c,'paracetamol')['rows'][0];q=r['composition'];j=e.page(self.c,q,match='exact_literal')
  self.assertEqual(j['total'],r['composition_literal_count']);self.assertTrue(all(e.literal(x['composition'])==e.literal(q) for x in j['rows']))
 def test_literal_units_and_salts(self):
  for a,b in [('100 mg','0.1 g'),('A HCl','A'),('A + B','B + A'),('5 mg','5 MG')]:self.assertNotEqual(e.literal(a),e.literal(b))
  self.assertEqual(e.literal('A  B'),'A B')
 def test_military(self):self.assertEqual(e.page(self.c,military_only=True)['total'],96)
 def test_input_validation(self):
  for kw in ({'field':'id; drop table'},{'limit':101},{'offset':True},{'match':'bad'},{'field':'trade_name','match':'exact_literal'},{'query':'a'*201},{'military_only':1}):
   with self.assertRaises(ValueError):e.page(self.c,**kw)
 def test_sql_injection(self):self.assertEqual(e.page(self.c,"' OR 1=1--")['total'],0)
 def test_compare(self):
  a,b=e.page(self.c,limit=2)['rows'];j=e.compare(self.c,a['evidence_id'],b['evidence_id'])
  self.assertEqual(j['clinical_equivalence'],'NOT_ESTABLISHED');self.assertEqual(j['clinical_gate'],'REVIEW_REQUIRED');self.assertEqual(len(j['fields']),len(e.FIELDS))
 def test_compare_ids(self):
  i=e.page(self.c,limit=1)['rows'][0]['evidence_id']
  for a,b in [(i,i),(i,'nonexistent'),(True,i)]:
   with self.assertRaises(ValueError):e.compare(self.c,a,b)
 def test_trace(self):
  i=self.c.execute("select registration_id from national_dav_v19 where previous_registration_id<>'' limit 1").fetchone()[0]
  t=n.component(self.c,i);self.assertTrue(t['explicit_edges']);self.assertEqual(t['decision_gate'],'REVIEW_REQUIRED');self.assertIn('cycle',t)
 def test_permissions(self):
  for role in a.ROLES:
   self.assertIn('PH24',a.MODULES[role])
   for action in ('national_page_v19','drug_evidence_page_v19','drug_evidence_compare_v19'):self.assertIn(action,a.ACTIONS[role])
   self.assertNotIn('drug_evidence_write_v19',a.ACTIONS[role])
 def test_app_isolation(self):
  with tempfile.TemporaryDirectory() as t:
   d=app.DB(str(Path(t)/'demo.sqlite'));self.assertEqual(d.get('PH23')['total'],8217);self.assertEqual(d.get('PH24')['total'],8217)
   self.assertEqual(d.post('drug_evidence_page_v19',{'military_only':True})['total'],96)
   with self.assertRaises(ValueError):d.post('drug_evidence_page_v19',{'approved':True})
   with d.connect() as c:self.assertLess(c.execute('SELECT count(*) FROM products').fetchone()[0],8217)
