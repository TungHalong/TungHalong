"""Build the offline HTML and the local data tables. No network operations.
Input V5, the external update list and the media folder are never committed.
"""
from pathlib import Path
import json, csv, sqlite3, base64, shutil, subprocess, html, itertools, math, sys
from urllib.parse import urlparse
from neobotix import glb, PIN, SRC, OUT, verify

CODE=Path(__file__).resolve().parent
RESEARCH=CODE.parent/'research'
OLD=Path('source/Atlas_1000_V5')
NEW=Path('dist/Atlas_1000_V6')
def dump(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
def load(p):
    return Path(p).read_text(encoding='utf-8')
def read(p):
    return json.loads(load(p))
def put(path,content):
    path.write_text(content,encoding='utf-8')
def csvfile(name,rows):
    with (NEW/name).open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp).writerows(rows)
def oldtable(name):
    with (OLD/name).open(encoding='utf-8-sig',newline='') as fp:return list(csv.reader(fp))
def data(group,file):
    return read(RESEARCH/('2026-12-12-'+group)/(file+'.json'))
def add_source(r,url):
    assert urlparse(url).scheme=='https' and urlparse(url).hostname
    if url not in r['sources']:r['sources'].append(url)
    return r['sources'].index(url)+1
def join(v):
    return ' × '.join(str(n).removesuffix('.0') for n in v)
def frame(z,uid,i):
    import numpy as np
    dims=z['values']
    if len(dims)!=3:return
    v=np.array(list(itertools.product([-.5,.5],repeat=3)))*dims
    faces=[]
    for u,a,b in [(1,2,4),(2,4,1),(4,1,2)]:
        for c in [0,u]:
            t=[[c,c+a,c+a+b],[c,c+a+b,c+b]]
            faces.extend(t if c==0 else [w[::-1] for w in t])
    z['frame']=f'Khung/{uid}_K{i:02d}.glb'
    glb(NEW/z['frame'],[(v,faces)],['Khung kích thước'],['#409d9e'])
def svg(r,z,url):
    esc=html.escape
    def txt(x,y,t,size=24,color='#123349',weight=500,anchor='start'):
        return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{esc(t)}</text>'
    def line(x1,y1,x2,y2,c):
        return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{c}" stroke-width="4" stroke-linecap="round"/>'
    v=z['values'];ax=z['axes']
    s='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 800" width="1400" height="800" font-family="DejaVu Sans,Arial,sans-serif"><title>'+esc(r['name']+' · '+z['label'])+'</title>'
    s+='<rect width="1400" height="800" fill="#f0f5f7"/><rect width="1400" height="144" fill="#102f42"/>'
    s+=txt(48,49,'ATLAS   /   V6      •      '+r['id']+'      /      SƠ ĐỒ SỐ ĐO',22,'#85dfce',700)+txt(48,107,r['name'],36,'white',700)
    s+=txt(48,205,z['label'],32,weight=700)+txt(1352,205,join(v)+' mm',30,'#006e70',700,'end')
    pairs=([(0,1),(0,2),(1,2)] if len(v)==3 else [(0,1)] if len(v)==2 else [(0,None)])
    for i,(a,b) in enumerate(pairs):
        cw=1310/len(pairs);x=45+i*cw;cx=x+cw/2;cy=450
        s+=f'<rect x="{x+5}" y="248" width="{cw-10}" height="405" fill="white" rx="16"/>'
        if b is None:
            if z['kind']=='đường kính':s+=f'<circle cx="{cx}" cy="{cy}" r="132" fill="#d1efec" stroke="#518b8b" stroke-width="2"/>'
            ln=132 if z['kind']=='đường kính' else 420
            s+=line(cx-ln,cy,cx+ln,cy,'#007673')+txt(cx,625,ax[0]+' · '+join(v)+' mm',26,anchor='middle')
        else:
            scale=min((cw-112)/v[a],237/v[b]);w=v[a]*scale;h=v[b]*scale
            left=cx-w/2;top=cy-h/2
            s+=f'<rect x="{left}" y="{top}" width="{w}" height="{h}" fill="#deeff1" stroke="#92acba" stroke-width="2"/>'
            s+=line(left,top,left+w,top,'#047e79')+line(left,top,left,top+h,'#b56527')
            s+=txt(cx,302,f'{ax[a]}   {v[a]} mm',24,'#04736c',700,'middle')+txt(cx,617,f'{ax[b]}   {v[b]} mm',24,'#98491c',700,'middle')
    s+=txt(48,716,'Hình biểu diễn phạm vi số đo. Mỗi ô có tỷ lệ riêng, không mô tả hình dạng thật.',22)+txt(48,764,'Nguồn   /   '+urlparse(url).netloc,21,'#506574')
    return s+'</svg>'

