"""Convert pinned Neobotix visual meshes for an offline education catalogue.
Run from the directory containing upstream/ (neo_simulation2) and assets/.
Requires NumPy and SciPy. Never executes Xacro or opens remote assets.
"""
from pathlib import Path
import base64, json, struct, hashlib, xml.etree.ElementTree as ET
import numpy as np
from scipy.spatial.transform import Rotation
from functools import lru_cache

SRC, OUT = Path('upstream'), Path('assets')
PIN=json.loads(Path(__file__).with_name('neobotix-source.json').read_text())
COLORS=['#306196','#09978A','#EA8829','#AC527B']
ROBOTS={
 'mp_400':('MP-400',['Thân xe','Hai bánh chính','Bốn bánh đỡ','Cụm quét phía trước']),
 'mp_500':('MP-500',['Thân xe','Hai bánh chính','Bánh đỡ phía sau','Cụm quét phía trước']),
 'mpo_500':('MPO-500',['Thân xe','Hai bánh trước','Hai bánh sau','Cụm quét hai đầu']),
 'mpo_700':('MPO-700',['Thân xe','Bốn cụm gá bánh','Bốn bánh xe','Cụm quét hai góc'])}

def verify():
    for name,sha in PIN['files'].items():
        b=(SRC/name).read_bytes()
        assert hashlib.sha1(b'blob %d\0'%len(b)+b).hexdigest()==sha, name

def vec(s):
    return np.fromstring(s,sep=' ')

def transform(origin,extra='0 0 0'):
    if origin is None: return np.eye(4)
    t=np.eye(4)
    t[:3,:3]=(Rotation.from_euler('xyz',vec(origin.get('rpy','0 0 0')))*
               Rotation.from_euler('xyz',vec(extra))).as_matrix()
    t[:3,3]=vec(origin.get('xyz','0 0 0'))*1000
    return t

@lru_cache(None)
def collada(filename):
    assert filename in PIN['files']
    root=ET.parse(SRC/filename)
    for el in root.iter(): el.tag=el.tag.split('}')[-1]
    assert root.findtext('.//up_axis')=='Z_UP' and float(root.find('.//unit').get('meter'))==1
    coords=[]; faces=[]; ix=0
    for node in root.iter('node'):
        for inst in node.findall('instance_geometry'):
            geo=root.find(".//geometry[@id='%s']/mesh"%inst.get('url')[1:])
            src=geo.find("vertices/input[@semantic='POSITION']").get('source')[1:]
            points=vec(geo.findtext("source[@id='%s']/float_array"%src)).reshape(-1,3)
            mat=vec(node.findtext("matrix")).reshape(4,4)
            points=points@mat[:3,:3].T+mat[:3,3]
            coords.append(points)
            for tri in geo.findall('triangles'):
                stride=1+max(int(x.get('offset')) for x in tri.findall('input'))
                col=int(tri.find("input[@semantic='VERTEX']").get('offset'))
                f=np.fromstring(tri.findtext('p'),sep=' ',dtype=np.int32)[col::stride].reshape(-1,3)
                assert len(f)==int(tri.get('count')) and f.min()>=0 and f.max()<len(points)
                faces.append(f+ix)
            ix+=len(points)
    return np.vstack(coords),np.vstack(faces)

