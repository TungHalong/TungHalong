"""Bind full intake resolution and shot layout to the reviewed production plan."""
import json
from editor_v093 import digest, exact
from intake import facts_current
from ledger import assemble, ident, review_current
from editor_bridge import plan_program
from producer import LAYOUTS


def build_script(selection_raw, intake, intake_review, sources, targets, media, slots, layouts, rate=4):
    reviewed = facts_current(intake, intake_review, sources, targets)
    script = assemble(selection_raw, sources, reviewed['facts'], media, slots, rate)
    anchors = {r['id']:r['speaker'] for r in script['rows'] if r['kind']=='anchor'}
    if type(layouts) is not dict or set(layouts)!=set(anchors):
        raise ValueError('one layout per anchor cue required')
    for cid, spec in layouts.items():
        exact(spec, 'layout visible')
        layout, visible = spec['layout'], spec['visible']
        if (layout not in LAYOUTS or type(visible) is not list or len(visible)!=LAYOUTS[layout]
                or len(set(ident(v) for v in visible))!=len(visible) or anchors[cid] not in visible):
            raise ValueError('invalid reviewed presenter assignment')
    payload = {'intake_revision':reviewed['intake_revision'], 'intake_review_revision':reviewed['review_revision'],
               'script':script, 'layouts':layouts, 'status':'NEWSROOM_DRAFT', 'publishable':False}
    return {**json.loads(json.dumps(payload)), 'revision':digest(payload)}


def approve_script(packet, review, intake, intake_review, sources, targets, media, slots, layouts):
    exact(review, 'revision reviewer semantic_checked pronunciation_checked visual_checked')
    current = build_script(json.dumps(packet['script']['selection']), intake, intake_review, sources,
                           targets, media, slots, layouts, packet['script']['rate'])
    if current!=packet or review['revision']!=current['revision']:
        raise ValueError('newsroom sources, resolution, script or layout changed')
    reviewed = facts_current(intake, intake_review, sources, targets)
    inner_review = {**review, 'revision':current['script']['revision']}
    approved = review_current(current['script'],inner_review,sources,reviewed['facts'],media,slots)
    return {**approved, 'newsroom_revision':current['revision'], 'newsroom_review_revision':digest(review)}


def plan_newsroom(packet, review, intake, intake_review, sources, targets, editorial_media, slots,
                  layouts, media, presenters, voices, opening, closing, budget_frames):
    approved = approve_script(packet, review, intake, intake_review, sources, targets,
                              editorial_media, slots, layouts)
    for binding in voices.values():
        if (binding.get('newsroom_revision')!=approved['newsroom_revision'] or
                binding.get('newsroom_review_revision')!=approved['newsroom_review_revision']):
            raise ValueError('voice not bound to current newsroom approval')
    facts = facts_current(intake, intake_review, sources, targets)['facts']
    inner_review = {**review, 'revision':packet['script']['revision']}
    assignments = {cid:(v['layout'],tuple(v['visible'])) for cid,v in layouts.items()}
    plan = plan_program(packet['script'], inner_review, sources, facts, editorial_media, slots,
                        media, presenters, assignments, voices, opening, closing, budget_frames)
    payload = {**plan,'newsroom_revision':approved['newsroom_revision'],
               'newsroom_review_revision':approved['newsroom_review_revision']}
    return {**payload,'production_revision':digest(payload)}
