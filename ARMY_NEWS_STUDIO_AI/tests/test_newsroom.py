import hashlib
import json
import tempfile
import unittest
import wave
from pathlib import Path
from editor_v093 import digest
from intake import build_intake
from newsroom import build_script, approve_script, plan_newsroom
from producer import Cue, Media, Presenter


class NewsroomTests(unittest.TestCase):
    def setUp(self):
        self.s={'s':'Demo 12.', 'other':'Demo 15.'}
        self.t={'k':dict(event='demo',field='quantity',question='How many?',cardinality='single',required=True)}
        self.raw=json.dumps({'candidates':[dict(target='k',source='s',excerpt='Demo 12.',value='12'),
                                           dict(target='k',source='other',excerpt='Demo 15.',value='15')]})
        self.i=build_intake(self.raw,self.s,self.t); self.cid=self.i['findings']['k']['candidate_ids'][0]
        self.ir=dict(revision=self.i['revision'],reviewer='local',resolutions={'k':dict(checked=True,
            reason='Checked source',selected=[dict(candidate=self.cid,spoken='Demo 12.',caption='12')])})
        self.selection=json.dumps({'cues':[dict(id='c',facts=[self.cid],visual='v',transition='none')]})
        self.h='a'*64
        self.em={'v':dict(approved=True,sha256=self.h)}
        self.sl={'c':dict(kind='anchor',speaker='a',seconds=2,allowed_facts=[self.cid],allowed_visuals=['v'])}
        self.l={'c':dict(layout='single_center',visible=['a'])}
        self.pkt=self.build(); self.r=dict(revision=self.pkt['revision'],reviewer='local',semantic_checked=True,
                                            pronunciation_checked=True,visual_checked=True)
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.wav=Path(self.tmp.name)/'test.wav'
        with wave.open(str(self.wav),'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(b'\x00\x00'*48001)
        self.m={'v':Media('studio_template',self.h,100,rights_approved=True),'g':Media('graphic',self.h,100,rights_approved=True)}
        self.p={'a':Presenter(self.h,True,True)}
        approved=self.approve()
        self.v={'c':dict(cue_id='c',speaker='a',spoken_hash=digest('Demo 12.'),script_revision=approved['script_revision'],
                         newsroom_revision=approved['newsroom_revision'],newsroom_review_revision=approved['newsroom_review_revision'],
                         profile_revision=self.h,human_audio_checked=True,path=str(self.wav),sha256=hashlib.sha256(self.wav.read_bytes()).hexdigest())}
        self.o=Cue('intro','intro',25,'g'); self.c=Cue('outro','outro',25,'g')
    def build(self): return build_script(self.selection,self.i,self.ir,self.s,self.t,self.em,self.sl,self.l)
    def approve(self): return approve_script(self.pkt,self.r,self.i,self.ir,self.s,self.t,self.em,self.sl,self.l)
    def plan(self): return plan_newsroom(self.pkt,self.r,self.i,self.ir,self.s,self.t,self.em,self.sl,self.l,self.m,self.p,self.v,self.o,self.c,150)
    def reject(self):
        with self.assertRaises(ValueError): self.plan()
    def test_plan(self):
        p=self.plan(); self.assertEqual(p['rundown']['actual_frames'],76); self.assertFalse(p['publishable'])
        self.assertEqual(p['newsroom_revision'],self.pkt['revision']); self.assertEqual(len(p['production_revision']),64)
    def test_changed_discarded_source(self): self.s['other']='Demo 16.'; self.reject()
    def test_changed_resolution(self): self.ir['resolutions']['k']['reason']='Rechecked'; self.reject()
    def test_changed_layout(self): self.l['c']['layout']='single_right'; self.reject()
    def test_wrong_visible(self): self.l['c']['visible']=['b']; self.reject()
    def test_missing_layout(self): self.l={}; self.reject()
    def test_tamper_packet(self): self.pkt['layouts']['c']['layout']='single_left'; self.reject()
    def test_voice_packet(self): self.v['c']['newsroom_revision']='old'; self.reject()
    def test_voice_review(self): self.v['c']['newsroom_review_revision']='old'; self.reject()
    def test_changed_script_review(self): self.r['reviewer']='another'; self.reject()