def assemble(model):
    folder=f'robots/{model}'
    src=folder+f'/urdf/{model}_body.urdf.xacro'
    tree=ET.parse(SRC/src)
    pieces=[]
    def add(file,mat,group):
        v,f=collada(file)
        v=v@mat[:3,:3].T+mat[:3,3]
        pieces.append((v,f,group))
    joints={j.find('child').get('link'):transform(j.find('origin')) for j in tree.findall('joint')}
    for link in tree.findall('link'):
        visual=link.find('visual')
        if visual is None:continue
        k=link.get('name'); mesh=visual.find('geometry/mesh')
        assert np.allclose(vec(mesh.get('scale')),0.001)
        add(mesh.get('filename').split('neo_simulation2/')[1],
            joints.get(k,np.eye(4))@transform(visual.find('origin')),
            0 if k=='base_link' else 2 if 'caster' in k else 3)
    heads={}
    for macro in tree.getroot():
        tag=macro.tag.split('}')[-1]
        if not tag.endswith('wheel'):continue
        assert np.allclose(vec(macro.get('model_scale')),0.001)
        origin=macro.find('origin')
        if model=='mpo_700':
            if 'caster' in tag:
                heads[macro.get('caster_prefix')]=transform(origin)
                mat=transform(origin,macro.get('link_origin_rpy'))
                file,g='MPO-700-HEAD',1
            else:
                mat=heads[macro.get('parent_prefix')]@transform(origin,macro.get('link_origin_rpy'))
                file,g='MPO-700-WHEEL',2
        elif model=='mpo_500':
            mat=transform(origin)
            file,g='MPO-500-WHEEL',1 if 'front' in macro.get('wheel_prefix') else 2
        elif model=='mp_400' and 'caster' in tag:
            file,g,mat='MP-400-CASTER-WHEEL',2,transform(origin)
        else:
            # MP-500's macro has a zero visual origin for both handed wheel files.
            mat=transform(origin,macro.get('visual_origin_rpy') if model=='mp_400' else '0 0 0')
            file,g=macro.get('meshname'),1
        add(f'{folder}/meshes/{file}.dae',mat,g)
    return src,pieces

def merge(pieces,g):
    offset=0; vv=[];ff=[]
    for v,f,k in pieces:
        if k==g:
            vv.append(v);ff.append(f+offset);offset+=len(v)
    v=np.vstack(vv);f=np.vstack(ff)
    v,inv=np.unique(v,axis=0,return_inverse=True)
    f=inv.reshape(-1)[f]
    a,b,c=v[f].transpose(1,0,2)
    good=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-7
    f=f[good]
    f=f[np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]]
    ix,inv=np.unique(f,return_inverse=True)
    return v[ix],inv.reshape(-1,3)

def glb(path,groups,labels,colors=COLORS):
    # Input in mm, Z-up. Write glTF in meters, right-handed Y-up.
    data=bytearray()
    d=dict(asset={'version':'2.0','generator':'Atlas offline','copyright':'Neobotix GmbH, MIT, adapted by Atlas' if len(groups)>1 else 'Atlas'},scene=0,scenes=[dict(nodes=list(range(len(groups))))],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[])
    def put(v,target,typ,ct):
        k=len(d['bufferViews'])
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=v.nbytes,target=target))
        data.extend(v.tobytes())
        d['accessors'].append(dict(bufferView=k,componentType=ct,count=len(v),type=typ,min=np.atleast_1d(v.min(axis=0)).tolist(),max=np.atleast_1d(v.max(axis=0)).tolist()))
        return k
    for i,(v,f) in enumerate(groups):
        xyz=np.array(v,dtype=float)[:,[0,2,1]]*[.001,.001,-.001]
        pos=put(xyz.astype('<f4'),34962,'VEC3',5126)
        ind=put(np.array(f,dtype='<u4').ravel(),34963,'SCALAR',5125)
        color=[(int(colors[i][j:j+2],16)/255)**2.2 for j in (1,3,5)]
        d['materials'].append(dict(name=labels[i],doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=color+[1],metallicFactor=.23,roughnessFactor=.58)))
        d['meshes'].append(dict(name=labels[i],primitives=[dict(attributes={'POSITION':pos},indices=ind,material=i,mode=4)]))
        d['nodes'].append(dict(name=labels[i],mesh=i))
    d['buffers']=[dict(byteLength=len(data))]
    h=json.dumps(d,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(data),len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)

