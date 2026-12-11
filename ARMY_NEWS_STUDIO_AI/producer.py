"""Offline broadcast rundown compiler. Planning only, never an export authority."""
from dataclasses import dataclass, asdict
import hashlib, json, re

FPS = 25
RATE = 48000
SPF = RATE // FPS
LAYOUTS = {'single_center': 1, 'single_left': 1, 'single_right': 1, 'dual': 2}
KINDS = {'intro', 'anchor', 'voiceover', 'package', 'bumper', 'outro'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode()).hexdigest()


def valid_id(x):
    return isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,64}', x) is not None


def valid_hash(x):
    return isinstance(x, str) and re.fullmatch(r'[0-9a-f]{64}', x) is not None


@dataclass(frozen=True)
class Media:
    kind: str
    sha256: str
    frames: int = 0
    samples: int = 0
    rights_approved: bool = False


@dataclass(frozen=True)
class Presenter:
    profile_revision: str
    active: bool = False
    consent_reviewed: bool = False
    posture: str = 'seated_front'


@dataclass(frozen=True)
class Cue:
    cue_id: str
    kind: str
    planned_frames: int
    visual: str
    audio: str = ''
    story: str = ''
    script_revision: str = ''
    layout: str = ''
    visible: tuple = ()
    speaker: str = ''
    ai_label: bool = False


def compile_rundown(cues, media, presenters, approved_scripts, budget_frames):
    """Inputs are attestations/metadata; no media probing or consent verification here.
    Audio-led cues derive exact duration from PCM sample counts at 48 kHz.
    Source assets must cover the resulting duration; no silent truncation or looping.
    """
    if type(budget_frames) is not int or not 1 <= budget_frames <= 3600 * FPS:
        raise ValueError('invalid budget')
    if not 2 <= len(cues) <= 500 or cues[0].kind != 'intro' or cues[-1].kind != 'outro':
        raise ValueError('program needs opening and closing')
    cursor = 0
    seen = set()
    result = []
    used_media = {}
    used_presenters = {}
    used_scripts = {}

    def asset(key, kinds):
        if not valid_id(key) or key not in media:
            raise ValueError('missing media')
        m = media[key]
        if (m.kind not in kinds or m.rights_approved is not True or not valid_hash(m.sha256)
                or type(m.frames) is not int or type(m.samples) is not int
                or min(m.frames, m.samples) < 0):
            raise ValueError('media type, rights or metadata invalid')
        used_media[key] = asdict(m)
        return m

    for index, c in enumerate(cues):
        if not valid_id(c.cue_id) or c.cue_id in seen or c.kind not in KINDS:
            raise ValueError('invalid or duplicate cue')
        seen.add(c.cue_id)
        if type(c.planned_frames) is not int or not 1 <= c.planned_frames <= budget_frames:
            raise ValueError('invalid planned duration')
        if (c.kind == 'intro' and index != 0) or (c.kind == 'outro' and index != len(cues)-1):
            raise ValueError('misplaced intro or outro')
        if c.kind in ('anchor', 'voiceover', 'package'):
            if (not valid_id(c.story) or not valid_hash(c.script_revision)
                    or approved_scripts.get(c.story) != c.script_revision):
                raise ValueError('script not approved at current revision')
            used_scripts[c.story] = c.script_revision
        elif c.story or c.script_revision:
            raise ValueError('unexpected story on graphic cue')
        if c.kind == 'anchor':
            if (c.layout not in LAYOUTS or type(c.visible) is not tuple
                    or len(c.visible) != LAYOUTS[c.layout] or len(set(c.visible)) != len(c.visible)
                    or c.speaker not in c.visible or c.ai_label is not True):
                raise ValueError('invalid layout, speaker or AI label')
            for pid in c.visible:
                p = presenters.get(pid)
                if (not valid_id(pid) or p is None or p.active is not True
                        or p.consent_reviewed is not True or not valid_hash(p.profile_revision)
                        or p.posture != 'seated_front'):
                    raise ValueError('presenter not approved or wrong posture')
                used_presenters[pid] = asdict(p)
            visual = asset(c.visual, {'studio_template'})
        else:
            if c.visible or c.speaker or c.layout:
                raise ValueError('unexpected presenter on non-anchor cue')
            visual = asset(c.visual, {'footage'} if c.kind == 'voiceover' else
                           {'package'} if c.kind == 'package' else {'graphic'})
        if c.kind in ('anchor', 'voiceover'):
            if c.ai_label is not True:
                raise ValueError('missing AI disclosure')
            audio = asset(c.audio, {'voice'})
            if not 0 < audio.samples <= budget_frames * SPF:
                raise ValueError('invalid speech duration')
            frames = (audio.samples + SPF - 1) // SPF
            padding = frames * SPF - audio.samples
        elif c.kind == 'package':
            if c.audio or visual.frames <= 0:
                raise ValueError('package needs embedded audio and valid frames')
            frames, padding = visual.frames, 0
        else:
            frames, padding = c.planned_frames, 0
            if c.audio and asset(c.audio, {'music'}).samples < frames * SPF:
                raise ValueError('music shorter than graphic cue')
        if frames > visual.frames:
            raise ValueError('visual shorter than cue; no automatic loop')
        result.append({**asdict(c), 'start_frame': cursor, 'end_frame': cursor + frames,
                       'actual_frames': frames, 'padding_samples': padding,
                       'variance_frames': frames - c.planned_frames})
        cursor += frames
        if cursor > budget_frames:
            raise ValueError('program exceeds budget; edit rundown instead of truncating')
    payload = {'fps': FPS, 'sample_rate': RATE, 'budget_frames': budget_frames,
               'actual_frames': cursor, 'remaining_frames': budget_frames - cursor,
               'anchor_frames': sum(x['actual_frames'] for x in result if x['kind'] == 'anchor'),
               'cues': result, 'media': used_media, 'presenters': used_presenters,
               'approved_scripts': used_scripts, 'mode': 'planning_only', 'publishable': False}
    return {**payload, 'revision': digest(payload)}
