"""Read local build evidence only. No device access or network requests."""
from pathlib import Path
from hashlib import sha256
import gzip
import re
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'build/v031'
OUT = BUILD / 'exchange'

def require(ok, why):
    if not ok:
        raise ValueError(why)

def digest(path):
    value = sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            value.update(chunk)
    return value.hexdigest()

def inspect():
    log = (BUILD/'kernel.log').read_text(errors='replace').splitlines()
    print('CC / AS records:', sum(bool(re.match(r'^  (CC|AS) +', s)) for s in log))
    print('Latest:', next((s for s in reversed(log) if s.strip()), '')[:180])
    if (OUT/'kernel.config').exists():
        settings = set((OUT/'kernel.config').read_text().splitlines())
        required = ('ARM64_16K_PAGES BLK_DEV_INITRD RD_GZIP USB_DWC2 USB_GADGET '
                    'PHY_APPLE_AUSB USB_CONFIGFS_NCM USB_CONFIGFS_ACM USB_F_ACM '
                    'USB_F_NCM CONFIGFS_FS DEVTMPFS UNIX98_PTYS INET').split()
        for key in required:
            require('CONFIG_'+key+'=y' in settings, 'Missing '+key)
        print('Config OK, differs from default:', digest(OUT/'baseline.config') != digest(OUT/'kernel.config'))
    if (OUT/'kbuild.dtb').exists():
        subprocess.run(['node','tools/j210.mjs','--verify',str(OUT/'kbuild.dtb')],cwd=ROOT,check=True)
    if any('GUEST_EXIT=' in line and line.startswith('GUEST_EXIT=') and line != 'GUEST_EXIT=0' for line in log):
        raise ValueError('Guest build failed, inspect kernel.log')
    if 'KBUILD_COMPLETE' not in log or 'GUEST_EXIT=0' not in log:
        print('No completed guest run in kernel.log. Check the process separately.')
        return 2
    hashes = {}
    for row in (OUT/'kernel.sha256').read_text().splitlines():
        value, name = row.split()
        hashes[name] = value
    require(set(hashes) == {'baseline.config','config.diff','kernel.config','kbuild.dtb','Image.gz','modules.tar'},'Incomplete manifest')
    for name, value in hashes.items():
        require(digest(OUT/name) == value, 'Checksum mismatch: '+name)
    with gzip.open(OUT/'Image.gz','rb') as kernel:
        header = kernel.read(64)
        require(header[56:60] == b'ARMd', 'Not an ARM64 Image')
        require((int.from_bytes(header[24:32],'little') >> 1) & 3 == 2, 'Not a 16 KiB kernel')
        while kernel.read(1024*1024):
            pass
    expected = set((OUT/'modules.list').read_text().splitlines())
    require(bool(expected), 'No modules')
    seen = set()
    with tarfile.open(OUT/'modules.tar', 'r:') as archive:
        for entry in archive:
            require(entry.isfile() and entry.name in expected and entry.name.endswith('.ko'), 'Unexpected module entry')
            head = archive.extractfile(entry).read(20)
            require(head[:6] == b'\x7fELF\x02\x01' and head[18:20] == b'\xb7\0', 'Not an ARM64 module')
            seen.add(entry.name)
    require(seen == expected, 'Module list mismatch')
    print('Verified ARM64 Image.gz and', len(seen), 'modules. Hardware untested.')
    return 0

if __name__ == '__main__':
    try:
        sys.exit(inspect())
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
