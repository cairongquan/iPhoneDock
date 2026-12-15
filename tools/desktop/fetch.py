"""Populate an offline Debian mirror. Run in build/v034."""
import re, lzma, hashlib, subprocess, concurrent.futures
from pathlib import Path
root=Path('exchange')
index=root/'dists/trixie/main/binary-arm64/Packages.xz'
assert hashlib.sha256(index.read_bytes()).hexdigest()=='5b9a010e6730e4019e90fcb81c92ad59f061955890d691b7d111637d3f8d3dab'
fields={}
for block in lzma.decompress(index.read_bytes()).decode().split('\n\n'):
    d=dict(re.findall(r'^(Package|Depends|Pre-Depends|Filename|SHA256|Priority|Essential|Size|Version): (.*)$',block,re.M))
    if 'Package' in d: fields[d['Package']]=d
wanted=set()
def add(name):
    name={'awk':'mawk','default-dbus-session-bus':'dbus-x11'}.get(name,name)
    if name in wanted:return
    if name not in fields:
        raise ValueError(name)
    wanted.add(name)
    for key in ['Pre-Depends','Depends']:
        for group in fields[name].get(key,'').split(','):
            choices=[s.strip().split(' ')[0].split(':')[0] for s in group.split('|') if s.strip()]
            if choices:add(next((n for n in choices if n in fields),choices[0]))
for name,d in fields.items():
    if d.get('Priority')=='required' or d.get('Essential')=='yes':add(name)
for name in 'debootstrap apt debian-archive-keyring gpgv xfce4 xfce4-terminal dbus-x11 xvfb x11-utils x11-apps xdotool mesa-utils libgl1-mesa-dri fonts-dejavu-core fonts-wqy-zenhei xauth systemd-sysv udev linux-image-arm64 initramfs-tools'.split():add(name)
print(len(wanted),sum(int(fields[n]['Size']) for n in wanted)//1000000,'MB',flush=True)
def get(n):
    d=fields[n]; f=root/d['Filename']; f.parent.mkdir(parents=True,exist_ok=True)
    assert re.fullmatch('pool/main/[A-Za-z0-9+._~/-]+',d['Filename']) and '..' not in Path(d['Filename']).parts, d['Filename']
    def good(path):return path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==d['SHA256']
    if good(f):return
    temp=f.with_suffix('.part')
    for h in ['mirrors.tuna.tsinghua.edu.cn/debian','mirrors.aliyun.com/debian','deb.debian.org/debian','snapshot.debian.org/archive/debian/20261214T000000Z']:
        if subprocess.call(['curl','-fsL','--max-time','60','--connect-timeout','8','https://'+h+'/'+d['Filename'],'-o',str(temp)])==0 and good(temp):
            temp.replace(f);return
    print('missing',n,flush=True)
    return n
with concurrent.futures.ThreadPoolExecutor(10) as pool:
    bad=list(filter(None,pool.map(get,sorted(wanted,key=lambda n:-int(fields[n]['Size'])))))
if bad:raise SystemExit(str(bad))
