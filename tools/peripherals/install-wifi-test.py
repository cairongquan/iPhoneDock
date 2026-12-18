"""Check or add a separate J210 boot entry. Never change the default."""
import hashlib
import os
from pathlib import Path
import sys


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def prepare(boot, tree, install, power=False):
    name = 'j210-wifi-power' if power else 'j210-wifi-test'
    pin = ('8d9fff09b603d246d3ae3eef21efd5a92b002c0d9cf48df708d46c1c7d4d8646' if power
           else '9cb124f8ff0ded4ed080e2528b6b0d9db14e4f05d5da55c2e5c4a1ecbbc010e3')
    folder = boot / name
    entries = boot / 'loader/entries'
    old = entries / 'j210-touch-v2.conf'
    new = entries / (name + '.conf')
    source = boot / 'j210-touch-v2'
    original = source / 't8020-j210.dtb'
    early = source / 'initrd-early'
    loader = boot / 'loader/loader.conf'
    previous = {p: digest(p.read_bytes()) for p in [loader, early, original, *entries.glob('*.conf')]}
    require('default debian-22a31a18-*' in loader.read_text().splitlines(), 'default mismatch')
    require(previous[original] == 'b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a', 'base mismatch')
    require(previous[early] == '25a00cf7b108198e0bc368098054912afa237eeaf4c6161da9ec32cdd63d765d', 'early mismatch')
    require(digest(tree) == pin, 'candidate mismatch')
    config = old.read_text()
    for key, value in [('title Debian J210 Touch v2', 'title Debian ' + name),
                       ('devicetree /j210-touch-v2/t8020-j210.dtb', f'devicetree /{name}/t8020-j210.dtb')]:
        require(config.splitlines().count(key) == 1, 'unexpected config')
        config = config.replace(key, value)
    require('initrd /j210-touch-v2/initrd-early' in config.splitlines(), 'unexpected initrd')
    require(not folder.exists() and not new.exists(), 'existing test left intact')
    if install:
        folder.mkdir()
        dtb = folder / original.name
        with dtb.open('xb') as out:
            out.write(tree)
        os.sync()
        require(dtb.read_bytes() == tree, 'DT readback')
        staged = folder / 'entry.tmp'
        staged.write_text(config)
        require(staged.read_text() == config and not new.exists(), 'entry staging')
        staged.rename(new)
        os.sync()
        require(new.read_text() == config, 'entry readback')
        require(all(digest(p.read_bytes()) == sha for p, sha in previous.items()), 'original changed')
        print('WiFi test entry verified, originals unchanged')
    else:
        print('WiFi test preflight passed')


if __name__ == '__main__':
    power = sys.argv[1:2] == ['--power']
    if power:
        sys.argv.pop(1)
    require(sys.argv[1:] in (['--check'], ['--install']), 'expected --check or --install')
    require(b'apple,j210' in Path('/proc/device-tree/compatible').read_bytes().split(b'\0'), 'wrong board')
    require(os.uname().release == '7.3.0-rc1-orchard-apple-16k', 'wrong kernel')
    require(os.path.ismount('/boot'), 'boot not mounted')
    tree = Path('j210-wifi-power.dtb' if power else 'j210-wifi-test.dtb').read_bytes()
    prepare(Path('/boot'), tree, sys.argv[1] == '--install', power)
