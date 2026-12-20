"""J210 only. Append a separate boot entry last. Never overwrite existing files."""
from pathlib import Path
import hashlib
import os
import sys


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(boot, firmware, stage, install):
    entries = boot/'loader/entries'
    source = entries/'j210-wifi-power.conf'
    loader = boot/'loader/loader.conf'
    original = boot/'j210-wifi-power/t8020-j210.dtb'
    old = {p: sha(p.read_bytes()) for p in [loader, original, *entries.glob('*.conf')]}
    require(old[original] == '8d9fff09b603d246d3ae3eef21efd5a92b002c0d9cf48df708d46c1c7d4d8646', 'base DT')
    require('default debian-22a31a18-*' in loader.read_text().splitlines(), 'loader')
    config = source.read_text()
    for line in ['title Debian j210-wifi-power', 'devicetree /j210-wifi-power/t8020-j210.dtb']:
        require(config.splitlines().count(line)==1, 'unexpected base entry')
        config = config.replace(line, line.replace('j210-wifi-power','j210-full'))
    folder = boot/'j210-full'
    entry = entries/'j210-full.conf'
    require(not os.path.lexists(folder) and not os.path.lexists(entry), 'entry already present')
    files = {}
    for ext, digest in [('bin','bf13720c38093703df69aa7e16b308fa9c2350393d452efc23cd9ab599f75721'),
                        ('ptb','e00e8526523ca8e984dabe6171f29fe327260bd283055a8db02b73ed5a56543d')]:
        name = 'brcmbt4377b2-apple,meekoa-m.'+ext
        data = (stage/name).read_bytes()
        require(sha(data)==digest and not os.path.lexists(firmware/name), 'firmware mismatch or present')
        files[firmware/name] = data
    tree = (stage/'j210-full.dtb').read_bytes()
    require(sha(tree)=='048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8','candidate')
    files[folder/'t8020-j210.dtb'] = tree
    if not install:
        return
    created = []
    folder.mkdir()
    try:
        for path, data in [*files.items(), (folder/'entry.tmp',config.encode())]:
            with path.open('xb') as f:
                created.append(path)
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            require(path.read_bytes()==data, 'readback')
        require(not os.path.lexists(entry), 'entry appeared')
        created[-1].rename(entry)
        created[-1] = entry
        os.sync()
        require(entry.read_text()==config and all(sha(p.read_bytes())==h for p,h in old.items()),
                'entry readback or originals')
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        folder.rmdir()
        raise


if __name__ == '__main__':
    require(sys.argv[1:] in (['--check'],['--install']), 'mode')
    require(os.uname().release=='7.3.0-rc1-orchard-apple-16k' and os.path.ismount('/boot'), 'boot')
    require(b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'), 'board')
    require(Path('/sys/bus/pci/devices/0000:01:00.1/device').read_text().strip()=='0x5fa0', 'BT PCI')
    require(Path('/sys/class/net/wlan0/device/of_node/apple,module-vendor').read_bytes().rstrip(b'\0')==b'm', 'module')
    prepare(Path('/boot'),Path('/lib/firmware/brcm'),Path.cwd(),sys.argv[1]=='--install')
    print('J210 full',sys.argv[1],'verified')
