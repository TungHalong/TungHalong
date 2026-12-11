"""Controlled news assembly, independent of the local LLM. Planning only."""
import json
import re
import math
from editor_v093 import digest, exact, line, unique

TRANSITIONS = {'none': '', 'next': 'Tiếp theo là nội dung khác.',
               'open': 'Kính chào quý vị!', 'close': 'Cảm ơn quý vị đã theo dõi.'}


def ident(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', value):
        raise ValueError('invalid ID')
    return value


def check_fact(fact, sources):
    exact(fact, 'source start end excerpt source_revision spoken caption approved')
    source = sources.get(ident(fact['source']))
    if not isinstance(source, str) or digest(source) != fact['source_revision']:
        raise ValueError('source revision changed')
    a, b = fact['start'], fact['end']
    if type(a) is not int or type(b) is not int or not 0 <= a < b <= len(source):
        raise ValueError('invalid evidence span')
    if source[a:b] != line(fact['excerpt']) or fact['approved'] is not True:
        raise ValueError('evidence or review missing')
    line(fact['spoken']); line(fact['caption'])
    return fact


def assemble(raw, sources, facts, media, slots, rate=4):
    """LLM chooses approved IDs, never supplies factual prose or approval flags.
    Approval flags are trusted local human attestations, not proof of truth.
    All text coordinates use Python Unicode code-point offsets.
    """
    if not isinstance(raw, str) or len(raw.encode()) > 1000000:
        raise ValueError('invalid input')
    if type(rate) not in (int, float) or not math.isfinite(rate) or not 2 <= rate <= 6:
        raise ValueError('invalid speech rate')
    obj = json.loads(raw, object_pairs_hook=unique)
    exact(obj, 'cues')
    if type(obj['cues']) is not list or not 1 <= len(obj['cues']) <= 100:
        raise ValueError('invalid cue count')
    if len(obj['cues']) != len(slots):
        raise ValueError('incomplete rundown')
    seen = set(); rows = []
    for c, (cid, slot) in zip(obj['cues'], slots.items()):
        exact(c, 'id facts visual transition')
        exact(slot, 'kind speaker seconds allowed_facts allowed_visuals')
        if ident(c['id']) != ident(cid) or cid in seen:
            raise ValueError('changed cue order')
        seen.add(cid)
        if slot['kind'] not in ('anchor', 'voiceover'):
            raise ValueError('invalid slot kind')
        ident(slot['speaker'])
        budget = slot['seconds']
        if type(budget) not in (float, int) or not math.isfinite(budget) or not 0 < budget <= 1800:
            raise ValueError('invalid cue budget')
        if type(c['facts']) is not list or not 1 <= len(c['facts']) <= 20:
            raise ValueError('invalid fact selection')
        ids = [ident(i) for i in c['facts']]
        if len(set(ids)) != len(ids) or any(i not in slot['allowed_facts'] or i not in facts for i in ids):
            raise ValueError('fact outside slot')
        selected = [check_fact(facts[i], sources) for i in ids]
        vid = ident(c['visual'])
        if vid not in slot['allowed_visuals'] or vid not in media or media[vid].get('approved') is not True:
            raise ValueError('visual not approved for slot')
        if c['transition'] not in TRANSITIONS:
            raise ValueError('unknown transition')
        if c['transition'] == 'open' and rows or c['transition'] == 'close' and len(rows) != len(slots)-1:
            raise ValueError('misplaced transition')
        parts = [f['spoken'] for f in selected]
        transition = TRANSITIONS[c['transition']]
        if c['transition'] == 'close': parts.append(transition)
        else: parts.insert(0, transition)
        speech = ' '.join(x for x in parts if x)
        caption = ' / '.join(f['caption'] for f in selected)
        estimate = len(speech.split()) / rate
        rows.append({'id': cid, 'kind': slot['kind'], 'speaker': slot['speaker'],
                     'spoken': speech, 'caption': caption, 'visual': vid,
                     'evidence': [{'fact_id': i, 'revision': digest(f)} for i, f in zip(ids, selected)],
                     'visual_revision': digest(media[vid]), 'estimated_seconds': round(estimate, 3),
                     'over_budget': estimate > budget})
    payload = {'rows': rows, 'selection': obj, 'slots_revision': digest(list(slots.items())),
               'rate': rate, 'status': 'DRAFT', 'publishable': False}
    # Serialize to detach the result from caller-owned mutable containers.
    return {**json.loads(json.dumps(payload)), 'revision': digest(payload)}


def review_current(draft, review, sources, facts, media, slots):
    """Rebuild using current registries before accepting a human review."""
    exact(review, 'revision reviewer semantic_checked pronunciation_checked visual_checked')
    current = assemble(json.dumps(draft['selection']), sources, facts, media, slots, draft['rate'])
    if current != draft or review['revision'] != current['revision']:
        raise ValueError('stale or modified draft')
    line(review['reviewer'])
    if any(review[k] is not True for k in ('semantic_checked', 'pronunciation_checked', 'visual_checked')):
        raise ValueError('incomplete human review')
    if any(r['over_budget'] for r in current['rows']):
        raise ValueError('revise over-budget cues')
    return {'script_revision': current['revision'], 'review_revision': digest(review),
            'speech_jobs': [{'cue_id': r['id'], 'speaker': r['speaker'],
                             'spoken': r['spoken'], 'spoken_hash': digest(r['spoken'])}
                            for r in current['rows']],
            'status': 'SCRIPT_REVIEWED', 'publishable': False}


def selection_schema(slots):
    """A grammar hint, not a security boundary; assemble is authoritative."""
    return {'type': 'object', 'additionalProperties': False, 'required': ['cues'],
            'properties': {'cues': {'type': 'array', 'minItems': len(slots), 'maxItems': len(slots),
             'items': {'type': 'object', 'additionalProperties': False,
                       'required': ['id', 'facts', 'visual', 'transition'],
                       'properties': {'id': {'type': 'string', 'enum': list(slots)},
                                      'facts': {'type': 'array', 'minItems': 1, 'maxItems': 20,
                                                'items': {'type': 'string'}},
                                      'visual': {'type': 'string'},
                                      'transition': {'type': 'string', 'enum': list(TRANSITIONS)}}}}}}
