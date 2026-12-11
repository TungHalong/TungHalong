import unittest
from dataclasses import replace
from producer import Cue, Media, Presenter, compile_rundown, SPF

H = 'a' * 64
S = 'b' * 64


def fixture():
    media = {'intro': Media('graphic', H, 200, rights_approved=True),
             'outro': Media('graphic', H, 200, rights_approved=True),
             'studio': Media('studio_template', H, 900, rights_approved=True),
             'voice': Media('voice', H, samples=400*SPF-1, rights_approved=True),
             'footage': Media('footage', H, 900, rights_approved=True),
             'pkg': Media('package', H, 500, rights_approved=True)}
    presenters = {k: Presenter(H, True, True) for k in ('a', 'b')}
    cues = [Cue('open','intro',200,'intro'),
            Cue('lead','anchor',350,'studio','voice','s',S,'dual',('a','b'),'a',True),
            Cue('story','voiceover',400,'footage','voice','s',S,ai_label=True),
            Cue('close','outro',200,'outro')]
    return cues,media,presenters,{'s':S}


class ProducerTests(unittest.TestCase):
    def setUp(self): self.c,self.m,self.p,self.s=fixture()
    def plan(self,budget=1500): return compile_rundown(self.c,self.m,self.p,self.s,budget)
    def change(self,**kw): self.c[1]=replace(self.c[1],**kw)
    def reject(self):
        with self.assertRaises(ValueError): self.plan()
    def test_clock(self):
        r=self.plan(); self.assertEqual(r['actual_frames'],1200)
        self.assertEqual(r['anchor_frames'],400); self.assertEqual(r['remaining_frames'],300)
        self.assertEqual(r['cues'][1]['padding_samples'],1)
        self.assertEqual(r['cues'][1]['variance_frames'],50)
        self.assertEqual(r['cues'][2]['start_frame'],600)
    def test_preview_only(self): self.assertFalse(self.plan()['publishable'])
    def test_revision(self):
        before=self.plan()['revision']; self.change(speaker='b')
        self.assertNotEqual(before,self.plan()['revision'])
    def test_asset_revision(self):
        before=self.plan()['revision']; self.m['voice']=replace(self.m['voice'],sha256='c'*64)
        self.assertNotEqual(before,self.plan()['revision'])
    def test_missing_label(self): self.change(ai_label=False); self.reject()
    def test_voiceover_label(self): self.c[2]=replace(self.c[2],ai_label=False); self.reject()
    def test_bad_speaker(self): self.change(speaker='c'); self.reject()
    def test_duplicate_presenter(self): self.change(visible=('a','a')); self.reject()
    def test_layout_count(self): self.change(layout='single_center'); self.reject()
    def test_consent(self): self.p['b']=replace(self.p['b'],consent_reviewed=False); self.reject()
    def test_withdrawn(self): self.p['a']=replace(self.p['a'],active=False); self.reject()
    def test_pose(self): self.p['a']=replace(self.p['a'],posture='standing'); self.reject()
    def test_rights(self): self.m['studio']=replace(self.m['studio'],rights_approved=False); self.reject()
    def test_short_visual(self): self.m['studio']=replace(self.m['studio'],frames=399); self.reject()
    def test_empty_voice(self): self.m['voice']=replace(self.m['voice'],samples=0); self.reject()
    def test_missing_audio(self): self.change(audio='missing'); self.reject()
    def test_script_revision(self): self.s['s']='c'*64; self.reject()
    def test_duplicate_cue(self): self.change(cue_id='open'); self.reject()
    def test_duration_bool(self): self.change(planned_frames=True); self.reject()
    def test_budget(self):
        with self.assertRaises(ValueError): self.plan(1199)
    def test_package(self):
        self.c[2]=Cue('story','package',450,'pkg',story='s',script_revision=S)
        self.assertEqual(self.plan()['actual_frames'],1300)
    def test_nonanchor_presenter(self): self.c[2]=replace(self.c[2],speaker='a'); self.reject()
    def test_opening(self): self.c.pop(0); self.reject()
    def test_missing_hash(self): self.m['intro']=replace(self.m['intro'],sha256=''); self.reject()
    def test_invalid_music(self):
        self.m['music']=Media('music',H,samples=199*SPF,rights_approved=True)
        self.c[0]=replace(self.c[0],audio='music'); self.reject()
