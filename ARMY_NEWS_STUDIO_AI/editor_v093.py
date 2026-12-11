"""Draft validation only; evidence and editorial approval are separate."""
import hashlib, json, re, math

def digest(x):
    return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate key')
        out[k]=v
    return out

def exact(obj, keys):
    if type(obj) is not dict or set(obj)!=set(keys.split()): raise ValueError('invalid fields')

def line(s):
    if not isinstance(s,str) or not s.strip() or len(s)>2000: raise ValueError('invalid text')
    return s

def compile_draft(raw,sources,media,slots,syllables_per_second=4):
    if not isinstance(raw,str) or len(raw.encode())>1000000: raise ValueError('invalid input')
    if type(syllables_per_second) not in (int,float) or not 2<=syllables_per_second<=6: raise ValueError('invalid rate')
    obj=json.loads(raw,object_pairs_hook=unique)
    exact(obj,'title cues'); line(obj['title'])
    if type(obj['cues']) is not list or not 1<=len(obj['cues'])<=100: raise ValueError('invalid cues')
    result=[]; seen=set()
    for c in obj['cues']:
        exact(c,'id kind speaker spoken caption evidence visual')
        cid=line(c['id'])
        if cid in seen or cid not in slots: raise ValueError('invalid cue id')
        seen.add(cid); slot=slots[cid]
        if c['kind'] not in ('anchor','voiceover') or c['kind']!=slot['kind'] or c['speaker']!=slot['speaker']: raise ValueError('invalid assignment')
        line(c['spoken']); line(c['caption'])
        if type(c['evidence']) is not list or not 1<=len(c['evidence'])<=20: raise ValueError('missing evidence')
        refs=[]
        for e in c['evidence']:
            exact(e,'source excerpt'); sid=line(e['source']); excerpt=line(e['excerpt'])
            if sid not in sources or excerpt not in sources[sid]: raise ValueError('unsupported excerpt')
            refs.append({**e,'source_revision':digest(sources[sid])})
        if c['visual'] not in media or media[c['visual']].get('approved') is not True: raise ValueError('unapproved visual')
        # Vietnamese whitespace tokens approximate syllables, not measured speech duration.
        tokens=len(c['spoken'].split()); seconds=round(tokens/syllables_per_second,2)
        result.append({**c,'evidence':refs,'visual_revision':digest(media[c['visual']]),'estimated_seconds':seconds,'over_budget':seconds>slot['seconds'],'semantic_review_required':True})
    if [c['id'] for c in result]!=list(slots): raise ValueError('missing or reordered cues')
    payload={'title':obj['title'],'cues':result,'slots':slots,'rate':syllables_per_second,'status':'DRAFT','publishable':False}
    return {**payload,'revision':digest(payload)}

def approve(draft,review):
    exact(review,'revision reviewer semantic_checked pronunciation_checked visual_checked')
    payload={k:v for k,v in draft.items() if k!='revision'}
    if draft.get('revision')!=digest(payload) or review['revision']!=draft['revision']: raise ValueError('stale review')
    line(review['reviewer'])
    if any(review[k] is not True for k in ('semantic_checked','pronunciation_checked','visual_checked')): raise ValueError('incomplete review')
    if any(c['over_budget'] for c in draft['cues']): raise ValueError('revise over-budget cue')
    return {'script_revision':draft['revision'],'review_revision':digest(review),'status':'SCRIPT_REVIEWED','publishable':False}
