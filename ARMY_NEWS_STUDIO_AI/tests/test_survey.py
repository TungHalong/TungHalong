import unittest
from survey_video import review_intervals,timing_summary

def shot(a=1,b=2,n=1,layout='single_left'):
    return dict(start_s=a,end_s=b,presenters_visible=n,layout=layout)

class SurveyTests(unittest.TestCase):
    def test_single(self): self.assertEqual(review_intervals([shot()],10)['single_s'],1)
    def test_dual(self): self.assertEqual(review_intervals([shot(n=2,layout='dual')],10)['dual_s'],1)
    def test_total(self): self.assertEqual(review_intervals([shot(),shot(3,5,2,'dual')],10)['reviewed_studio_share_percent'],30)
    def test_empty(self): self.assertEqual(review_intervals([],10)['max_simultaneous_presenters'],0)
    def test_overlap(self):
        with self.assertRaises(ValueError): review_intervals([shot(),shot(1.5,3)],10)
    def test_outside(self):
        with self.assertRaises(ValueError): review_intervals([shot(9,11)],10)
    def test_invalid_layout(self):
        with self.assertRaises(ValueError): review_intervals([shot(layout='other')],10)
    def test_mismatch(self):
        with self.assertRaises(ValueError): review_intervals([shot(n=2)],10)
    def test_bool(self):
        with self.assertRaises(ValueError): review_intervals([shot(n=True)],10)
    def test_invalid_duration(self):
        with self.assertRaises(ValueError): review_intervals([],0)
    def test_uniform(self): self.assertFalse(timing_summary([0,.04,.08])['nonuniform_timing_observed'])
    def test_nonuniform(self): self.assertTrue(timing_summary([0,.02,.08])['nonuniform_timing_observed'])
    def test_duplicate(self):
        with self.assertRaises(ValueError): timing_summary([0,.04,.04])
    def test_no_frames(self):
        with self.assertRaises(ValueError): timing_summary([])
    def test_nan(self):
        with self.assertRaises(ValueError): timing_summary([0,float('nan')])
