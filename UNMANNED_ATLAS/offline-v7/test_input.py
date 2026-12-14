"""Self-contained checks for the V7 batch validation rules. No project records needed."""
import unittest
from copy import deepcopy
from build import validate

class Ingest(unittest.TestCase):
    def setUp(self):
        self.db=dict(version='6.0',items=[dict(id=str(i),name='Sample '+str(i)) for i in range(1000)],candidates6=[])
        self.measure=dict(label='test',axes=['X','Y'],mm=[100,250],raw=[10,25],unit='cm',approx=False)
        self.row=dict(id='1',name='Sample 1',url='https://example.org/info',extra=None,domain='example.org',checked='2026-12-14',sourceType='Hãng hoặc dự án gốc',status='recorded',configs=[self.measure],reason='')
        self.batch=dict(rows=[self.row],date='2026-12-14',notes={})
    def fail_batch(self):
        with self.assertRaises(ValueError):validate(self.db,self.batch)
    def test_valid(self):
        self.assertEqual(len(validate(self.db,self.batch)),1000)
    def test_duplicate(self):
        self.batch['rows'].append(deepcopy(self.row))
        self.fail_batch()
    def test_existing(self):
        self.db['items'][1]['measures']=[self.measure]
        self.fail_batch()
    def test_unmatched(self):
        self.row['name']='Wrong model'
        self.fail_batch()
    def test_unsafe_url(self):
        self.row['url']='javascript:void(0)'
        self.fail_batch()
    def test_change_unit(self):
        self.measure['unit']='meter'
        self.fail_batch()
    def test_zero(self):
        self.measure['mm'][0]=self.measure['raw'][0]=0
        self.fail_batch()
    def test_bad_factor(self):
        self.measure['mm'][1]=25
        self.fail_batch()
    def test_inch(self):
        self.measure.update(unit='in',raw=[1.5,2],mm=[38.1,50.8])
        validate(self.db,self.batch)
    def test_review_without_reason(self):
        self.row.update(status='review')
        self.fail_batch()
    def test_third_party(self):
        self.row.update(sourceType='Bên thứ ba')
        self.fail_batch()
    def test_repeated_axis(self):
        self.measure['axes']=['X','X']
        self.fail_batch()
    def test_duplicate_config(self):
        self.row['configs'].append(deepcopy(self.measure))
        self.fail_batch()
    def test_mismatched_domain(self):
        self.row['domain']='example.com'
        self.fail_batch()
    def test_pending_with_reason(self):
        self.row.update(status='review',reason='Version pending',sourceType='Bên thứ ba')
        validate(self.db,self.batch)

if __name__=='__main__':unittest.main(verbosity=2)
