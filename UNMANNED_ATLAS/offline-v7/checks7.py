from decimal import Decimal
from collections import Counter
x7=read('Du_lieu/Cap_nhat_V7.json')
records7={r['id']:r for r in x7['rows']}
assert len(records7)==len(x7['rows'])==205
assert x7['notes']==d['notes7']=={key:dict(url=url,note=note)for key,url,note in db.execute('SELECT * FROM notes7')}
assert len(x7['notes'])==11 and sum(k in a for k in x7['notes'])==3
assert {uid:json.loads(t) for uid,t in db.execute('select device_id, details_json from research7')}==records7
assert Counter(r['status'] for r in records7.values())=={'recorded':162,'review':43}
assert all(r.get('research7')==records7.get(r['id']) for r in a.values())
assert all(r['id'] not in records7 or not r.get('update6') for r in a.values())
ledger=rows('Du_lieu/Cap_nhat_V7.csv')
assert len(ledger)==330
hold=rows('Du_lieu/Cho_doi_chieu_V7.csv')
assert [r for r in ledger if r[3]=='Chờ đối chiếu']==hold and len(hold)==59
assert len(rows('Du_lieu/Kiem_ke_1000.csv'))==1000
assert {row[0] for row in rows('Du_lieu/Can_bo_sung.csv')}=={k for k,r in a.items()if not r.get('measures')}
assert len(rows('Du_lieu/Can_bo_sung.csv'))==394
sources={r[0]for r in rows('Nguon/Chi_muc_V7.csv')}
assert sources=={r[k]for r in records7.values()for k in ['url','extra']if r.get(k)}|{r['url']for r in d['notes7'].values()}
assert len(sources)==192 and all(urlsplit(u).scheme=='https' and urlsplit(u).hostname for u in sources)
sql7={(uid,i):(json.loads(ax),json.loads(raw),unit,json.loads(mm),status)for uid,i,ax,raw,unit,mm,status in db.execute('select * from measurements7')}
assert len(sql7)==330
idx7={(r[0],r[4]):r for r in ledger}
assert len(idx7)==330
units7=dict(inch='25.4',cm='10',mm='1',m='1000')
units7['in']=units7['inch']
for uid,row in records7.items():
 r=a[uid]
 hold7=row['status']=='review'
 assert row['name']==r['name']
 if hold7:assert not r.get('measures') and not r.get('fields7') and row['reason']
 else:assert len(r['measures'])==len(r['fields7'])==len(row['configs'])
 for num,conf in enumerate(row['configs'],1):
  axes,raw,unit,mm,status=sql7[uid,num]
  assert (axes,raw,unit,mm,status)==(conf['axes'],conf['raw'],conf['unit'],conf['mm'],row['status'])
  assert [Decimal(str(x))*Decimal(units7[unit]) for x in raw]==[Decimal(str(x)) for x in mm]
  z=idx7[uid,conf['label']]
  assert z[11]==row['url'] and z[12]==(row['extra']or'') and z[15]==row['reason']
  assert z[8]==' × '.join(map(str,mm)) and (z[3]=='Chờ đối chiếu')==hold7
  if hold7:assert z[-2:]==['','']
  else:
   item=r['measures'][num-1]
   assert mm==item['values'] and item['axes']==axes and item['v7']
   assert item['f']==[r['fields7'][num-1]]
   assert row['url']==r['sources'][r['refmap'][item['f'][0]]-1]
   assert (base/z[-2]).is_file()
   assert z[-1]==(item.get('frame')or'') and bool(z[-1])==(len(mm)==3)
assert sum(len(r.get('fields7',[]))for r in a.values())==271
assert sum(bool(z.get('frame'))for r in a.values()for z in r.get('measures',[])if z.get('v7'))==187
assert not any(not z.get('v7')for r in a.values()if r.get('fields7')for z in r['measures'])
assert sum(any(z.get('frame') for z in r.get('measures',[]))for r in a.values())==400
assert sum(bool(r.get('measures'))for r in a.values())==606
