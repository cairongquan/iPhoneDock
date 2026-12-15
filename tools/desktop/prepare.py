"""Fetch the exact signed release and metadata. Do not silently roll forward."""
from pathlib import Path
import hashlib
import subprocess

repo = Path('exchange/dists/trixie')
for name,digest in [
    ('InRelease','bfacad4ca61899ce20d4a0d439f29339f66541561b67506364efb88e27dee870'),
    ('main/binary-arm64/Packages.xz','5b9a010e6730e4019e90fcb81c92ad59f061955890d691b7d111637d3f8d3dab')]:
    target = repo/name
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==digest:
        continue
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_suffix('.part')
    for url in ['https://mirrors.tuna.tsinghua.edu.cn/debian','https://deb.debian.org/debian',
                'https://snapshot.debian.org/archive/debian/20261214T000000Z']:
        if subprocess.call(['curl','-fsSL','--max-time','90',url+'/dists/trixie/'+name,'-o',str(tmp)])==0 and hashlib.sha256(tmp.read_bytes()).hexdigest()==digest:
            tmp.replace(target)
            break
    else: raise SystemExit('Pinned Debian metadata unavailable: '+name)
