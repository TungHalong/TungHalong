"""Authenticated encrypted backup of SQLite DEMO data (not live database encryption).
Requires Python >=3.11 with sqlite serialize/deserialize and cryptography package.
"""
import argparse,hashlib,sqlite3,os,secrets,getpass
from pathlib import Path
MAGIC=b'AMV15BACKUP\x01';LIMIT=250_000_000
def require(ok,msg):
 if not ok:raise ValueError(msg)
def key(passphrase,salt):
 require(isinstance(passphrase,str) and 12<=len(passphrase)<=256,'Cụm mật khẩu 12–256 ký tự')
 return hashlib.pbkdf2_hmac('sha256',passphrase.encode(),salt,600000,32)
def encrypt(data,passphrase):
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 require(0<len(data)<=LIMIT,'Kích thước SQLite không hợp lệ')
 salt=secrets.token_bytes(16);nonce=secrets.token_bytes(12);header=MAGIC+salt+nonce
 return header+AESGCM(key(passphrase,salt)).encrypt(nonce,data,header)
def decrypt(blob,passphrase):
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 from cryptography.exceptions import InvalidTag
 n=len(MAGIC)
 require(blob.startswith(MAGIC) and n+16+12+16<len(blob)<=LIMIT+n+44,'Định dạng hoặc kích thước không hợp lệ')
 try:return AESGCM(key(passphrase,blob[n:n+16])).decrypt(blob[n+16:n+28],blob[n+28:],blob[:n+28])
 except InvalidTag:raise ValueError('Sai cụm mật khẩu hoặc bản sao lưu bị thay đổi') from None
def checkdb(c):
 require(c.execute('PRAGMA integrity_check').fetchone()[0]=='ok','SQLite integrity lỗi')
 require(not c.execute('PRAGMA foreign_key_check').fetchone(),'Khóa ngoại lỗi')
 require({'patients','visits','products','local_users'}<={r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")},'Không phải cơ sở dữ liệu V1.5')
def exclusive(path,data):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
 try:
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
 except BaseException:
  Path(path).unlink(missing_ok=True);raise
def create(dbfile,dest,pw):
 p=Path(dbfile).resolve();require(p.is_file() and p.stat().st_size<=LIMIT,'DB không tồn tại hoặc quá lớn')
 require(not Path(dest).exists(),'Không ghi đè')
 with sqlite3.connect(p.as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(':memory:') as mem:
  src.backup(mem);checkdb(mem);data=mem.serialize()
 exclusive(dest,encrypt(data,pw));return {'bytes':Path(dest).stat().st_size,'sha256':hashlib.sha256(Path(dest).read_bytes()).hexdigest()}
def restore(src,dest,pw):
 p=Path(src);require(p.is_file() and p.stat().st_size<=LIMIT+100,'Backup không hợp lệ')
 require(not Path(dest).exists(),'Không ghi đè DB')
 data=decrypt(p.read_bytes(),pw)
 with sqlite3.connect(':memory:') as mem:mem.deserialize(data);checkdb(mem)
 exclusive(dest,data);return {'bytes':len(data),'integrity':'ok'}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('action',choices=['create','restore']);a.add_argument('--source',required=True);a.add_argument('--dest',required=True);p=a.parse_args()
 pw=getpass.getpass('Cụm mật khẩu backup: ')
 if p.action=='create':require(pw==getpass.getpass('Nhập lại: '),'Không khớp')
 print((create if p.action=='create' else restore)(p.source,p.dest,pw))
