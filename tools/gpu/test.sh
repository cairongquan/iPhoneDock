#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
src="${ORCHARD_DATA_SRC:-$HOME/Library/Caches/orchard/data/current}"
test -f "$src/devices/j210/boot.json"
cp "$src/devices/j210/boot.json" "$d/boot.json"
/usr/bin/python3 tools/gpu/patch_boot.py "$d/boot.json" -o "$d/out.json"
/usr/bin/python3 tools/gpu/patch_boot.py "$d/out.json" --check
# idempotent
/usr/bin/python3 tools/gpu/patch_boot.py "$d/out.json" -o "$d/out2.json"
cmp "$d/out.json" "$d/out2.json"
# refuse wrong digest
/usr/bin/python3 - <<'PY' "$d"
import json, pathlib, subprocess, sys
bad = json.loads(pathlib.Path('tools/gpu/gfx-fragment.json').read_text())
bad['sha256'] = '0' * 64
path = pathlib.Path(sys.argv[1]) / 'bad-gfx.json'
path.write_text(json.dumps(bad))
r = subprocess.run(['/usr/bin/python3','tools/gpu/patch_boot.py', sys.argv[1]+'/boot.json', '--gfx', str(path), '-o', sys.argv[1]+'/x.json'], capture_output=True, text=True)
assert r.returncode != 0, r.stdout
print('refuse bad digest')
PY
# prepare-data dry path into temp
ORCHARD_DATA_SRC="$src" sh tools/gpu/prepare-data.sh "$d/data" >/dev/null
test -f "$d/data/devices/j210/boot.json"
/usr/bin/python3 - <<'PY' "$d/data/devices/j210/boot.json"
import json,sys
d=json.load(open(sys.argv[1]))
assert d['firmware'][0]['loaded_by_iboot']==['SIO','GFX']
assert d['firmware'][0]['inputs']['GFX']['sha256'].startswith('91e17c9165ac')
print('prepared data OK')
PY
test -f tools/gpu/harden-agx-desktop.sh
test -f tools/gpu/restore-xfce-desktop.sh
test -f tools/gpu/install-desktop.sh
grep -q restore-xfce-desktop.sh tools/gpu/install-desktop.sh
grep -q install-desktop.sh tools/launch/dispatch
grep -q XFCE tools/launch/dispatch
echo 'PASS gpu boot.json patch, prepare-data and desktop scripts'
