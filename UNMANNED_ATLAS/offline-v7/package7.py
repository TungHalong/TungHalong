import hashlib,zipfile
from pathlib import Path
base=Path("dist/Atlas_1000_V7")
out=base.parent/(base.name+'_Offline.zip')
def digest(b):return hashlib.sha256(b).hexdigest()
files=sorted(f for f in base.rglob('*') if f.is_file()and f.name!='SHA256.txt' and '__pycache__' not in f.parts)
assert not any(p.stat().st_size==0 for p in files)
sums={f.relative_to(base).as_posix():digest(f.read_bytes())for f in files}
stamp=base/'SHA256.txt'
stamp.write_text(''.join(f'{v}  {k}\n' for k,v in sums.items()))
files.append(stamp)
with zipfile.ZipFile(out,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for f in files:z.write(f,f.relative_to(base.parent),compress_type=zipfile.ZIP_STORED if f.suffix.lower() in ['.png','.jpg','.mp4','.webp','.pdf']else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))==len(files)
 for k,v in sums.items():assert digest(z.read(base.name+'/'+k))==v,k
print('Verified',len(files),out.stat().st_size,digest(out.read_bytes()))
