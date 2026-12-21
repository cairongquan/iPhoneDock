"""J210-only experimental entry. Existing entries and the loader stay untouched."""
from pathlib import Path
import hashlib
import os
import sys

BASE='048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8'
TX='b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191'


def require(ok):
    if not ok:
        raise ValueError('J210 transport precondition failed')


def config(text):
    require('unsafe_speakers' not in text and 'j210.gpu_apps' not in text)
    for line in ('title Debian j210-full','devicetree /j210-full/t8020-j210.dtb'):
        require(text.splitlines().count(line)==1)
    lines=text.splitlines()
    for key in ('title','linux','initrd','devicetree','options'):
        require(sum(x.split()[:1]==[key] for x in lines)==1)
    opt,=[i for i,x in enumerate(lines) if x.startswith('options ')]
    lines[opt]+=' j210.gpu_apps=1'
    return '\n'.join(x.replace('j210-full','j210-gpu-dma') if x.startswith(('title ','devicetree ')) else x for x in lines)+'\n'


def install(boot,tree):
    entries=boot/'loader/entries'
    old={p:p.read_bytes() for p in [boot/'loader/loader.conf',*entries.glob('*.conf')]}
    require(all(b'unsafe_speakers' not in content for content in old.values()))
    require(hashlib.sha256((boot/'j210-full/t8020-j210.dtb').read_bytes()).hexdigest()==BASE)
    require(hashlib.sha256(tree).hexdigest()==TX)
    text=config(old[entries/'j210-full.conf'].decode())
    for line in text.splitlines():
        if line.startswith(('linux ','initrd ')):
            require((boot/line.split()[1].lstrip('/')).is_file())
    directory=boot/'j210-gpu-dma'
    entry=entries/'j210-gpu-dma.conf'
    require(not os.path.lexists(entry))
    directory.mkdir()
    dt=directory/'t8020-j210.dtb'
    written=[]
    try:
        for path,data in [(dt,tree),(entry,text.encode())]:
            with path.open('xb') as f:
                written.append(path)
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            require(path.read_bytes()==data)
        require(all(p.read_bytes()==data for p,data in old.items()))
    except BaseException:
        for p in reversed(written):
            p.unlink()
        directory.rmdir()
        raise


if __name__=='__main__':
    require(b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'))
    require(Path('/sys/module/snd_soc_apple_t8020_speakers/parameters/unsafe_speakers').read_text().strip()=='N')
    install(Path('/boot'),Path(sys.argv[1]).read_bytes())
    print('J210 transport entry verified. Original entries and loader unchanged.')
