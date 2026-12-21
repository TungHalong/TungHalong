import csv,copy,json,sqlite3,tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import market_drugs_v17 as m, auth_v15 as auth
from app import DB
class MarketTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.t=tempfile.TemporaryDirectory();cls.db=DB(cls.t.name+'/demo.sqlite');cls.rows,cls.co=m.read_inputs()
 @classmethod
 def tearDownClass(cls):cls.t.cleanup()
 def page(self,**kwargs):
  with self.db.connect() as c:return m.overview(c,**kwargs)
 def test_coverage(self):
  p=self.page(limit=1);self.assertEqual(p['stats']['documentary_observations'],1938);self.assertEqual(p['stats']['distinct_registration_ids'],1938);self.assertEqual([p['stats'][x] for x in ('grants','renewals','withdrawals')],[1341,589,8])
 def test_appendices(self):
  d=self.page(limit=1)['coverage']['documents'];self.assertEqual(sum(sum(x['expected'].values()) for x in d),1994);self.assertEqual(sum(x['extracted'] for x in d),1965);self.assertEqual(sum(len(y) for x in d for y in x['missing'].values()),29);self.assertEqual(sum(x['military_related'] for x in d),35)
 def test_all_individual_rows(self):
  for r in self.rows:self.assertIs(m.validate(r),r)
 def test_source_keys_unique(self):self.assertEqual(len({m.ident(r) for r in self.rows}),1938)
 def test_old_registration(self):
  a=self.page(q='VD-34346-20');self.assertEqual(a['total'],1);self.assertEqual(a['rows'][0]['registration_id'],'893110119225')
 def test_accent_insensitive(self):
  self.assertEqual(self.page(manufacturer='dược hậu giang',limit=1)['total'],self.page(manufacturer='duoc hau giang',limit=1)['total'])
 def test_exact_registration(self):self.assertEqual(self.page(q='893110104825')['rows'][0]['trade_name'],'Glucofine XR 750 mg')
 def test_same_brand_different_form(self):
  a=self.page(q='Aleucin')['rows'];self.assertEqual({x['registration_id'] for x in a},{'893100119925','893110228725'});self.assertEqual({x['dosage_form'] for x in a},{'Viên nén','Dung dịch tiêm'})
 def test_manufacturer_not_registrant(self):
  r=self.page(q='893610049625')['rows'][0];self.assertIn('OPV',r['manufacturer']);self.assertIn('Reliv',r['registrant']);self.assertNotEqual(r['manufacturer'],r['registrant'])
 def test_no_current_or_supply(self):
  p=self.page(limit=10);self.assertEqual(p['stats']['current_verified'],0);self.assertTrue(all(r['decision_gate']=='REVIEW_REQUIRED' and r['supply_status']=='NOT_VERIFIED' for r in p['rows']))
 def test_withdrawal(self):
  p=self.page(event='WITHDRAWAL');self.assertEqual(p['total'],8);self.assertTrue(all(r['withdrawal_evidence'] for r in p['rows']));self.assertIn('Không đồng nghĩa thu hồi mọi lô',p['withdrawal_notice'])
 def test_withdrawal_alias(self):
  p=self.page(q='VD-34362-20');r=p['rows'][0];self.assertEqual(r['event'],'WITHDRAWAL');self.assertEqual(r['registration_id'],'893100321100');self.assertEqual(r['withdrawal_evidence'][0]['decision_date'],'2025-02-24')
 def test_not_infer_by_name(self):
  p=self.page(q='paracetamol',limit=100);self.assertTrue(any(r['event']!='WITHDRAWAL' and not r['withdrawal_evidence'] for r in p['rows']))
 def test_2025_deadline_historical(self):
  r=next(x for x in self.rows if x['stated_valid_until']);p=self.page(q=r['registration_id']);self.assertEqual(p['rows'][0]['stated_valid_until'],'2025-12-31');self.assertEqual(p['rows'][0]['current_status'],'NOT_VERIFIED')
 def test_company_observations(self):
  p=self.page();self.assertEqual(p['company_total'],18);self.assertEqual(sum(x['link_status']=='COMPANY_ONLY' for x in p['company_rows']),11)
 def test_hapacol_mismatch(self):
  p=self.page(q='Hapacol 80');self.assertTrue(any(x['link_status']=='DIFFERENT_PRESENTATION' for x in p['company_rows']));self.assertTrue(any('1g' in x['packaging'] for x in p['rows']))
 def test_no_auto_company_insert(self):
  with self.db.connect() as c:
   self.assertEqual(c.execute("select count(*) from market_dav_v17 where id like 'TRAPHACO-%'").fetchone()[0],0)
   self.assertEqual(c.execute("select count(*) from market_company_v17").fetchone()[0],18)
 def test_page_disjoint(self):
  a=self.page(limit=5);b=self.page(offset=5,limit=5);self.assertFalse({m.ident(x) for x in a['rows']}&{m.ident(x) for x in b['rows']})
 def test_end_page(self):self.assertEqual(self.page(offset=1938)['rows'],[])
 def test_reject_inputs(self):
  for kw in [{'limit':0},{'limit':101},{'offset':-1},{'offset':True},{'event':'APPROVED'},{'q':'x'*201},{'manufacturer':[]},{'q':None}]:
   with self.subTest(kw=kw),self.assertRaises(ValueError):self.page(**kw)
 def test_sql_injection_literal(self):self.assertEqual(self.page(q="' OR 1=1 --")['total'],0)
 def test_reject_bad_source(self):
  r={**self.rows[0],'source_url':'https://dav.gov.vn.evil.invalid/a.pdf'}
  with self.assertRaises(ValueError):m.validate(r)
 def test_reject_fake_validity(self):
  with self.assertRaises(ValueError):m.validate({**self.rows[0],'stated_validity_years':99})
 def test_reject_company_host(self):
  with self.assertRaises(ValueError):m.validate_company({**self.co[0],'source_url':'https://evil.invalid/a'})
 def test_reject_duplicate_batch(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):m.load(c,[self.rows[0],self.rows[0]],[])
 def test_no_overwrite(self):
  with self.db.connect() as c:
   with self.assertRaises(ValueError):m.load(c,[{**self.rows[0],'trade_name':'FAKE'}],[])
 def test_tamper_detected(self):
  with sqlite3.connect(':memory:') as c:
   m.setup(c);r=self.rows[0];c.execute('update market_dav_v17 set row_json=? where id=?',(json.dumps({**r,'trade_name':'FAKE'}),m.ident(r)))
   with self.assertRaises(ValueError):m.overview(c,q=r['registration_id'])
 def test_idempotent_seed(self):
  with self.db.connect() as c:m.setup(c)
  self.assertEqual(self.page(limit=1)['stats']['documentary_observations'],1938)
 def test_no_inventory_change(self):
  a=self.db.get('PH01')['counts'];self.db.get('PH22');self.db.post('market_page_v17',{'event':'WITHDRAWAL'});b=self.db.get('PH01')['counts'];self.assertEqual(a,b)
 def test_ph05_integration(self):
  j=self.db.get('PH05','paracetamol');self.assertIn('military_dav',j);self.assertGreater(j['market_dav']['total'],0)
 def test_ph21_unchanged(self):self.assertEqual(self.db.get('PH21')['stats']['source_observations'],43)
 def test_all_roles_read_only(self):
  for role in auth.ROLES:self.assertIn('PH22',auth.MODULES[role]);self.assertIn('market_page_v17',auth.ACTIONS[role]);self.assertNotIn('market_write_v17',auth.ACTIONS[role])
 def test_unknown_post_field(self):
  with self.assertRaises(ValueError):self.db.post('market_page_v17',{'approved':True})
 def test_export(self):
  with tempfile.TemporaryDirectory() as t:
   paths=[Path(t)/n for n in ('public.sqlite','dav.csv','companies.csv')];m.export(*paths)
   with sqlite3.connect(paths[0]) as c:
    self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok');self.assertEqual({x[0] for x in c.execute("select name from sqlite_master where type='table'")},{'market_dav_v17','market_company_v17'})
   with paths[1].open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f))),1938)
   with paths[2].open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f))),18)
   with self.assertRaises(ValueError):m.export(*paths)
if __name__=='__main__':unittest.main(verbosity=2)
