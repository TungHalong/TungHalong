#!/usr/bin/env python3
"""Khôi phục bản sao BTV trên máy cá nhân. Chỉ đọc các mảnh ở cùng thư mục."""
import argparse, hashlib, hmac, json, os, platform, re, shutil, subprocess, sys
import tarfile, tempfile, zipfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
KEYNAME = 'Khoa_BTV_20261212.txt'
DOMAIN = b'BTV-2026-12-12/manifest/v1'
def check(value, msg):
    if not value:
        raise ValueError(msg)

def path_inside(root, name):
    p = PurePosixPath(name)
    check(name and not p.is_absolute() and '..' not in p.parts and '\\' not in name, 'Đường dẫn ngoài thư mục khôi phục')
    return root.joinpath(*p.parts)

def copy_entry(root, name, stream, mode):
    target = path_inside(root, name)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as f:
        shutil.copyfileobj(stream, f, 1024*1024)
    target.chmod(0o700 if mode & 0o111 else 0o600)

def unpack(archive, root):
    if archive.name.endswith('.tar.xz'):
        with tarfile.open(archive, 'r:xz') as t:
            for m in t:
                check(m.isfile(), 'Có liên kết hoặc thư mục bất thường')
                with t.extractfile(m) as src:
                    copy_entry(root, m.name, src, m.mode)
        archive.unlink()
    elif archive.name.endswith('.zip'):
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if info.is_dir():
                    continue
                with z.open(info) as src:
                    copy_entry(root, info.filename, src, info.external_attr >> 16)
        (root/'ban_giao').mkdir(exist_ok=True)
        archive.rename(root/'ban_giao'/archive.name)
    elif archive.name.endswith('.onnx'):
        (root/'Mo_hinh_tham_chieu').mkdir(exist_ok=True)
        archive.rename(root/'Mo_hinh_tham_chieu'/archive.name)

def decryptor(key, tmp):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        if platform.system() != 'Darwin' or not shutil.which('swiftc'):
            raise RuntimeError('Thiếu thư viện cryptography. Xem hướng dẫn cài trong README.md.')
        cli = tmp/'giaima'
        subprocess.run(['swiftc', str(HERE/'giaima.swift'), '-o', str(cli)], check=True)
        def decrypt(name, data):
            return subprocess.run([str(cli), name], input=key+data, stdout=subprocess.PIPE, check=True).stdout
        return decrypt
    aes = AESGCM(key)
    return lambda name, data: aes.decrypt(data[:12], data[12:], name.encode('ascii'))

def recover():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--key', type=Path, default=Path.home()/'Downloads'/KEYNAME, help='Vị trí tệp mở khóa riêng')
    ap.add_argument('--out', type=Path, default=Path.home()/'BTV_20261212', help='Thư mục mới để nhận dữ liệu')
    ap.add_argument('--only', nargs='+', help='Chọn nhóm cần khôi phục, mặc định lấy tất cả')
    opt = ap.parse_args()
    key = bytes.fromhex(opt.key.expanduser().read_text(encoding='ascii').strip())
    raw = (HERE/'manifest.json').read_bytes()
    authkey = hmac.digest(key, DOMAIN, 'sha256')
    check(len(key)==32 and hmac.compare_digest(hmac.new(authkey, raw, 'sha256').hexdigest(), (HERE/'manifest.hmac').read_text().strip()), 'Sai khóa hoặc danh mục không còn nguyên vẹn')
    groups = json.loads(raw)['groups']
    chosen = list(dict.fromkeys(opt.only or groups.keys()))
    check(all(g in groups for g in chosen), 'Nhóm không hợp lệ. Chọn trong ' + ', '.join(groups))
    out = opt.out.expanduser().absolute()
    check(not out.exists() and not out.is_symlink(), 'Đích đã tồn tại. Chọn thư mục mới với --out')
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix='btv-tam-') as d:
        tmp = Path(d)
        decrypt = decryptor(key, tmp)
        result = tmp/'result'
        result.mkdir(mode=0o700)
        for group in chosen:
            obj = groups[group]
            print('Đang khôi phục',group,flush=True)
            target = path_inside(result, obj['file'])
            h = hashlib.sha256()
            with target.open('xb') as fh:
                for part in obj['parts']:
                    name = part['file']
                    chunk = path_inside(HERE/'parts',name).read_bytes()
                    check(len(chunk)==part['bytes'] and hashlib.sha256(chunk).hexdigest()==part['sha256'], 'Cần tải lại '+name)
                    data = decrypt(name,chunk)
                    h.update(data)
                    fh.write(data)
            check(h.hexdigest()==obj['sha256'] and target.stat().st_size==obj['size'],'Tệp sau giải mã không khớp')
            unpack(target,result)
        check(not out.exists(),'Đích đang được sử dụng')
        result.rename(out)
    print('Đã xác minh và khôi phục tại',out)

if __name__=='__main__':
    os.umask(0o077)
    try:
        recover()
    except Exception as exc:
        sys.exit('Không thể hoàn tất. '+(str(exc) or type(exc).__name__))