def preview(groups):
    p=np.vstack([v for v,_ in groups])
    center=(p.max(0)+p.min(0))/2
    scale=9300/np.ptp(p,axis=0).max()
    for step in [0,.6,1,1.6,2,2.6,3.2,4,6]:
        vv=[]; ff=[]; n=0
        for g,(v,f) in enumerate(groups):
            if step:
                _,idx,inverse=np.unique(np.rint(v/step),axis=0,return_index=True,return_inverse=True)
                v=v[idx];f=inverse.reshape(-1)[f]
            v,idx=np.unique(np.rint((v-center)*scale).astype('<i2'),axis=0,return_inverse=True)
            f=idx.reshape(-1)[f]
            f=f[np.all(np.diff(np.sort(f,axis=1),axis=1)!=0,axis=1)]
            f=f[np.unique(np.sort(f,axis=1),axis=0,return_index=True)[1]]
            ff.append(np.column_stack((f+n,np.full((len(f),2),g))))
            vv.append(v);n+=len(v)
        if n<=65535 and sum(len(f) for f in ff)<=104000:break
    assert n<=65535
    v=np.vstack(vv);f=np.vstack(ff).astype('<u2')
    assert np.isfinite(v).all() and f[:,:3].max()<n and len(np.unique(f[:,4]))==4
    dims=np.ptp(v.astype('float64')[np.unique(f[:,:3])],axis=0)/scale
    enc=lambda a:base64.b64encode(a.tobytes()).decode()
    return dict(bv=enc(v),bf=enc(f),mats=COLORS),len(f),np.abs(dims-np.ptp(p,axis=0)).round(4).tolist()

def build():
    verify()
    for name in ('GLB','Ho_so'): (OUT/name).mkdir(exist_ok=True,parents=True)
    meshes={}
    for index,(model,(label,labels)) in enumerate(ROBOTS.items(),93):
        uid=f'UGV-{index:04d}'; key='neo_'+model
        src,pieces=assemble(model)
        groups=[merge(pieces,g) for g in range(4)]
        dims=np.ptp(np.vstack([v for v,f in groups]),axis=0)
        for v,f in groups: print(label,len(v),len(f),v.min(0).round(1),v.max(0).round(1))
        print('extent',dims.round(1))
        file=f'GLB/{uid}_{model}.glb'
        glb(OUT/file,groups,labels)
        quick,faces,err=preview(groups)
        title='Neobotix '+label
        meshes[key]=dict(quick,title=title,labels=labels)
        repo,ref=PIN['repository'],PIN['commit']
        tips=['Cụm thân thể hiện bề mặt ngoài và sàn của '+label+'.',labels[1]+' được tách theo mô tả hình học của '+label+'.',labels[2]+' hiển thị cùng tỷ lệ với thân xe khi chọn Toàn bộ.',labels[3]+' được thể hiện bằng lưới mô phỏng của Neobotix.']
        m=dict(model=model,mesh=key,id=uid,title=title,labels=labels,tips=tips,ref=ref,repo=repo,lic='neo',source=f'https://github.com/{repo}/blob/{ref}/{src}',glb=file,
            dims=dims.round(4).tolist(),previewError=err,triangles=sum(len(f) for v,f in groups),preview=faces,sections=4,order=[sum(k==g for v,f,k in pieces) for g in range(4)],
            level='Mô phỏng của hãng · Neobotix',label='Neobotix · mô phỏng',
            note='Mô hình mô phỏng '+label+' của Neobotix. Atlas phân bốn nhóm màu, giữ tỷ lệ lưới nguồn. Kích thước bao lưới có thể khác số đo trong danh mục.',
            advice='Chọn Kích thước để đối chiếu. Cần kiểm tra phiên bản và phụ kiện trước khi dùng số đo.',page=None)
        (OUT/'Ho_so'/f'{uid}.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
    (OUT/'mesh.json').write_text(json.dumps(meshes,ensure_ascii=False))
if __name__=='__main__':build()
