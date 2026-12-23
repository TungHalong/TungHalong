import sys,tempfile,unittest,sqlite3,json,concurrent.futures
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import DB,FLAGS
class Advanced(unittest.TestCase):
 def setUp(self):self.t=tempfile.TemporaryDirectory();self.path=self.t.name+'/demo.sqlite';self.db=DB(self.path)
 def tearDown(self):self.t.cleanup()
 def product(self,reg='TEST-A',name='DEMO PRODUCT'):
  return dict(reg=reg,name=name,ingredients=[dict(name='DEMO ACTIVE',strength='DEMO UNIT')],form='DEMO',route='DEMO',release='DEMO',source_url='https://dav.gov.vn',decision='DEMO',expiry='2035-01-01')
 def stage(self,*rows,origin='DEMO SOURCE'):return self.db.post('stage_import',dict(rows=list(rows),origin=origin,declared_count=len(rows)))
 def lot(self,lot='DEMO-L1',qty=10,expiry='2035-01-01',unit='DEMO'):
  self.db.post('lot',dict(reg='890100221626',lot=lot,qty=qty,expiry=expiry,unit=unit))
 def plan(self,qty=12):return self.db.post('stock_plan',dict(reg='890100221626',unit='DEMO',qty=qty,asof='2026-12-21'))
 def op(self,key='DEMO-OP1',delta=-2):return self.db.post('stock_adjust_once',dict(key=key,id=1,delta=delta,reason='DEMO'))
 def visit(self):return self.db.post('visit',dict(patient='DEMO-001',symptoms='DEMO',observations='DEMO',flags=dict.fromkeys(FLAGS,'unknown')))['id']
 def test_observed(self):self.assertEqual(self.db.get('PH16')['coverage']['products'],13)
 def test_catalog_page(self):
  r=self.db.post('catalog_page',dict(query='',offset=10,limit=5));self.assertEqual(r['total'],13);self.assertEqual(len(r['rows']),3);self.assertIsNone(r['next_offset'])
 def test_catalog_limit(self):
  with self.assertRaises(ValueError):self.db.post('catalog_page',dict(query='',offset=0,limit=501))
 def test_cards(self):self.assertTrue({'REF-DENGUE','REF-FLU','REF-SCABIES','REF-DIARR','REF-HEPA','REF-HEAT'} <= {x['id'] for x in self.db.get('PH16')['cards']})
 def test_stage(self):self.assertEqual(self.stage(self.product())['accepted'],1)
 def test_replay(self):
  self.stage(self.product());self.assertTrue(self.stage(self.product())['replay'])
 def test_cross_batch_duplicate(self):
  self.stage(self.product());self.assertEqual(self.stage(self.product(),origin='OTHER')['unchanged'],1)
 def test_conflict(self):
  self.stage(self.product());self.assertEqual(self.stage(self.product(name='NEW'))['conflicts'],1)
  self.assertEqual(self.db.get('PH05','TEST-A')['products'][0]['name'],'DEMO PRODUCT')
 def test_atomic_failure(self):
  bad=self.product('TEST-B');bad['source_url']='https://fake.invalid'
  with self.assertRaises(ValueError):self.stage(self.product(),bad)
  self.assertEqual(self.db.get('PH16')['coverage']['products'],13)
  self.assertEqual(len(self.db.get('PH16')['batches']),0)
 def test_count_mismatch(self):
  with self.assertRaises(ValueError):self.db.post('stage_import',dict(rows=[self.product()],origin='DEMO',declared_count=2))
 def test_duplicate_same_batch(self):
  with self.assertRaises(ValueError):self.stage(self.product(),self.product())
 def test_restart(self):
  self.stage(self.product());before=len(self.db.get('PH16')['revisions']);self.db=DB(self.path);self.assertEqual(len(self.db.get('PH16')['revisions']),before)
 def test_review(self):
  self.stage(self.product());r=self.db.get('PH16')['revisions'][0]
  a=self.db.post('review_revision',dict(id=r['id'],actor='DEMO-A',reason='DEMO',state='documented'))
  self.assertFalse(a['clinical_approved'])
 def test_no_approval(self):
  with self.assertRaises(ValueError):self.db.post('review_revision',dict(id=1,actor='DEMO-A',reason='DEMO',state='approved'))
 def test_review_no_real_actor(self):
  with self.assertRaises(ValueError):self.db.post('review_revision',dict(id=1,actor='A',reason='DEMO',state='documented'))
 def test_fefo_order(self):
  self.lot(expiry='2035-01-01');self.lot('DEMO-L2',qty=5,expiry='2030-01-01')
  self.assertEqual([a['id'] for a in self.plan()['plan']],[2,1])
 def test_fefo_partial(self):
  self.lot(qty=5);self.assertEqual(self.plan()['unfilled'],7)
 def test_expiry_exclusion(self):
  self.lot(expiry='2026-12-21');self.assertEqual(self.plan()['excluded'][0]['reason'],'expired')
 def test_unit_exclusion(self):
  self.lot(unit='OTHER');self.assertEqual(self.plan()['excluded'][0]['reason'],'unit_mismatch')
 def test_lot_hold(self):
  self.lot();self.db.post('lot_hold',dict(id=1,reason='DEMO'));self.assertEqual(self.plan()['excluded'][0]['reason'],'blocked')
 def test_product_hold(self):
  self.lot();self.db.post('product_hold',dict(reg='890100221626',actor='DEMO-A',evidence='DEMO'));self.assertEqual(self.plan()['excluded'][0]['reason'],'blocked')
 def test_hold_old_adjust(self):
  self.lot();self.db.post('lot_hold',dict(id=1,reason='DEMO'))
  with self.assertRaises(ValueError):self.db.post('adjust',dict(id=1,delta=-1,reason='DEMO'))
 def test_hold_new_adjust(self):
  self.lot();self.db.post('lot_hold',dict(id=1,reason='DEMO'))
  with self.assertRaises(ValueError):self.op()
 def test_idempotent_adjust(self):
  self.lot();self.op();self.assertTrue(self.op()['replay']);self.assertEqual(self.db.get('PH06')[0]['qty'],8)
 def test_key_conflict(self):
  self.lot();self.op()
  with self.assertRaises(ValueError):self.op(delta=-3)
 def test_stock_underflow(self):
  self.lot()
  with self.assertRaises(ValueError):self.op(delta=-11)
 def test_concurrent_same_key(self):
  self.lot()
  with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:rs=list(pool.map(lambda _:self.op(),range(8)))
  self.assertEqual(sum(not x['replay'] for x in rs),1);self.assertEqual(self.db.get('PH06')[0]['qty'],8)
 def test_reconcile(self):
  self.lot();self.op();r=self.db.post('reconcile',{});self.assertEqual(r['discrepancies'],[]);self.assertEqual(r['integrity'],'ok')
 def test_reconcile_corruption(self):
  self.lot()
  with self.db.connect() as c:c.execute('UPDATE lots SET qty=9')
  self.assertEqual(len(self.db.post('reconcile',{})['discrepancies']),1)
 def test_visit_notes(self):
  v=self.visit();self.db.post('visit_note',dict(visit=v,actor='DEMO-A',note='DEMO'));r=self.db.post('handover_summary',dict(visit=v));self.assertEqual(len(r['notes']),1);self.assertEqual(r['flags_level'],'incomplete')
 def test_note_invalid_visit(self):
  with self.assertRaises(sqlite3.IntegrityError):self.db.post('visit_note',dict(visit=999,actor='DEMO-A',note='DEMO'))
 def test_backup_restore(self):
  self.stage(self.product());self.lot();self.op();path=self.t.name+'/backup.sqlite';self.db.backup(path);other=DB(path);self.assertEqual(other.get('PH06')[0]['qty'],8);self.assertEqual(other.get('PH16')['coverage']['products'],14);self.assertEqual(other.post('reconcile',{})['discrepancies'],[])
if __name__=='__main__':unittest.main(verbosity=2)
