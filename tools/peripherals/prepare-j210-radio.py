"""Verify extracted Apple 21H16 files. Stage naming candidates only, never deploy."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
base = here.parents[1] / 'build/tablet'
manifest = json.loads((here / 'meekoa.json').read_text())
if len(manifest) != 9:
    raise SystemExit('Expected 5 WLAN and 4 Bluetooth files')
target = base / 'radio-candidates'
with TemporaryDirectory(dir=base) as tmp:
    for src, (dest, digest) in manifest.items():
        if Path(src).name != src or Path(dest).name != dest or 'meekoa' not in dest:
            raise SystemExit('Invalid member name')
        content = (base / 'radio' / src).read_bytes()
        if hashlib.sha256(content).hexdigest() != digest:
            raise SystemExit('Unexpected input: ' + src)
        with (Path(tmp) / dest).open('xb') as f:
            f.write(content)
    if target.exists():
        if target.is_symlink() or set(p.name for p in target.iterdir()) != {v[0] for v in manifest.values()}:
            raise SystemExit('Unexpected staging directory')
        for dest, digest in manifest.values():
            if hashlib.sha256((target / dest).read_bytes()).hexdigest() != digest:
                raise SystemExit('Staged member differs: ' + dest)
    else:
        Path(tmp).rename(target)
print('9 MeekoA candidates checked locally. No hardware access.')
