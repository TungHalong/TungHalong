"""Bootstrap the source checkout from the user's original ZIPs, without unpacking unrelated files."""
import argparse,hashlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXPECTED={'rc':'44c47e6c5bad5163659e9667170b053b398008c3d41f8fca932ec0cd9697c944','base':'6eb57d56881945a599920cd08e01b3054242c213cd837f2634743c7f66d1d68e','ui':'b60bac34622486af43f73aa8d31a9f674275bca428db7e2b29ba2111483fede1'}
def verify(p,key):
 if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=EXPECTED[key]:raise ValueError(key+' SHA256 mismatch')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--rc',required=True);p.add_argument('--base',required=True);p.add_argument('--ui',required=True);a=p.parse_args()
 for k in EXPECTED:verify(getattr(a,k),k)
 with zipfile.ZipFile(a.rc) as z,zipfile.ZipFile(a.ui) as h:
  for n in z.namelist():
   marker='/ui/'
   if marker not in n or n.endswith('/'):continue
   rel=n.split(marker,1)[1];f=(ROOT/'ui'/rel).resolve()
   if not f.is_relative_to(ROOT/'ui'):raise ValueError(n)
   raw=z.read(n)
   if rel not in ('profile.js','profile.json'):
    original='ARMY_HALONG_UI_Standalone_1_0/packages/medical/ui/'+rel
    if h.read(original)!=raw:raise ValueError('SDK mismatch '+rel)
   if f.exists() and f.read_bytes()!=raw:raise ValueError('Refuse overwrite '+rel)
   f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
 with zipfile.ZipFile(a.base) as z:
  raw=z.read('data/catalog_seed.json');f=ROOT/'data/catalog_seed.json'
  if f.exists() and f.read_bytes()!=raw:raise ValueError('Refuse overwrite catalog')
  f.write_bytes(raw)
 print('Verified three archives; staged catalog and SDK.')
