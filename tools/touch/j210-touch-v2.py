"""Prepare a separate J210 initramfs from the validated SMC entry. No reboot."""
import gzip
import hashlib
import os
from pathlib import Path
import sys

def check(value, message):
    if not value:
        raise ValueError(message)

def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def replace(blob, module):
    # newc uses 4-byte aligned members and hexadecimal ASCII sizes.
    pos = 0
    found = []
    while True:
        header = blob[pos:pos + 110]
        check(header.startswith(b'070701'), 'not newc')
        size = int(header[54:62], 16)
        length = int(header[94:102], 16)
        name = blob[pos+110:pos+110+length].rstrip(b'\0')
        start = (pos + 110 + length + 3) & ~3
        end = (start + size + 3) & ~3
        check(end <= len(blob), 'truncated')
        if name == b'TRAILER!!!':
            check(not any(blob[end:]), 'unexpected trailing archive')
            break
        if name == b'lib/apple_z2.ko':
            found.append((pos, start, end, blob[start:start+size]))
        pos = end
    (pos, start, end, old), = found
    payload = blob[:pos+54] + b'%08X' % len(module) + blob[pos+62:start]
    payload += module + bytes(-len(module) % 4) + blob[end:]
    return payload, old

def prepare(boot, module, install=False):
    entries = boot/'loader/entries'
    old = entries/'j210-smc-test.conf'
    folder = boot/'j210-touch-v2'
    entry = entries/'j210-touch-v2.conf'
    tree = boot/'j210-smc-test/t8020-j210.dtb'
    source = boot/'j210-touch-test/initrd-early'
    keep = [*entries.glob('*.conf'), boot/'loader/loader.conf', tree, source]
    before = {p: digest(p.read_bytes()) for p in keep}
    check(before[source] == 'fa5bbe3776b97f38c184a7f646788a80ff9dba78dbeff9bb41b131f93eeec449','initrd mismatch')
    check(before[tree] == 'b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a','DT mismatch')
    check(digest(module) == '71f5830a85581b689910c7b5d34d548f223510ae83ad5cceaaa6560fba073946','module mismatch')
    raw = gzip.decompress(source.read_bytes())
    changed, original = replace(raw, module)
    check(digest(original) == 'ddd5887162e86a306ef00e4625ff6584b65b3c870fc38f40e68b15c77bdf358b', 'old module')
    packed = gzip.compress(changed, compresslevel=6, mtime=0)
    check(replace(gzip.decompress(packed), original) == (raw, module), 'round trip')
    config = old.read_text()
    for key, value in [('title Debian J210 SMC test','title Debian J210 Touch v2'),
                       ('initrd /j210-touch-test/initrd-early','initrd /j210-touch-v2/initrd-early'),
                       ('devicetree /j210-smc-test/t8020-j210.dtb','devicetree /j210-touch-v2/t8020-j210.dtb')]:
        check(config.splitlines().count(key) == 1, 'entry mismatch')
        config = config.replace(key,value)
    check(not folder.exists() and not entry.exists(), 'already exists')
    print('verified initrd', digest(packed))
    if not install:
        return
    folder.mkdir()
    for path, data in [(folder/'initrd-early', packed), (folder/tree.name, tree.read_bytes()), (entry, config.encode())]:
        with path.open('xb') as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        check(path.read_bytes() == data, 'readback failed')
    check(all(digest(p.read_bytes()) == sha for p, sha in before.items()), 'old files changed')
    print('new entry verified, originals unchanged')

if __name__ == '__main__':
    check(sys.argv[1:] in [['--check'], ['--install']], 'expected --check or --install')
    check(b'j210' in Path('/proc/device-tree/compatible').read_bytes().lower(), 'wrong board')
    check(os.uname().release == '7.3.0-rc1-orchard-apple-16k', 'kernel mismatch')
    prepare(Path('/boot'), Path('apple_z2.ko').read_bytes(), sys.argv[1]=='--install')