def supplement(db):
    items={r['id']:r for r in db['items']}
    changes=read('updates.json')
    assert len(items)==1000 and len(changes)==len(set(u['id'] for u in changes))
    assert db['version']=='5.0'
    for update in changes:
        uid=update['id'];r=items[uid];assert update['name']==r['name']
        r['update6']=update;sn=add_source(r,update['url'])
        if not r['primary']:r['mix6']=True
        ms=r.setdefault('measures',[])
        if ms:
            assert len(ms)==1
            duplicate=ms[0]['values']==update['configs'][0]['mm']
            ms[0]['label']='Số đo nguồn tổng hợp V5' if not duplicate else update['configs'][0]['label']
            ms[0]['conflict']=not duplicate
            if duplicate:ms[0]['confirmed6']=True
        for c in update['configs']:
            mm=c['mm'];title=c['label'];axes=c['axes']
            assert len(mm)==len(axes) and 1<=len(mm)<=3 and all(math.isfinite(x) and x>0 for x in mm)
            if any(m['values']==mm and m['label']==title for m in ms):continue
            if len(mm)<3 or (axes==['Dài','Rộng','Cao'] and title=='Kích thước tổng thể'):
                codes=[{'Dài':'length','Rộng':'width','Cao':'height','Đường kính':'dia'}[a] for a in axes]
            else:
                code={'Mở, tính cả cánh':'unfoldP','Gấp gọn':'foldgen','Khi mở':'unfoldgen','Mở, chưa tính cánh':'unfold','Kích thước tổng thể':'plainSize'}.get(title)
                if not code:
                    if title not in db['labels'].values() and 'Kích thước · '+title not in db['labels'].values():
                        db['labels']['measure6_'+str(len(db['labels']))]='Kích thước · '+title
                    code=next(k for k,v in db['labels'].items() if v in [title,'Kích thước · '+title])
                codes=[code]
            for j,code in enumerate(codes):
                assert code not in r['s'] and code in db['labels'],(code,r['id'])
                r['s'][code]=(join(mm) if len(codes)==1 else str(mm[j]))+' mm'
                r['refmap'][code]=sn
                r.setdefault('fields6',[]).append(code)
            z=dict(label=title,f=codes,axes=axes,values=mm,kind={1:'đường kính' if axes[0]=='Đường kính' else 'đoạn',2:'phẳng',3:'khung'}[len(mm)],approx=False,conflict=False,v6=True)
            frame(z,uid,len(ms)+1);ms.append(z)
        for i,z in enumerate(ms,1):
            url=r['sources'][r['refmap'][z['f'][0]]-1]
            put(NEW/'So_do_kich_thuoc'/f'{uid}_{i:02d}.svg',svg(r,z,url))
    for f in sorted((OUT/'Ho_so').glob('*.json')):
        m=read(f);uid=m['id'];r=items[uid]
        assert r['name']==m['title'] and not r.get('structure') and uid not in db['labOrder']
        m['advice']=r['update6']['note']
        r.update(structure=m,model=m['mesh'],geo=m['mesh'],modelSite=m['source'],credit='Neobotix GmbH',has4=True,parts=m['labels'])
        db['labOrder'].append(uid);put(NEW/'Ho_so'/f.name,json.dumps(m,ensure_ascii=False,indent=2))
    db.update(date='13/12/2026',version='6.0',study6=data('learning-pack','learning-pack'),references6=data('civil-sources','sources'),candidates6=data('civil-sources','candidates'),extra6=data('reference-intake','education-sources'),allow6=data('reference-intake','approved-urls'))
    db['credits']+='\n\nNEOBOTIX   /   neo_simulation2\nhttps://github.com/'+PIN['repository']+'/tree/'+PIN['commit']+'\nAtlas dựng bốn mô hình từ lưới DAE và mô tả Xacro, chuyển trục GLB, tách cụm và tô màu. Các bản xem nhanh được lượng tử hóa và có thể đã giảm số mặt.\n'+load(SRC/'LICENSE')
    def box(r):return any(z['kind']=='khung' for z in r.get('measures',[]))
    rows=db['items']
    st=dict(total=len(rows),specs=sum(len(r['s']) for r in rows),models=len(db['labOrder']),measured=sum(bool(r.get('measures')) for r in rows),boxes=sum(map(box,rows)),frames=sum('frame' in z for r in rows for z in r.get('measures',[])),measures=sum(len(r.get('measures',[])) for r in rows),boxOnly=sum(box(r) and not r.get('structure') for r in rows),partial=sum(bool(r.get('measures')) and not box(r) and not r.get('structure') for r in rows),pending=sum(not r.get('measures') and not r.get('structure') for r in rows),sources=len(set(c['url'] for c in changes)),updated=len(changes))
    assert st['models']+st['boxOnly']+st['partial']+st['pending']==len(rows)
    db['stats6']=st
    return items

