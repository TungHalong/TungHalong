"""Bind reviewed script to measured local PCM audio and Producer V0.9.2."""
import hashlib
import math
import wave
from dataclasses import asdict
from pathlib import Path
from ledger import review_current, ident
from producer import Cue, Media, compile_rundown, FPS


def measured_voice(path):
    path = Path(path).resolve(strict=True)
    with path.open('rb') as f:
        sha = hashlib.file_digest(f, 'sha256').hexdigest()
        f.seek(0)
        with wave.open(f, 'rb') as w:
            if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (1, 2, 48000, 'NONE'):
                raise ValueError('require PCM16 mono 48 kHz')
            n = w.getnframes()
            if not 0 < n <= 1800*48000:
                raise ValueError('invalid audio length')
            actual = 0
            while data := w.readframes(48000):
                actual += len(data)
            if actual != n*2:
                raise ValueError('truncated audio')
    return sha, n


def plan_program(draft, review, sources, facts, editorial_media, slots,
                 media, presenters, layouts, voices, opening, closing, budget_frames):
    approved = review_current(draft, review, sources, facts, editorial_media, slots)
    assets = dict(media)
    cues = [opening]
    if set(voices) != {r['id'] for r in draft['rows']}:
        raise ValueError('missing or extra voice binding')
    for row, job in zip(draft['rows'], approved['speech_jobs']):
        cid = row['id']; voice = voices[cid]
        expected = {'cue_id': cid, 'speaker': job['speaker'], 'spoken_hash': job['spoken_hash'],
                    'script_revision': approved['script_revision']}
        if any(voice.get(k) != v for k, v in expected.items()) or voice.get('human_audio_checked') is not True:
            raise ValueError('stale or unchecked voice binding')
        profile = presenters.get(job['speaker'])
        if (profile is None or profile.active is not True or profile.consent_reviewed is not True
                or voice.get('profile_revision') != profile.profile_revision):
            raise ValueError('speaker consent or profile changed')
        sha, samples = measured_voice(voice['path'])
        if voice.get('sha256') != sha:
            raise ValueError('voice bytes changed')
        aid = ident('voice_' + cid)
        if aid in assets:
            raise ValueError('duplicate voice asset')
        assets[aid] = Media('voice', sha, samples=samples, rights_approved=True)
        vid = row['visual']
        if vid not in assets or editorial_media[vid].get('sha256') != assets[vid].sha256:
            raise ValueError('visual revision mismatch')
        if row['kind'] == 'anchor':
            layout, visible = layouts[cid]
            speaker = row['speaker']
        else:
            layout, visible, speaker = '', (), ''
        cues.append(Cue(cid, row['kind'], math.ceil(slots[cid]['seconds']*FPS), vid, aid,
                        'program', approved['script_revision'], layout, visible, speaker, True))
    cues.append(closing)
    plan = compile_rundown(cues, assets, presenters, {'program': approved['script_revision']}, budget_frames)
    return {'script_revision': approved['script_revision'], 'review_revision': approved['review_revision'],
            'rundown': plan, 'voice_bindings': [{k: v for k, v in voices[r['id']].items() if k != 'path'} for r in draft['rows']],
            'status': 'PLANNED', 'publishable': False}
