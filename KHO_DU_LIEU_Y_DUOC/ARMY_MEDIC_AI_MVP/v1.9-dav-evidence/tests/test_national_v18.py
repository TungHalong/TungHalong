import csv,json,sqlite3,tempfile,unittest,time
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import national_drugs_v18 as n
import app,auth_v15
class NationalData(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.c=sqlite3.connect(':memory:');n.setup(cls.c);cls.rows=n.inputs()
 @classmethod
 def tearDownClass(cls):cls.c.close()
 def test_coverage(self):
  d=n.coverage();self.assertEqual(len(d['documents']),15)
  self.assertEqual(sum(x['expected'] for x in d['documents']),3662);self.assertEqual(sum(x['extracted'] for x in d['documents']),3645);self.assertEqual(sum(len(a['missing']) for x in d['documents'] for a in x['appendices']),17)
  self.assertFalse(d['portal_export_verified']);self.assertEqual(d['portal_displayed_original_records'],55158)
 def test_counts(self):
  s=n.stats(self.c);self.assertEqual((s['documentary_observations'],s['distinct_registration_ids'],s['documents'],s['grants'],s['renewals'],s['withdrawals']),(5618,5615,20,3129,2481,8));self.assertEqual(s['current_verified'],0);self.assertEqual(s['supply_verified'],0)
 def test_scope(self):
  self.assertEqual(n.overview(self.c,scope='FOREIGN',limit=1)['total'],617);self.assertEqual(n.overview(self.c,scope='DOMESTIC',limit=1)['total'],4993);self.assertEqual(n.overview(self.c,scope='UNSPECIFIED',limit=1)['total'],8)
 def test_military_filter(self):
  j=n.overview(self.c,military_only=True,limit=100);self.assertEqual(j['total'],75);self.assertTrue(all(r['military_name_match'] for r in j['rows']))
 def test_vietnamese_fold(self):
  a=n.overview(self.c,'dược phẩm',limit=1);b=n.overview(self.c,'duoc pham',limit=1);self.assertEqual(a['total'],b['total']);self.assertGreater(a['total'],0)
 def test_paracetamol(self):
  j=n.overview(self.c,'paracetamol',limit=100);self.assertEqual(j['total'],304);self.assertTrue(all('paracetamol' in n.fold(r['composition']+' '+r['trade_name']+' '+r['manufacturer']+' '+r['registrant']) for r in j['rows']))
 def test_exact_old_reg(self):
  r=next(r for r in self.rows if r['previous_registration_id']);j=n.overview(self.c,r['previous_registration_id']);self.assertIn(r['registration_id'],j['rows'][0]['trace']['aliases'])
 def test_withdrawal(self):
  j=n.overview(self.c,'VD-34362-20');self.assertTrue(any(r['trace']['withdrawal_evidence'] for r in j['rows']));self.assertTrue(all(r['current_status']=='NOT_VERIFIED' for r in j['rows']))
 def test_no_previous_inferred(self):
  rs=[r for r in self.rows if r['event']=='RENEWAL' and not r['previous_registration_id']];self.assertEqual(len(rs),7)
  for r in rs:self.assertEqual(r['previous_registration_id'],'')
 def test_collision_trace(self):
  ids=[x[0] for x in self.c.execute('SELECT registration_id FROM national_dav_v18 GROUP BY registration_id HAVING count(*)>1')];self.assertEqual(len(ids),3)
  for i in ids:self.assertTrue(n.component(self.c,i)['same_number_multiple_rows'])
 def test_paging(self):
  a=n.overview(self.c,limit=50);b=n.overview(self.c,offset=50,limit=50);self.assertFalse({r['evidence_id'] for r in a['rows']}&{r['evidence_id'] for r in b['rows']})
  self.assertEqual(len(n.overview(self.c,offset=5617,limit=50)['rows']),1);self.assertEqual(n.overview(self.c,offset=5618)['rows'],[])
 def test_errors(self):
  for kwargs in ({'limit':0},{'limit':101},{'offset':-1},{'offset':True},{'scope':'bad'},{'event':'bad'},{'year':2025},{'military_only':'true'},{'q':'a'*201},{'manufacturer':'a'*251}):
   with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):n.overview(self.c,**kwargs)
 def test_injection(self):
  self.assertEqual(n.overview(self.c,"' OR 1=1 --")['total'],0)
 def test_idempotence(self):
  n.load(self.c,self.rows);self.assertEqual(n.stats(self.c)['documentary_observations'],5618)
 def test_reject_changed_record(self):
  r=dict(self.rows[0]);r['composition']='DEMO altered';before=n.stats(self.c)
  with self.assertRaises(ValueError):n.load(self.c,[r])
  self.assertEqual(n.stats(self.c),before)
 def test_reject_bad_source(self):
  r=dict(self.rows[0]);r['source_url']='https://example.com/doc.pdf'
  with self.assertRaises(ValueError):n.load(self.c,[r])
 def test_reject_bad_stt(self):
  r=dict(self.rows[0]);r['stt']=999999
  with self.assertRaises(ValueError):n.load(self.c,[r])
 def test_csv_sqlite(self):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t);s=n.export(d/'national.sqlite',d/'national.csv');self.assertEqual(s['documentary_observations'],5618)
   with sqlite3.connect(d/'national.sqlite') as c:
    self.assertEqual(c.execute('PRAGMA integrity_check').fetchone()[0],'ok')
    self.assertEqual([r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")],['national_dav_v18'])
   with (d/'national.csv').open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f))),5618)
   with self.assertRaises(ValueError):n.export(d/'national.sqlite',d/'national.csv')
 def test_app_isolation(self):
  with tempfile.TemporaryDirectory() as t:
   db=app.DB(str(Path(t)/'app.sqlite'));j=db.get('PH23');self.assertEqual(j['stats']['documentary_observations'],8217)
   with db.connect() as c:
    self.assertLess(c.execute('SELECT count(*) FROM products').fetchone()[0],5618);self.assertEqual(c.execute('SELECT count(*) FROM local_users').fetchone()[0],0)
   self.assertIn('national_dav',db.get('PH05'))
   with self.assertRaises(ValueError):db.post('national_page_v18',{'approved':True})
 def test_roles(self):
  for role in auth_v15.ROLES:self.assertIn('PH23',auth_v15.MODULES[role]);self.assertIn('national_page_v18',auth_v15.ACTIONS[role]);self.assertNotIn('national_write_v18',auth_v15.ACTIONS[role])
if __name__=='__main__':unittest.main(verbosity=2)