def tables(db,items):
    codes=list(db['labels'])
    titles=list(db['labels'].values())
    unique=[label if titles.count(label)==1 else f'{label} ({code})' for code,label in db['labels'].items()]
    assert len(set(unique))==len(unique)
    csvfile('Danh_muc_1000.csv',[['Mã','Tên','Nhóm','Hãng']+unique+['Nguồn']]+[[r['id'],r['name'],r['d'],r['maker']]+[r['s'].get(k,'') for k in codes]+[' | '.join(r['sources'])] for r in db['items']])
    con=sqlite3.connect(NEW/'atlas.sqlite')
    con.execute('PRAGMA foreign_keys=ON')
    con.executescript('''
    CREATE TABLE measurements6(device_id TEXT PRIMARY KEY REFERENCES devices(id),url TEXT NOT NULL,note TEXT NOT NULL,configs TEXT NOT NULL);
    CREATE TABLE materials6(id TEXT PRIMARY KEY, kind TEXT NOT NULL, data_json TEXT NOT NULL);
    CREATE TABLE media6(device_id TEXT PRIMARY KEY REFERENCES models(device_id) DEFERRABLE INITIALLY DEFERRED,video TEXT,render TEXT,projection TEXT,parts TEXT,glb TEXT,glb_faces INTEGER, duration_seconds INTEGER);
    ''')
    def table(f):return oldtable(f)
    gh='Nguon/GitHub.csv';git=table(gh)
    for f,sha in PIN['files'].items():
        link='https://github.com/'+PIN['repository']+'/blob/'+PIN['commit']+'/'+f
        row=[PIN['repository'],PIN['commit'],f,sha,(SRC/f).stat().st_size,link]
        git.append(['neo']+row);con.execute('INSERT INTO github VALUES(?,?,?,?,?,?)',row)
    csvfile(gh,git)
    for label,block in [('lesson',db['study6']['lessons']),('question',db['study6']['questions']),('source',db['study6']['sources']),('reading',db['extra6']),('civil_source',db['references6']),('candidate',db['candidates6'])]:
        for x in block:con.execute('INSERT INTO materials6 VALUES(?,?,?)',(x.get('id') or x['candidate_id'],label,dump(x)))
    ts,bp,kt,sd,dc,dm,td=[name+'.csv' for name in ['Du_lieu/Thong_so','Du_lieu/Bo_phan','Du_lieu/Kich_thuoc','Du_lieu/So_do_kich_thuoc','Doi_chieu_kich_thuoc','Danh_muc_da_phuong_tien','Tien_do_3D']]
    specs=table(ts); parts=table(bp);sizes=table(kt);diagrams=table(sd);compare=table(dc);media=table(dm);progress=table(td)
    log=[['Mã','Tên','Cấu hình V6','Giá trị (mm)','Thứ tự trục','Nguồn','Ghi chú','Ngày đọc']]
    lookup={r[0]:r for r in progress}
    playlist=load(OLD/'Danh_sach_video.m3u8').rstrip()+'\n'
    for uid,r in items.items():
        m=r.get('structure')
        if m:
            k=m['glb']
            f=[group+'/'+uid+ext for group,ext in [('Video','.mp4'),('Anh_3D','.png'),('Hinh_chieu','.png'),('So_do','.png')]]
            con.execute('INSERT INTO media6 VALUES(?,?,?,?,?,?,?,?)',[uid]+f+[k,next(row[9] for row in media if row[0]==uid) if m['lic']!='neo' else m['triangles'],12])
        if not r.get('update6'):continue
        u=r['update6'];ms=r['measures'];name=r['name']
        for c in u['configs']:log.append([uid,name,c['label'],join(c['mm']),join(c['axes']),u['url'],u['note'],'2026-12-13'])
        con.execute('INSERT INTO measurements6 VALUES(?,?,?,?)',[uid,u['url'],u['note'],dump(u['configs'])])
        evidence='Chỉ có khung kích thước' if any(z.get('frame') for z in ms) else 'Chỉ có hình biểu diễn một hoặc hai chiều'
        if m:
            evidence=m['level'];playlist+=f'#EXTINF:12,{name}\nVideo/{uid}.mp4\n'
            media.append([uid,'','',12]+f+[k,m['triangles'],name,m['source']])
            compare.append([uid,name,evidence,'',m['triangles'],m['preview'],ms[-1]['label']]+ms[-1]['values']+m['dims']+[m['note'],m['advice'],m['source']])
            con.execute('INSERT INTO models VALUES(?,?,?,?,?,?,?)',[uid,k,evidence,m['source'],m['triangles'],None,m['note']])
            for n,(label,tip) in enumerate(zip(m['labels'],m['tips']),1):
                parts.append([uid,name,n,label,tip,evidence,k,m['source']])
                con.execute('INSERT INTO components VALUES(?,?,?,?)',[uid,n,label,tip])
        t=lookup[uid];t[4:9]=[evidence,m['glb'] if m else '',m['source'] if m else '',len(r['s']),sum('frame' in z for z in ms)]
        t[12]=' | '.join(r['sources'])
        t[-1]='Đối chiếu phiên bản mô phỏng' if m else ('Tìm lưới có quyền sử dụng' if t[8] else 'Bổ sung kích thước còn thiếu')
        con.execute('UPDATE devices SET evidence=?,data_json=? WHERE id=?',[evidence,dump(r),uid])
        for code in r.get('fields6',[]):
            values=[uid,code,db['labels'][code],r['s'][code],u['url'],0,None]
            con.execute('INSERT INTO specs VALUES(?,?,?,?,?,?,?)',values);specs.append(values)
        con.execute('DELETE FROM dimensions WHERE device_id=?',[uid])
        for a in [sizes,diagrams]:a[:]=[row for row in a if row[0]!=uid]
        for i,z in enumerate(ms,1):
            ref=r['sources'][r['refmap'][z['f'][0]]-1]
            con.execute('INSERT INTO dimensions VALUES(?,?,?,?,?,?,?)',[uid,i,z['kind'],z['label'],dump(z['axes']),dump(z['values']),z.get('frame')])
            sizes.append([uid,name,z['label'],z['kind'],join(z['axes'])]+z['values']+['']*(3-len(z['values']))+[z.get('frame'),'Có' if z['conflict'] else '','',ref])
            diagrams.append([uid,name,z['label'],join(z['values']),f'So_do_kich_thuoc/{uid}_{i:02d}.svg',z.get('frame'),ref])
    assert not list(con.execute('PRAGMA foreign_key_check'))
    con.commit();con.close()
    for path,rows in zip([ts,bp,kt,sd,dc,dm,td,'Du_lieu/Cap_nhat_V6.csv'],[specs,parts,sizes,diagrams,compare,media,progress,log]):csvfile(path,rows)
    put(NEW/'Danh_sach_video.m3u8',playlist)
    shutil.copyfile('updates.json',NEW/'Du_lieu/updates.json')

