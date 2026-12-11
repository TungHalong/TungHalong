"""Source-bound 5W1H candidate intake. Discrepancies are review flags, not truth judgments."""
import json
import unicodedata
from editor_v093 import digest, exact, line, unique
from ledger import ident, check_fact

FIELDS = ('who', 'what', 'when', 'where', 'why', 'how', 'quantity')
MAX_TEXT = 60000
MAX_REPLY = 1000000


def validate_inputs(sources, targets):
    if type(sources) is not dict or not 1 <= len(sources) <= 32:
        raise ValueError('invalid sources')
    for key, value in sources.items():
        ident(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError('invalid source text')
    if sum(len(s) for s in sources.values()) > MAX_TEXT:
        raise ValueError('split source batch; no silent truncation')
    if type(targets) is not dict or not 1 <= len(targets) <= 64:
        raise ValueError('invalid targets')
    for key, t in targets.items():
        ident(key)
        exact(t, 'event field question cardinality required')
        ident(t['event']); line(t['question'])
        if t['field'] not in FIELDS or t['cardinality'] not in ('single', 'multiple') or type(t['required']) is not bool:
            raise ValueError('invalid target')


def candidate_schema(sources, targets):
    validate_inputs(sources, targets)
    props = {'target': {'type': 'string', 'enum': list(targets)},
             'source': {'type': 'string', 'enum': list(sources)},
             'excerpt': {'type': 'string', 'minLength': 1, 'maxLength': 2000},
             'value': {'type': 'string', 'minLength': 1, 'maxLength': 2000}}
    return {'type': 'object', 'additionalProperties': False, 'required': ['candidates'],
            'properties': {'candidates': {'type': 'array', 'minItems': 0, 'maxItems': 200,
                'items': {'type': 'object', 'additionalProperties': False,
                          'required': list(props), 'properties': props}}}}


def normalized_value(value):
    # Conservative string comparison; no unit conversion or semantic equivalence claim.
    return ' '.join(unicodedata.normalize('NFC', value).casefold().split())


def build_intake(raw, sources, targets):
    validate_inputs(sources, targets)
    if not isinstance(raw, str) or len(raw.encode()) > MAX_REPLY:
        raise ValueError('invalid candidate response')
    obj = json.loads(raw, object_pairs_hook=unique)
    exact(obj, 'candidates')
    if type(obj['candidates']) is not list or len(obj['candidates']) > 200:
        raise ValueError('invalid candidate count')
    candidates = {}; groups = {k: [] for k in targets}
    for c in obj['candidates']:
        exact(c, 'target source excerpt value')
        target, sid = ident(c['target']), ident(c['source'])
        if target not in targets or sid not in sources:
            raise ValueError('unknown target or source')
        quote = line(c['excerpt']); line(c['value'])
        source = sources[sid]; start = source.find(quote)
        if start < 0 or source.find(quote, start + 1) >= 0:
            raise ValueError('excerpt absent or ambiguous; use a unique exact span')
        row = {**c, 'start': start, 'end': start+len(quote), 'source_revision': digest(source)}
        cid = 'f_' + digest(row)[:40]
        if cid in candidates:
            raise ValueError('duplicate candidate')
        candidates[cid] = row; groups[target].append(cid)
    findings = {}
    for key, ids in groups.items():
        distinct = {normalized_value(candidates[i]['value']) for i in ids}
        status = ('MISSING' if not ids else 'VALUE_DISCREPANCY' if targets[key]['cardinality']=='single'
                  and len(distinct)>1 else 'NEEDS_REVIEW')
        findings[key] = {'status': status, 'candidate_ids': ids, 'distinct_values': len(distinct)}
    payload = {'source_revisions': {k: digest(v) for k,v in sources.items()},
               'targets_revision': digest(targets), 'proposal': obj, 'candidates': candidates,
               'findings': findings, 'status': 'INTAKE_DRAFT', 'publishable': False}
    return {**payload, 'revision': digest(payload)}


def facts_current(intake, review, sources, targets):
    """Rebuild current intake; explicitly resolve every target before producing ledger facts.

    Human attestations are not authentication, and exact excerpts do not prove entailment.
    Call again with current registries before assembling/reviewing a new script.
    """
    exact(review, 'revision reviewer resolutions')
    current = build_intake(json.dumps(intake['proposal']), sources, targets)
    if current != intake or review['revision'] != current['revision']:
        raise ValueError('stale or modified intake')
    line(review['reviewer'])
    resolutions = review['resolutions']
    if type(resolutions) is not dict or set(resolutions) != set(targets):
        raise ValueError('resolve every target')
    facts = {}
    for key, t in targets.items():
        r = resolutions[key]; exact(r, 'selected reason checked'); line(r['reason'])
        if r['checked'] is not True or type(r['selected']) is not list:
            raise ValueError('human review required')
        if (t['required'] and not r['selected']) or (t['cardinality']=='single' and len(r['selected'])>1):
            raise ValueError('unresolved required or single-value target')
        allowed = current['findings'][key]['candidate_ids']; values=set()
        for choice in r['selected']:
            exact(choice, 'candidate spoken caption'); cid=ident(choice['candidate'])
            if cid not in allowed or cid in facts:
                raise ValueError('invalid selection')
            c = current['candidates'][cid]; value=normalized_value(c['value'])
            if value in values:
                raise ValueError('duplicate value selection')
            values.add(value)
            fact = {k:c[k] for k in ('source','start','end','excerpt','source_revision')}
            fact.update(spoken=line(choice['spoken']), caption=line(choice['caption']), approved=True)
            facts[cid]=check_fact(fact,sources)
    return {'facts': facts, 'intake_revision': current['revision'], 'review_revision': digest(review),
            'status': 'FACTS_REVIEWED', 'publishable': False}
