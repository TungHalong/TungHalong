import hashlib
import json
import tempfile
import unittest
import wave
from pathlib import Path
from dataclasses import replace
from ledger import assemble
from editor_v093 import digest
from editor_bridge import plan_program, measured_voice
from producer import Cue, Media, Presenter


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.wav = Path(self.tmp.name)/'demo.wav'
        with wave.open(str(self.wav), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
            w.writeframes(b'\x00\x00'*48001)
        self.s = {'s': 'Demo.'}; h = 'a'*64
        self.f = {'f': dict(source='s', start=0, end=5, excerpt='Demo.', source_revision=digest('Demo.'),
                            spoken='Demo.', caption='Demo', approved=True)}
        self.em = {'v': dict(approved=True, sha256=h)}
        self.sl = {'c': dict(kind='anchor', speaker='a', seconds=2, allowed_facts=['f'], allowed_visuals=['v'])}
        self.d = assemble(json.dumps({'cues':[dict(id='c',facts=['f'],visual='v',transition='none')]}), self.s,self.f,self.em,self.sl)
        self.r = dict(revision=self.d['revision'], reviewer='local', semantic_checked=True, pronunciation_checked=True, visual_checked=True)
        self.m = {'v':Media('studio_template',h,100,rights_approved=True), 'g':Media('graphic',h,100,rights_approved=True)}
        self.p = {'a':Presenter(h,True,True)}
        self.l = {'c':('single_center',('a',))}
        self.v = {'c':dict(cue_id='c', speaker='a', spoken_hash=digest('Demo.'), script_revision=self.d['revision'], profile_revision=h,
                           human_audio_checked=True, path=str(self.wav), sha256=hashlib.sha256(self.wav.read_bytes()).hexdigest())}
        self.o = Cue('intro','intro',25,'g'); self.c = Cue('outro','outro',25,'g')
    def plan(self,budget=150):
        return plan_program(self.d,self.r,self.s,self.f,self.em,self.sl,self.m,self.p,self.l,self.v,self.o,self.c,budget)
    def reject(self):
        with self.assertRaises(ValueError): self.plan()
    def test_timeline(self):
        p=self.plan(); self.assertEqual(p['rundown']['actual_frames'],76)
        self.assertEqual(p['rundown']['cues'][1]['padding_samples'],1919)
        self.assertFalse(p['publishable'])
    def test_actual_pcm(self): self.assertEqual(measured_voice(self.wav)[1],48001)
    def test_unchecked_voice(self): self.v['c']['human_audio_checked']=False; self.reject()
    def test_wrong_speech(self): self.v['c']['spoken_hash']='x'; self.reject()
    def test_wrong_revision(self): self.v['c']['script_revision']='x'; self.reject()
    def test_wrong_profile(self): self.p['a']=replace(self.p['a'],profile_revision='b'*64); self.reject()
    def test_revoked(self): self.p['a']=replace(self.p['a'],active=False); self.reject()
    def test_wrong_voice_file(self): self.v['c']['sha256']='x'; self.reject()
    def test_wrong_visual(self): self.m['v']=replace(self.m['v'],sha256='b'*64); self.reject()
    def test_short_visual(self): self.m['v']=replace(self.m['v'],frames=25); self.reject()
    def test_truncated_wav(self):
        self.wav.write_bytes(self.wav.read_bytes()[:-10]); self.reject()
    def test_missing_voice(self): self.v.clear(); self.reject()
    def test_budget(self):
        with self.assertRaises(ValueError): self.plan(75)
    def test_stale_source(self): self.s['s']='Changed.'; self.reject()
