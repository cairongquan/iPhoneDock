#!/bin/sh
# Cached Debian lab, isolated writable APFS clone per run.
set -eu
export LC_ALL=C
cd "$(dirname "$0")/../../.."
root=$PWD
cache=$root/build/v034/exchange
work=$(mktemp -d "$root/build/dual.XXXXXXXX")
echo "$work"
mkdir "$work/exchange"
cp tools/touch/contacts.py tools/touch/test_contacts.py tools/desktop/dual/test.sh tools/touch/j210-touch.conf "$work/exchange/"
tar -xOf build/v031/exchange/modules.tar out/drivers/input/touchscreen/apple_z2.ko >"$work/exchange/apple_z2.ko"
test -s "$work/exchange/apple_z2.ko"
cd "$work"
clang -fobjc-arc -framework Foundation -framework Virtualization "$root/tools/arm64-lab/launch.m" -o launcher
codesign -f -s - --entitlements "$root/build/v031/local.plist" launcher
cp -c "$cache/root.img" trial.img
cp "$cache/vmlinuz" Image
cp "$cache/initrd" initrd
/usr/bin/python3 - <<'PY'
import subprocess
with open('console.log','wb') as out:
    subprocess.run(['./launcher','desktop'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,timeout=160,check=True)
PY
grep 'DUAL_' console.log
grep -q DUAL_COMPLETE console.log
for screen in tablet monitor; do
    node "$root/tools/desktop/screenshot.mjs" "exchange/$screen.xwd" "$screen.png"
done
