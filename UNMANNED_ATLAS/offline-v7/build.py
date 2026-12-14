"""Offline V7 catalogue migration. Supply an intact V6 release and reviewed local inputs."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
from decimal import Decimal
import csv, hashlib, json, math, re, shutil, sqlite3, sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'offline-v6'))
import catalog as v6

OLD=Path('dist/Atlas_1000_V6')
NEW=Path('dist/Atlas_1000_V7')
v6.NEW=NEW
def read(f):
    return json.loads(Path(f).read_text(encoding='utf-8'))
def encode(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def write(f,data):
    (NEW/f).write_text(data,encoding='utf-8')
def table(f):
    with (OLD/f).open(encoding='utf-8-sig',newline='') as s:return list(csv.reader(s))
def out(f,lines):
    with (NEW/f).open('w',encoding='utf-8-sig',newline='') as s:csv.writer(s).writerows(lines)
def url(u):
    a=urlsplit(u)
    if not (a.scheme=='https' and a.hostname and not a.username and not a.password):raise ValueError('Expected HTTPS link')
def validate(db,b):
    if db['version']!='6.0':raise ValueError('A V6 dataset is required')
    items={r['id']:r for r in db['items']}
    if len(items)!=1000 or len(db['items'])!=1000:raise ValueError('Unexpected base')
    ids=set()
    for row in b['rows']:
        uid=row['id']
        if uid in ids or uid not in items or items[uid]['name']!=row['name']:raise ValueError('Record mismatch '+uid)
        if items[uid].get('measures'):raise ValueError('Would overwrite measured set '+uid)
        ids.add(uid)
        if row['status'] not in ['recorded','review'] or not row['configs']:raise ValueError('Incomplete')
        if row['status']=='review' and not row['reason']:raise ValueError('Review reason required')
        if row['sourceType']=='Bên thứ ba' and row['status']!='review':raise ValueError('Unreviewed source')
        url(row['url'])
        if row.get('extra'):url(row['extra'])
        if row['checked']!=b['date'] or row['domain']!=urlsplit(row['url']).hostname.removeprefix('www.'):raise ValueError('Metadata mismatch')
        names=set()
        for z in row['configs']:
            if not z['label'] or z['label'] in names:raise ValueError('Duplicate configuration')
            names.add(z['label'])
            if not 1<=len(z['axes'])==len(z['mm'])==len(z['raw'])<=3:raise ValueError('Missing axis')
            if len(set(z['axes']))!=len(z['axes']):raise ValueError('Repeated axis')
            mult={'mm':'1','cm':'10','m':'1000','in':'25.4'}.get(z['unit'])
            if not mult:raise ValueError('Unknown unit')
            for m,n in zip(z['mm'],z['raw']):
                if not math.isfinite(m) or m<=0 or Decimal(str(n))*Decimal(mult)!=Decimal(str(m)):raise ValueError('Unit conversion')
    candidates={x['candidate_id']for x in db['candidates6']}
    for key,n in b['notes'].items():
        if key not in candidates and key not in items:raise ValueError(key)
        url(n['url'])
    return items

def kind(row):
    if row.get('structure'):return 'Mô hình riêng'
    if any(z.get('frame') for z in row.get('measures',[])):return 'Chỉ có khung 3D'
    if row.get('measures'):return 'Có 1–2 chiều'
    return 'Chưa có số đo chuẩn hóa'

def measure(x):
    return ' × '.join(str(v)for v in x)

def build(b):
    db=read(OLD/'atlas.json')
    items=validate(db,b)
    for f in OLD.iterdir():
        if f.name in ['index.html','SHA256.txt','BAT_DAU.txt']:continue
        NEW.mkdir(exist_ok=True,parents=True)
        if f.is_dir():shutil.copytree(f,NEW/f.name,dirs_exist_ok=True)
        else:shutil.copyfile(f,NEW/f.name)
    write('Du_lieu/Cap_nhat_V7.json',json.dumps(b,ensure_ascii=False,indent=2))
    con=sqlite3.connect(NEW/'atlas.sqlite')
    con.execute('pragma foreign_keys=on')
    con.executescript("""
    CREATE TABLE research7(device_id TEXT PRIMARY KEY REFERENCES devices(id),status TEXT CHECK(status IN ('recorded','review')),link TEXT,note TEXT,details_json TEXT);
    CREATE TABLE notes7(record_id TEXT PRIMARY KEY,link TEXT,note TEXT);
    CREATE TABLE measurements7(device_id TEXT REFERENCES research7(device_id),number INTEGER,axes TEXT,original_value TEXT,unit TEXT,mm TEXT,status TEXT,PRIMARY KEY(device_id,number));
    """)
    progress=table('Tien_do_3D.csv')
    p={r[0]:r for r in progress}
    specs=table('Du_lieu/Thong_so.csv')
    sizes=table('Du_lieu/Kich_thuoc.csv')
    diagrams=table('Du_lieu/So_do_kich_thuoc.csv')
    ledger=[['Mã','Thiết bị','Nhóm','Trạng thái','Cấu hình','Thứ tự trục','Số đo gốc','Đơn vị','Quy đổi mm','Xấp xỉ','Loại nguồn','Tài liệu','Nguồn bổ sung','Ngày tra cứu','Ghi chú','Lý do chờ','Sơ đồ','Khung 3D']]
    labels={}; URLs={}
    def bind(link,key,topic):
        if not link:return
        URLs.setdefault(link,{'ids':set(),'topic':set()})
        URLs[link]['ids'].add(key);URLs[link]['topic'].add(topic)
    for row in b['rows']:
        uid=row['id'];r=items[uid];link=row['url'];active=row['status']=='recorded'
        bind(link,uid,'Số đo');bind(row['extra'],uid,'Đối chiếu')
        con.execute('INSERT INTO research7 VALUES(?,?,?,?,?)',(uid,row['status'],link,row['note'],encode(row)))
        r['research7']=row
        if active:
            if link not in r['sources']:r['sources'].append(link)
            if not r.get('primary'):r['mix7']=True
            r['measures']=[];r['fields7']=[]
        for i,z in enumerate(row['configs'],1):
            mm=z['mm'];title=z['label'];axis=z['axes']
            disp=measure(mm);orig=measure(z['raw']);ax=measure(axis)
            con.execute('INSERT INTO measurements7 VALUES(?,?,?,?,?,?,?)',[uid,i,encode(axis),encode(z['raw']),z['unit'],encode(mm),row['status']])
            pic='';frame=''
            if active:
                label=title+' · '+ax
                if label not in labels:
                    code='v7_'+hashlib.sha256(label.encode()).hexdigest()[:10]
                    if code in db['labels']:raise ValueError('field ID collision')
                    labels[label]=code;db['labels'][code]=label
                field=labels[label]
                value=('≈ ' if z['approx'] else '')+disp+' mm'
                if field in r['s']:raise ValueError('duplicate field')
                r['s'][field]=value;r['refmap'][field]=r['sources'].index(link)+1;r['fields7'].append(field)
                added=[uid,field,label,value,link,0,None]
                specs.append(added)
                con.execute('INSERT INTO specs VALUES(?,?,?,?,?,?,?)',added)
                typ={3:'khung',2:'phẳng',1:'đường kính' if axis[0]=='Đường kính' else 'đoạn'}[len(mm)]
                m=dict(label=title,axes=axis,values=mm,kind=typ,approx=z['approx'],conflict=False,f=[field],v7=True)
                v6.frame(m,uid,i);r['measures'].append(m);frame=m.get('frame')
                pic=f'So_do_kich_thuoc/{uid}_{i:02d}.svg'
                graphic=v6.svg(r,m,link).replace(' /   V6',' /   V7')
                if z['approx']:graphic=graphic.replace('Hình biểu diễn phạm vi số đo.', 'Số đo danh định, có sai số.')
                write(pic,graphic)
                con.execute('INSERT INTO dimensions VALUES(?,?,?,?,?,?,?)',[uid,i,typ,title,encode(axis),encode(mm),frame])
                sizes.append([uid,r['name'],title,typ,ax]+mm+['']*(3-len(mm))+[frame,'','Có'if z['approx']else'',link])
                diagrams.append([uid,r['name'],title,disp,pic,frame,link])
            ledger.append([uid,r['name'],r['d'],'Đã nhập' if active else 'Chờ đối chiếu',title,ax,orig,z['unit'],disp,'Có'if z['approx']else'',row['sourceType'],link,row['extra'],row['checked'],row['note'],row['reason'],pic,frame])
        pr=p[uid]
        if active:
            frame_count=sum(1 for z in r['measures']if z.get('frame'))
            pr[4]='Chỉ có khung kích thước' if frame_count else 'Chỉ có hình biểu diễn một hoặc hai chiều'
            pr[7]=len(r['s']);pr[8]=frame_count;pr[12]=' | '.join(r['sources'])
            pr[-1]='Tìm lưới có quyền sử dụng' if frame_count else 'Bổ sung kích thước còn thiếu'
            con.execute('update devices set evidence=? where id=?',[pr[4],uid])
        else:pr[-1]=row['reason']
        con.execute('update devices set data_json=? where id=?',[encode(r),uid])
    db['notes7']=b['notes']
    parties={c['candidate_id']:c['name']for c in db['candidates6']}
    notes=[['Mã','Tên','Phạm vi','Nội dung đối chiếu','Tài liệu','Ngày đọc']]
    for uid,row in b['notes'].items():
        name=parties[uid] if uid in parties else items[uid]['name']
        scope='Đề xuất, chưa nhập kho' if uid in parties else 'Đối chiếu cấu hình V6'
        notes.append([uid,name,scope,row['note'],row['url'],b['date']])
        bind(row['url'],uid,scope)
        con.execute('INSERT INTO notes7 VALUES(?,?,?)',[uid,row['url'],row['note']])
    allrows=list(items.values());stats=Counter(kind(r)for r in allrows)
    approved=[row for row in b['rows']if row['status']=='recorded']
    db.update(version='7.0',date='14/12/2026')
    db['stats7']=dict(total=len(items),models=stats['Mô hình riêng'],boxOnly=stats['Chỉ có khung 3D'],partial=stats['Có 1–2 chiều'],pending=stats['Chưa có số đo chuẩn hóa'],specs=len(specs)-1,measured=sum(bool(r.get('measures')) for r in allrows),boxes=sum(any(m.get('frame')for m in r.get('measures',[]))for r in allrows),frames=sum(bool(r[5])for r in diagrams[1:]),measures=len(sizes)-1,reviewed=len(b['rows']),recorded=len(approved),review=len(b['rows'])-len(approved),added=sum(len(r['configs'])for r in approved),sources=len(URLs),candidates=sum(uid in parties for uid in b['notes']))
    assert db['stats7']['total']==sum(stats.values())==1000
    assert not con.execute('pragma foreign_key_check').fetchall()
    con.commit();con.close()
    audit=[['Mã','Thiết bị','Nhóm','Hãng','Thông số','Trạng thái hình học','Số cấu hình chuẩn','Trạng thái V7','Trang hãng hoặc nguồn V7','Tài liệu / hình','Video tham khảo','Mô hình GLB','Việc cần làm','Nguồn thông số hiện có']]
    for r in allrows:
        x=r.get('research7',{});uid=r['id']
        stat={'recorded':'Đã nhập','review':'Chờ đối chiếu'}.get(x.get('status'),'Kế thừa' if r.get('measures')else 'Cần tìm số đo')
        audit.append([uid,r['name'],r['d'],r['maker'],len(r['s']),kind(r),len(r.get('measures',[])),stat,x.get('url') or r.get('vendor'),r.get('diagram'),r.get('clip'),r.get('structure',{}).get('glb'),p[uid][-1],' | '.join(r['sources'])])
    out('Du_lieu/Kiem_ke_1000.csv',audit)
    out('Du_lieu/Can_bo_sung.csv',[audit[0]]+[r for r in audit[1:] if r[6]==0])
    out('Du_lieu/Cap_nhat_V7.csv',ledger)
    out('Du_lieu/Cho_doi_chieu_V7.csv',[ledger[0]]+[r for r in ledger[1:]if r[3]=='Chờ đối chiếu'])
    out('Du_lieu/Ghi_chu_V7.csv',notes)
    out('Nguon/Chi_muc_V7.csv',[['Tài liệu','Miền','Mã liên quan','Nội dung','Ngày đọc']]+[[u,urlsplit(u).hostname,', '.join(sorted(z['ids'])),', '.join(sorted(z['topic'])),b['date']]for u,z in sorted(URLs.items())])
    for name,rows in [('Du_lieu/Thong_so',specs),('Du_lieu/Kich_thuoc',sizes),('Du_lieu/So_do_kich_thuoc',diagrams),('Tien_do_3D',progress)]:out(name+'.csv',rows)
    titles=list(db['labels'].values())
    head=['Mã','Tên','Nhóm','Hãng']+[t if titles.count(t)==1 else f'{t} ({k})'for k,t in db['labels'].items()]+['Nguồn']
    assert len(head)==len(set(head))
    out('Danh_muc_1000.csv',[head]+[[r['id'],r['name'],r['d'],r['maker']]+[r['s'].get(k,'') for k in db['labels']]+[' | '.join(r['sources'])]for r in allrows])
    write('atlas.json',encode(db))
    print(db['stats7'])
    return db

if __name__=='__main__':
    build(read(sys.argv[1] if len(sys.argv)>1 else 'batch7.json'))
