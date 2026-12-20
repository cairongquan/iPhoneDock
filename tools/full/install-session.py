"""Execute locally on the Mac. No sudo. Stage the four pinned libraries and two new menu files."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tarfile
import run

remote = r'''
from pathlib import Path
import hashlib,json,os,shutil,subprocess
root=Path.home()/'.local/share'
dest=root/'j210-gpu'
menu=root/'applications'
if not menu.is_dir() or os.path.lexists(dest) or b'apple,j210' not in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'):
    raise SystemExit('wrong target or already installed')
items=[('apps','A12 GPU Applications','A12 GPU 应用启动器','applications-graphics'),
       ('desktop','A12 GPU Desktop','A12 GPU 独立桌面','video-display')]
created=[]
dest.mkdir(mode=0o700)
try:
    for name,digest in json.loads(Path('manifest.json').read_text()).items():
        data=Path(name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError('input')
        (dest/name).write_bytes(data)
        if (dest/name).read_bytes()!=data:
            raise ValueError('readback')
    (dest/'icd.json').write_text(json.dumps({'file_format_version':'1.0.0','ICD':{
        'library_path':str(dest/'libvulkan_asahi.so'),'api_version':'1.4.366'}}))
    command='/usr/bin/python3 -B '+str(dest/'gpu-session.py')
    (dest/'weston.ini').write_text('[launcher]\nicon=/usr/share/icons/hicolor/48x48/apps/org.xfce.terminal.png\npath='+command+' client\n')
    for mode,title,cn,icon in items:
        path=menu/('j210-gpu-'+mode+'.desktop')
        text=('[Desktop Entry]\nType=Application\nName='+title+'\nName[zh_CN]='+cn+
              '\nIcon='+icon+'\nExec='+command+' '+mode+'\nTerminal=false\nCategories=System;\n')
        with path.open('x') as f:
            created.append(path)
            f.write(text)
        subprocess.run(['desktop-file-validate',path],check=True)
    print('Two user entries validated, hashes verified')
except BaseException:
    for path in created:
        path.unlink(missing_ok=True)
    shutil.rmtree(dest)
    raise
'''


def bundle():
    pins = {k:v for k,v in run.pins.items() if k.startswith('lib')}
    files = {k:(run.cache/'vk/usr/lib'/k).read_bytes() for k in pins}
    if len(pins)!=4 or any(hashlib.sha256(files[k]).hexdigest()!=v for k,v in pins.items()):
        raise ValueError('library pin')
    files['pins.json']=json.dumps(pins).encode()
    files['gpu-session.py']=Path('tools/full/gpu-session.py').read_bytes()
    files['Mesa-license.rst']=Path('diagnostics/gpu-fw/mesa-orchard-root/usr/share/licenses/mesa/license.rst').read_bytes()
    for pkg,name in [('libdisplay-info-*.tar.xz','libdisplay-info/LICENSE'),('wayland.tar.xz','wayland/COPYING')]:
        with tarfile.open(next(run.cache.glob(pkg))) as archive:
            files[name.replace('/','-')]=archive.extractfile('usr/share/licenses/'+name).read()
    files['SPIRV-license.txt']=b'SPIRV-Tools: Apache-2.0, see /usr/share/common-licenses/Apache-2.0\n'
    files['manifest.json']=json.dumps({k:hashlib.sha256(v).hexdigest() for k,v in files.items()}).encode()
    files['install.py']=remote.encode()
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode='w') as tar:
        for name,data in files.items():
            info=tarfile.TarInfo(name)
            info.size=len(data)
            tar.addfile(info,io.BytesIO(data))
    return out.getvalue()


if __name__=='__main__':
    import sys
    data=bundle()
    if sys.argv[1:]==['--check']:
        print('session bundle verified')
    elif sys.argv[1:]==['--install']:
        ssh=run.connect()
        subprocess.run(ssh+['''set -eu; umask 077; d=$(mktemp -d /dev/shm/session.XXXXXXXX)
trap 'rm -rf "$d"' EXIT
cd "$d"; tar xf -; python3 -B install.py'''],input=data,check=True,timeout=45)
    else:
        raise SystemExit('choose --check or --install')
