import copy
import json
import unittest
from ledger import assemble, review_current, selection_schema
from editor_v093 import digest


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.sources = {'s': 'Thu vien mo cua. Co 3 sach.'}
        self.facts = {'f': dict(source='s', start=0, end=16, excerpt='Thu vien mo cua.',
                                source_revision=digest(self.sources['s']), spoken='Thu vien mo cua.',
                                caption='Thu vien', approved=True)}
        self.media = {'v': {'approved': True, 'revision': 'demo'}}
        self.slots = {'c': dict(kind='anchor', speaker='a', seconds=10,
                                allowed_facts=['f'], allowed_visuals=['v'])}
        self.obj = {'cues': [dict(id='c', facts=['f'], visual='v', transition='open')]}

    def draft(self):
        return assemble(json.dumps(self.obj), self.sources, self.facts, self.media, self.slots)

    def review(self, d):
        return dict(revision=d['revision'], reviewer='local', semantic_checked=True,
                    pronunciation_checked=True, visual_checked=True)

    def approve(self, d, r=None):
        return review_current(d, r or self.review(d), self.sources, self.facts, self.media, self.slots)

    def reject(self):
        with self.assertRaises(ValueError): self.draft()

    def test_assembly(self):
        d = self.draft()
        self.assertEqual(d['rows'][0]['spoken'], 'Kính chào quý vị! Thu vien mo cua.')
        self.assertFalse(d['publishable'])
    def test_speech_job(self):
        d = self.draft(); r = self.approve(d)
        self.assertEqual(r['speech_jobs'][0]['spoken_hash'], digest(d['rows'][0]['spoken']))
        self.assertFalse(r['publishable'])
    def test_source_changed(self):
        self.sources['s'] += ' changed'; self.reject()
    def test_source_span(self):
        self.facts['f']['end'] = 15; self.reject()
    def test_bool_offset(self):
        self.facts['f']['start'] = False; self.reject()
    def test_revoked_fact(self):
        self.facts['f']['approved'] = False; self.reject()
    def test_revoked_media(self):
        self.media['v']['approved'] = False; self.reject()
    def test_outside_fact(self):
        self.obj['cues'][0]['facts'] = ['other']; self.reject()
    def test_duplicate_fact(self):
        self.obj['cues'][0]['facts'] = ['f', 'f']; self.reject()
    def test_injected_prose(self):
        self.obj['cues'][0]['spoken'] = '99 people'; self.reject()
    def test_injected_speaker(self):
        self.obj['cues'][0]['speaker'] = 'b'; self.reject()
    def test_invalid_transition(self):
        self.obj['cues'][0]['transition'] = 'invented'; self.reject()
    def test_unknown_visual(self):
        self.obj['cues'][0]['visual'] = 'unapproved'; self.reject()
    def test_missing_cue(self):
        self.obj['cues'] = []; self.reject()
    def test_wrong_id(self):
        self.obj['cues'][0]['id'] = 'd'; self.reject()
    def test_reordered(self):
        self.slots['d'] = copy.deepcopy(self.slots['c'])
        self.obj['cues'].insert(0, dict(id='d', facts=['f'], visual='v', transition='none'))
        self.reject()
    def test_over_budget(self):
        self.slots['c']['seconds'] = .1; d = self.draft()
        with self.assertRaises(ValueError): self.approve(d)
    def test_invalid_budget(self):
        self.slots['c']['seconds'] = float('nan'); self.reject()
    def test_changed_fact_after_review(self):
        d = self.draft(); self.facts['f']['spoken'] += ' revised'
        with self.assertRaises(ValueError): self.approve(d)
    def test_changed_media_after_review(self):
        d = self.draft(); self.media['v']['revision'] = 'new'
        with self.assertRaises(ValueError): self.approve(d)
    def test_changed_slot_after_review(self):
        d = self.draft(); self.slots['c']['speaker'] = 'b'
        with self.assertRaises(ValueError): self.approve(d)
    def test_tamper(self):
        d = self.draft(); d['rows'][0]['spoken'] = 'changed'
        with self.assertRaises(ValueError): self.approve(d)
    def test_review_missing(self):
        d = self.draft(); r = self.review(d); r['semantic_checked'] = False
        with self.assertRaises(ValueError): self.approve(d, r)
    def test_schema(self):
        s = selection_schema(self.slots)
        self.assertEqual(s['properties']['cues']['items']['properties']['id']['enum'], ['c'])
    def test_duplicate_json_key(self):
        with self.assertRaises(ValueError): assemble('{"cues":[],"cues":[]}', self.sources, self.facts, self.media, self.slots)
