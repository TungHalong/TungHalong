import copy
import json
import unittest
from intake import build_intake, facts_current, candidate_schema
from ledger import assemble


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.s={'s1':'Co 12 sach.', 's2':'Co 15 sach.'}
        self.t={'count':dict(event='demo',field='quantity',question='So sach?',cardinality='single',required=True)}
        self.o={'candidates':[dict(target='count',source='s1',excerpt='Co 12 sach.',value='12'),
                              dict(target='count',source='s2',excerpt='Co 15 sach.',value='15')]}
    def draft(self): return build_intake(json.dumps(self.o),self.s,self.t)
    def review(self,d):
        cid=d['findings']['count']['candidate_ids'][0]
        return dict(revision=d['revision'],reviewer='local',resolutions={'count':dict(
            selected=[dict(candidate=cid,spoken='Co 12 sach.',caption='12 sach')],reason='Checked original source',checked=True)})
    def approve(self,d,r=None): return facts_current(d,r or self.review(d),self.s,self.t)
    def reject(self):
        with self.assertRaises(ValueError): self.draft()
    def test_conflict(self): self.assertEqual(self.draft()['findings']['count']['status'],'VALUE_DISCREPANCY')
    def test_same_value(self):
        self.o['candidates'][1]['value']=' 12 '; self.assertEqual(self.draft()['findings']['count']['status'],'NEEDS_REVIEW')
    def test_missing(self):
        self.o['candidates']=[]; self.assertEqual(self.draft()['findings']['count']['status'],'MISSING')
    def test_invented_quote(self): self.o['candidates'][0]['excerpt']='99'; self.reject()
    def test_ambiguous_quote(self): self.s['s1']+=' Co 12 sach.'; self.reject()
    def test_unknown_source(self): self.o['candidates'][0]['source']='unknown'; self.reject()
    def test_unknown_target(self): self.o['candidates'][0]['target']='unknown'; self.reject()
    def test_model_approval(self): self.o['candidates'][0]['approved']=True; self.reject()
    def test_duplicate(self): self.o['candidates'].append(self.o['candidates'][0]); self.reject()
    def test_input_limit(self): self.s['long']='x'*60001; self.reject()
    def test_invalid_field(self): self.t['count']['field']='unknown'; self.reject()
    def test_duplicate_json(self):
        with self.assertRaises(ValueError): build_intake('{"candidates":[],"candidates":[]}',self.s,self.t)
    def test_fact_bridge(self):
        d=self.draft(); r=self.approve(d); cid=next(iter(r['facts']))
        slots={'c':dict(kind='anchor',speaker='a',seconds=10,allowed_facts=[cid],allowed_visuals=['v'])}
        plan=assemble(json.dumps({'cues':[dict(id='c',facts=[cid],visual='v',transition='none')]}),self.s,r['facts'],{'v':{'approved':True}},slots)
        self.assertEqual(plan['rows'][0]['spoken'],'Co 12 sach.'); self.assertFalse(plan['publishable'])
    def test_unresolved_conflict(self):
        d=self.draft(); r=self.review(d); r['resolutions']['count']['selected']=[]
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_multiple_single(self):
        d=self.draft(); r=self.review(d); r['resolutions']['count']['selected'].append(dict(candidate=d['findings']['count']['candidate_ids'][1],spoken='15',caption='15'))
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_unchecked(self):
        d=self.draft(); r=self.review(d); r['resolutions']['count']['checked']=False
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_blank_reason(self):
        d=self.draft(); r=self.review(d); r['resolutions']['count']['reason']=' '
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_stale_unselected_source(self):
        d=self.draft(); r=self.review(d); self.s['s2']+=' updated'
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_changed_targets(self):
        d=self.draft(); r=self.review(d); self.t['count']['question']='Different count?'
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_tampered_intake(self):
        d=self.draft(); r=self.review(d); d['findings']['count']['status']='OK'
        with self.assertRaises(ValueError): self.approve(d,r)
    def test_optional_missing(self):
        self.t['count']['required']=False; self.o['candidates']=[]; d=self.draft()
        r=dict(revision=d['revision'],reviewer='local',resolutions={'count':dict(selected=[],reason='Not stated',checked=True)})
        self.assertEqual(self.approve(d,r)['facts'],{})
    def test_multiple_target(self):
        self.t['count']['cardinality']='multiple'; d=self.draft(); r=self.review(d)
        r['resolutions']['count']['selected'].append(dict(candidate=d['findings']['count']['candidate_ids'][1],spoken='15',caption='15'))
        self.assertEqual(len(self.approve(d,r)['facts']),2)
    def test_schema(self): self.assertEqual(candidate_schema(self.s,self.t)['properties']['candidates']['items']['properties']['target']['enum'],['count'])
    def test_wrong_selection(self):
        d=self.draft(); r=self.review(d); r['resolutions']['count']['selected'][0]['candidate']='invalid'
        with self.assertRaises(ValueError): self.approve(d,r)
