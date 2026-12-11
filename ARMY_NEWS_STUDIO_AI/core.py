"""Offline workflow contract prototype. No AI inference or network I/O."""
from dataclasses import dataclass, asdict
from hashlib import sha256
import json
import sqlite3
from pathlib import Path


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                             separators=(',', ':')).encode('utf-8')).hexdigest()


@dataclass(frozen=True)
class Evidence:
    source_id: str
    source_hash: str
    excerpt: str


@dataclass(frozen=True)
class Scene:
    scene_id: str
    script: str
    spoken: str
    evidence: tuple[Evidence, ...]
    start_frame: int
    end_frame: int
    studio: str = 'fixed-front'
    graphics: str = 'default'
    kind: str = 'anchor'


@dataclass(frozen=True)
class Consent:
    anchor_id: str
    image: bool
    voice: bool
    active: bool
    scope: str = 'approved_news'


def check_scenes(scenes, sources):
    """Check source revision and literal excerpt only; not semantic truth."""
    if not scenes:
        raise ValueError('empty script')
    ids, expected = set(), 0
    for s in scenes:
        if s.scene_id in ids or not s.scene_id.strip():
            raise ValueError('duplicate or empty scene ID')
        ids.add(s.scene_id)
        if s.start_frame != expected or s.end_frame <= s.start_frame:
            raise ValueError('timeline gap, overlap or invalid duration')
        expected = s.end_frame
        if not s.script.strip() or not s.spoken.strip():
            raise ValueError('empty script or speech')
        if s.kind not in ('anchor', 'broll') or s.studio != 'fixed-front':
            raise ValueError('unsupported anchor pose')
        if not s.evidence:
            raise ValueError('no evidence')
        for e in s.evidence:
            if e.source_id not in sources or digest(sources[e.source_id]) != e.source_hash:
                raise ValueError('missing or changed source')
            if not e.excerpt.strip() or e.excerpt not in sources[e.source_id]:
                raise ValueError('excerpt not found')
    return digest([asdict(s) for s in scenes])


def stage_keys(scene, models, anchor_asset_hash, voice_asset_hash):
    """Content-addressed stage inputs. Models contain pinned version/hash."""
    speech = digest({'text':scene.spoken, 'voice':voice_asset_hash, 'model':models['tts']})
    visual = digest({'speech':speech,'anchor':anchor_asset_hash, 'model':models['lip'], 'pose':scene.studio}) if scene.kind == 'anchor' else digest({'broll':anchor_asset_hash})
    captions = digest({'speech':speech, 'model':models['asr'], 'text':scene.script})
    composition = digest({'speech':speech, 'visual':visual, 'captions':captions, 'graphics':scene.graphics,'duration_frames':scene.end_frame-scene.start_frame, 'renderer':models['render']})
    return {'voice':speech,'avatar':visual,'captions':captions,'compose':composition}


def export_gate(scenes, sources, approved_script_hash, consent, expected_anchor_id,
                production_hash, output_hash, quality_revision, final_review_revision, ai_label, qc_pass):
    revision = check_scenes(scenes, sources)
    if not production_hash or not output_hash:
        raise ValueError('missing production or output hash')
    final_revision = digest({'script':revision,'production':production_hash,'output':output_hash})
    errors = []
    if revision != approved_script_hash:
        errors.append('script not approved at current revision')
    if not (consent.active and consent.image and consent.voice and consent.anchor_id == expected_anchor_id and consent.scope == 'approved_news'):
        errors.append('consent missing, withdrawn, or out of scope')
    if not qc_pass or quality_revision != final_revision:
        errors.append('quality checks missing or outdated')
    if final_review_revision != final_revision:
        errors.append('final human review missing or outdated')
    if not ai_label:
        errors.append('missing visible AI disclosure')
    if errors:
        raise ValueError('; '.join(errors))
    return final_revision


class JobStore:
    """Minimal transactional job-state store, single-user process."""
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, input_hash TEXT NOT NULL, state TEXT NOT NULL, output_hash TEXT)')
        self.db.commit()
    def add(self, job_id, input_hash):
        with self.db:
            self.db.execute('INSERT INTO jobs VALUES (?,?,?,NULL)', (job_id,input_hash,'queued'))
    def start(self, job_id):
        with self.db:
            cur=self.db.execute("UPDATE jobs SET state='running' WHERE id=? AND state IN ('queued','interrupted','failed')", (job_id,))
            if cur.rowcount != 1: raise ValueError('invalid start')
    def finish(self, job_id, output):
        path = Path(output)
        if not path.is_file() or path.stat().st_size == 0: raise ValueError('missing output')
        h=sha256(path.read_bytes()).hexdigest()
        with self.db:
            cur=self.db.execute("UPDATE jobs SET state='done', output_hash=? WHERE id=? AND state='running'",(h,job_id))
            if cur.rowcount != 1: raise ValueError('invalid finish')
        return h
    def recover(self):
        with self.db:
            return self.db.execute("UPDATE jobs SET state='interrupted' WHERE state='running'").rowcount
    def state(self, job_id):
        row=self.db.execute('SELECT state FROM jobs WHERE id=?',(job_id,)).fetchone()
        return row[0] if row else None
    def reusable(self, job_id, input_hash, output):
        row=self.db.execute('SELECT input_hash,state,output_hash FROM jobs WHERE id=?',(job_id,)).fetchone()
        path=Path(output)
        return bool(row and row[0]==input_hash and row[1]=='done' and path.is_file() and sha256(path.read_bytes()).hexdigest()==row[2])
    def backup(self, dest):
        with sqlite3.connect(dest) as target:
            self.db.backup(target)
    def close(self):
        self.db.close()
