#!/bin/bash
# Disposable APFS clone of the existing v0.3.4 VM, no network or physical device.
set -eu
export LC_ALL=C
mkdir -p build/perf
work=$(mktemp -d "$PWD/build/perf/vm.XXXXXXXX")
echo "$work"
mkdir "$work/exchange"
cp tools/perf/{scene,bench}.py "$work/exchange"
cp -c build/v034/exchange/root.img "$work/trial.img"
trap 'rm -f "$work/trial.img"' EXIT
cp build/v034/exchange/vmlinuz "$work/Image"
cp build/v034/exchange/initrd "$work/initrd"
clang -fobjc-arc -framework Foundation -framework Virtualization tools/arm64-lab/launch.m -o "$work/launcher"
codesign -f -s - --entitlements build/v031/local.plist "$work/launcher"
cd "$work"
cat > exchange/test.sh <<'GUEST'
set -eu
test "$(uname -m)" = aarch64
test "$(ls /sys/class/net)" = lo
test -z "$(find /dev/dri -name 'renderD*' 2>/dev/null || true)"
install -d -o desktop -g desktop -m 700 /run/lab
cp /mnt/*.py /run/lab/
runuser -u desktop -- env XDG_RUNTIME_DIR=/run/lab LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless \
 timeout 45 python3 /run/lab/bench.py --lab --cpu --gpu --seconds 2 --size 640x360 >/mnt/results.json
runuser -u desktop -- env XDG_RUNTIME_DIR=/run/lab timeout 15 python3 /run/lab/scene.py --software --clear-sync >/mnt/sync.json
runuser -u desktop -- env XDG_RUNTIME_DIR=/run/lab timeout 15 python3 /run/lab/scene.py --software --draw-sync >/mnt/draw.json
runuser -u desktop -- env XDG_RUNTIME_DIR=/run/lab timeout 15 python3 /run/lab/scene.py --software --vbo --draw-sync >/mnt/vbo.json
if runuser -u desktop -- python3 /run/lab/scene.py --clear-sync 2>/mnt/reject.txt; then exit 1; fi
grep -q no_agx_render_node /mnt/reject.txt
echo PERF_LAB_DONE
sync
GUEST
/usr/bin/python3 - <<'PY'
import subprocess,json
with open('console.log','wb') as out:
    subprocess.run(['./launcher','desktop'],stdout=out,stderr=subprocess.STDOUT,timeout=120,check=True)
assert 'PERF_LAB_DONE' in open('console.log').read()
r = json.load(open('exchange/results.json'))
assert r['environment']=='lab' and not r['inventory']['render']
draw = json.load(open('exchange/draw.json'))
vbo = json.load(open('exchange/vbo.json'))
assert draw['vertex_source']=='client' and vbo['vertex_source']=='vbo'
assert vbo['operation']=='draw' and not vbo['gl_error'] and not vbo['readback_attempted']
assert vbo['sync_ms'] >= vbo['finish_ms'] and vbo['pixel_test'] is None
assert draw['operation']=='draw' and not draw['gl_error'] and not draw['readback_attempted']
assert draw['samples']=={} and draw['pixel_test'] is None
s = json.load(open('exchange/sync.json'))
assert s['operation']=='clear'
assert not s['gl_error'] and not s['readback_attempted'] and s['pixel_test'] is None
assert s['samples'] == {} and s['target'] == 'texture_fbo' and s['finish_ms'] >= 0
t=r['tests']
assert t['single']['sha256_mib_s']>0 and t['multi']['workers']==2
for mode in ('egl_software','egl'):
    assert set(t[mode]['read_ms']) == {'clear','low','high'}
    assert t[mode]['pixel_test'] and t[mode]['path']=='software'
print(t)
PY
