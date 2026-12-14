"""Refresh tests from the V6 archive for this fixed V7 data release."""
from build import NEW, OLD, HERE, read
db=read(NEW/'atlas.json')
items=db['items']
stats=db['stats7']
other=sum(not any(r.get(k) for k in ('primary','enriched','v3','mix4','mix5','mix6','mix7')) for r in items)
primary=sum(bool(r.get('primary')) for r in items)
thin=sum(len(r['s'])==2 for r in items)
print('other, mixed, thin',other,1000-primary-other,thin)
def original(name):return (OLD/'Kiem_thu'/name).read_text(encoding='utf-8')
def save(name,text):(NEW/'Kiem_thu'/name).write_text(text,encoding='utf-8')
save('test_frames.py',original('test_frames.py').replace("if a.get('v6') else","if (a.get('v6') or a.get('v7')) else"))
test=original('test.cjs').replace('other:691',f'other:{other}').replace('mixed:150',f'mixed:{1000-primary-other}').replace('thin:218',f'thin:{thin}')
for a,b in [('sixbox:251','sixbox:370'),('sixpartial:160','sixpartial:203'),('sixmissing:556','sixmissing:394'),('281','400'),('444','606'),('589','860')]:
    test=test.replace(a,b)
save('test.cjs',test)
ui=original('test_ui6.cjs').replace('box:251,partial:160,missing:556','box:370,partial:203,missing:394').replace('Atlas_V6_','Atlas_V7_')
save('test_ui6.cjs',ui)
if (HERE/'test7.js').exists():save('test_ui7.cjs',ui.split('async function more(){')[0]+(HERE/'test7.js').read_text(encoding='utf-8'))
verify=original('verify.py')
for a,b in [('4416','4687'),('589','860'),('358','545'),('[33,251,160,556]','[33,370,203,394]'),("d['stats6']","d['stats7']"),('dom_per_edition=30','dom_per_edition=38'),("('UI',11)","('UI',11),('Research',8)")]:
    verify=verify.replace(a,b)
if (HERE/'checks7.py').exists():verify=verify.replace('db.close()', (HERE/'checks7.py').read_text(encoding='utf-8')+'\ndb.close()')
save('verify.py',verify)
