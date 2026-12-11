import unittest,json,copy
from editor_v093 import compile_draft,approve
class Tests(unittest.TestCase):
    def setUp(self):
        self.s={'s':'Thu vien mo cua.'}; self.m={'v':{'approved':True}}; self.sl={'c':{'kind':'anchor','speaker':'a','seconds':5}}
        self.o={'title':'Demo','cues':[{'id':'c','kind':'anchor','speaker':'a','spoken':'Thu vien mo cua.','caption':'Thu vien','evidence':[{'source':'s','excerpt':'Thu vien mo cua.'}],'visual':'v'}]}
    def draft(self): return compile_draft(json.dumps(self.o),self.s,self.m,self.sl)
    def review(self,d): return dict(revision=d['revision'],reviewer='local',semantic_checked=True,pronunciation_checked=True,visual_checked=True)
    def test_ok(self): self.assertFalse(self.draft()['publishable'])
    def test_approve(self):
        d=self.draft(); self.assertEqual(approve(d,self.review(d))['status'],'SCRIPT_REVIEWED')
    def test_excerpt(self):
        self.o['cues'][0]['evidence'][0]['excerpt']='invented'
        with self.assertRaises(ValueError): self.draft()
    def test_media(self):
        self.m['v']['approved']=False
        with self.assertRaises(ValueError): self.draft()
    def test_speaker(self):
        self.o['cues'][0]['speaker']='b'
        with self.assertRaises(ValueError): self.draft()
    def test_stale(self):
        d=self.draft(); r=self.review(d); self.o['title']='changed'
        with self.assertRaises(ValueError): approve(self.draft(),r)
    def test_tamper(self):
        d=self.draft(); r=self.review(d); d['title']='changed'
        with self.assertRaises(ValueError): approve(d,r)
    def test_budget(self):
        self.sl['c']['seconds']=0.1; d=self.draft()
        with self.assertRaises(ValueError): approve(d,self.review(d))
    def test_missing(self):
        self.o['cues']=[]
        with self.assertRaises(ValueError): self.draft()
    def test_semantic_gap(self):
        self.o['cues'][0]['spoken']='99 nguoi.'; d=self.draft(); self.assertTrue(d['cues'][0]['semantic_review_required']); self.assertFalse(d['publishable'])
    def test_review(self):
        d=self.draft(); r=self.review(d); r['semantic_checked']=False
        with self.assertRaises(ValueError): approve(d,r)
    def test_duplicate_key(self):
        with self.assertRaises(ValueError): compile_draft('{"title":"a","title":"b"}',self.s,self.m,self.sl)
