import unittest,sqlite3,tempfile,json,itertools
from pathlib import Path
import national_drugs_v20 as n,drug_evidence_v20 as e,withdrawal_v20 as w,company_v20 as co,skin_review_v20 as sk,national_drugs_v19 as old,market_drugs_v17 as market,app,auth_v15
class V20(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.db=app.DB(str(Path(cls.t.name)/'demo.sqlite'));cls.c=cls.db.connect()
 @classmethod
 def tearDownClass(cls):cls.c.close();cls.t.cleanup()
 def test_counts(self):
  s=n.stats(self.c);self.assertEqual((s['documentary_observations'],s['distinct_registration_ids'],s['documents'],s['military_name_matches']),(9168,9164,38,99))
 def test_update_boundary(self):
  self.assertEqual(old.stats(self.c)['documentary_observations'],8217)
  self.assertEqual(self.c.execute('SELECT count(*) FROM national_additions_v20').fetchone()[0],951)
 def test_reconstruct_coverage(self):
  for d in n.coverage()['v20_addition']['documents']:
   self.assertEqual(d['extracted'],sum(a['extracted'] for a in d['appendices']))
   self.assertEqual(d['expected'],sum(a['expected'] for a in d['appendices']))
 def test_projection(self):
  self.assertEqual(e.stats(self.c)['rows'],9168);self.assertEqual(e.stats(self.c)['distinct_composition_strings'],5945)
  self.assertEqual(e.stats(self.c)['clinical_equivalence_verified'],0)
 def test_end_page(self):
  self.assertEqual(len(n.overview(self.c,offset=9167)['rows']),1);self.assertEqual(n.overview(self.c,offset=9168)['rows'],[])
  self.assertEqual(len(e.page(self.c,offset=9167)['rows']),1)
 def test_literal_search_no_auto_equiv(self):
  r=e.page(self.c,query='Paracetamol',limit=2)['rows'];self.assertTrue(r)
  for x in r:self.assertEqual(x['current_status'],'NOT_VERIFIED')
 def test_exact_number_mention(self):
  j=w.page(self.c,'893110503924');self.assertEqual(j['total'],1);self.assertEqual(j['rows'][0]['document'],'287/QĐ-QLD (2026)');self.assertEqual(j['current_status'],'NOT_VERIFIED')
 def test_zero_does_not_clear(self):
  j=w.page(self.c,'999999999999');self.assertEqual(j['total'],0);self.assertEqual(j['decision_gate'],'REVIEW_REQUIRED')
 def test_all_mentions(self):
  self.assertEqual(w.page(self.c,limit=100)['total'],94);self.assertEqual(len(w.page(self.c,offset=90)['rows']),4)
 def test_query_without_history(self):
  # A number mention must remain visible even when no grant/renewal row is found.
  candidates=[x['registration_number'] for x in w.page(self.c,limit=100)['rows']]
  reg=next(x for x in candidates if not self.c.execute('SELECT 1 FROM national_dav_v20 WHERE registration_id=? OR previous_registration_id=?',(x,x)).fetchone())
  j=n.overview(self.c,reg);self.assertEqual(j['total'],0);self.assertEqual(j['query_withdrawal_mentions'][0]['registration_number'],reg)
 def test_inexact_query_reject(self):
  for query in ['89311','8931105039241','893110503924 OR 1=1','VD-1-221','<script>']:
   with self.assertRaises(ValueError):w.page(self.c,query)
 def test_tamper_withdrawal(self):
  row=w.inputs()['rows'][0].copy();row['source_url']='https://example.org/fake'
  with self.assertRaises(ValueError):w.validate(row)
  row=w.inputs()['rows'][0].copy();row['source_lines']=[0]
  with self.assertRaises(ValueError):w.validate(row)
 def test_company_counts(self):
  self.assertEqual(co.overview(self.c)['stats']['company_observations'],30)
  self.assertEqual(market.overview(self.c)['stats']['company_observations'],18)
 def test_company_extended_release_distinction(self):
  rows=co.extra(self.c,'Metformin STELLA')
  self.assertEqual(len(rows),3)
  self.assertIn('phóng thích kéo dài',next(r['dosage_form'] for r in rows if '1000' in r['trade_name']))
 def test_no_auto_links(self):
  self.assertTrue(all(r['candidate_dav_registration']=='' and r['link_status']=='COMPANY_ONLY' for r in co.extra(self.c)))
 def test_company_tamper(self):
  r=co.inputs()[0].copy();r['candidate_dav_registration']='123456789012'
  with self.assertRaises(ValueError):co.validate(r)
 def test_roles(self):
  for role in auth_v15.ROLES:
   self.assertIn('PH25',auth_v15.MODULES[role]);self.assertIn('PH26',auth_v15.MODULES[role])
   for action in ('withdrawal_page_v20','national_page_v20','drug_evidence_page_v20','skin_review_v20'):self.assertIn(action,auth_v15.ACTIONS[role])
   self.assertNotIn('withdrawal_write_v20',auth_v15.ACTIONS[role])
 def test_clinical_cards(self):
  self.assertEqual(len(self.db.get('PH10')['cards']),54)
  for q in ('sốt mò','rắn cắn','viêm màng não','viêm gan b'):self.assertTrue(self.db.get('PH10',q)['cards'])
 def test_skin_all_flag_combinations(self):
  obs={k:v[1] for k,v in sk.OPTIONS.items()}
  for vals in itertools.product(('yes','no','unknown'),repeat=5):
   j=sk.review({'flags':dict(zip(sk.FLAGS,vals)),'observations':obs})
   expected='urgent_review' if 'yes' in vals else 'incomplete' if 'unknown' in vals else 'human_review_required'
   self.assertEqual(j['level'],expected);self.assertFalse(j['clinical_clearance']);self.assertIsNone(j['diagnosis'])
 def test_skin_missing_observation(self):
  d={'flags':dict.fromkeys(sk.FLAGS,'no'),'observations':{k:'unknown' for k in sk.OPTIONS}}
  self.assertEqual(sk.review(d)['level'],'incomplete')
  d['flags']['breathing']='yes'; self.assertEqual(sk.review(d)['level'],'urgent_review')
 def test_skin_reject_identifiers(self):
  d={'flags':dict.fromkeys(sk.FLAGS,'no'),'observations':{k:'unknown' for k in sk.OPTIONS},'photo':'data:image/jpeg;base64,TEST'}
  with self.assertRaises(ValueError):sk.review(d)
 def test_action_isolation(self):
  count=self.db.get('PH01')['counts']
  self.db.post('skin_review_v20',{'flags':dict.fromkeys(sk.FLAGS,'unknown'),'observations':{k:'unknown' for k in sk.OPTIONS}})
  self.db.post('withdrawal_page_v20',{'query':'893110503924'})
  self.assertEqual(self.db.get('PH01')['counts'],count)
 def test_db_integrity(self):self.assertEqual(self.c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
 def test_no_supply_clearance(self):
  self.assertEqual(n.stats(self.c)['current_verified'],0);self.assertEqual(n.stats(self.c)['supply_verified'],0);self.assertEqual(self.db.get('PH26')['ai_gate'],'BLOCKED_UNVALIDATED')
if __name__=='__main__':unittest.main(verbosity=2)
