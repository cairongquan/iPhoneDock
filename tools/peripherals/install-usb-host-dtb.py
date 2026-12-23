"""Add a separate J210 USB Host DTB boot entry. Never change the default."""
from pathlib import Path
import hashlib
import os
import sys

BASE = 'b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191'
TEST = '93966525a7df2337b3504f74d1f11c457ebbe8a7fdc5717638c918e25013f15a'
NAME = 'j210-usb-host-dtb'
SOURCE = 'j210-gpu-dma'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def config(text):
    lines = text.splitlines()
    for old, new in (
        ('title Debian ' + SOURCE, 'title Debian ' + NAME),
        ('devicetree /' + SOURCE + '/t8020-j210.dtb', 'devicetree /' + NAME + '/t8020-j210.dtb'),
    ):
        require(lines.count(old) == 1, 'unexpected gpu-dma entry')
        text = text.replace(old, new)
        lines = text.splitlines()
    require('unsafe_speakers' not in text, 'unsafe speakers')
    require(sum(x.split()[:1] == ['linux'] for x in lines) == 1, 'linux')
    require(sum(x.split()[:1] == ['initrd'] for x in lines) == 1, 'initrd')
    require(sum(x.split()[:1] == ['options'] for x in lines) == 1, 'options')
    return text if text.endswith('\n') else text + '\n'


def prepare(boot, tree, install):
    entries = boot / 'loader/entries'
    loader = boot / 'loader/loader.conf'
    original = boot / SOURCE / 't8020-j210.dtb'
    old_entry = entries / (SOURCE + '.conf')
    folder = boot / NAME
    entry = entries / (NAME + '.conf')
    previous = {p: digest(p.read_bytes()) for p in [loader, original, old_entry, *entries.glob('*.conf')]}
    require(previous[original] == BASE, 'daily DTB mismatch')
    require(digest(tree) == TEST, 'test DTB mismatch')
    require('default debian-22a31a18-*' in loader.read_text().splitlines(), 'default mismatch')
    text = config(old_entry.read_text())
    for line in text.splitlines():
        if line.startswith(('linux ', 'initrd ')):
            rel = line.split()[1].lstrip('/')
            require((boot / rel).is_file(), 'missing ' + rel)
    require(not os.path.lexists(folder) and not os.path.lexists(entry), 'existing test left intact')
    if not install:
        return text
    created = []
    folder.mkdir()
    try:
        dtb = folder / 't8020-j210.dtb'
        staged = folder / 'entry.tmp'
        for path, data in ((dtb, tree), (staged, text.encode())):
            with path.open('xb') as out:
                created.append(path)
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
            require(path.read_bytes() == data, 'readback')
        require(not os.path.lexists(entry), 'entry appeared')
        staged.rename(entry)
        created[-1] = entry
        os.sync()
        require(entry.read_text() == text, 'entry readback')
        require(all(digest(p.read_bytes()) == sha for p, sha in previous.items()), 'original changed')
    except BaseException:
        for path in reversed(created):
            path.unlink(missing_ok=True)
        if folder.exists():
            folder.rmdir()
        raise
    return text


if __name__ == '__main__':
    require(sys.argv[1:] in (['--check'], ['--install']), 'expected --check or --install')
    require(b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'), 'wrong board')
    require(os.uname().release == '7.3.0-rc1-orchard-apple-16k', 'wrong kernel')
    require(os.path.ismount('/boot'), 'boot not mounted')
    tree = Path(NAME + '.dtb').read_bytes()
    prepare(Path('/boot'), tree, sys.argv[1] == '--install')
    print('USB Host DTB', sys.argv[1], 'verified. Daily entry and default unchanged.')
