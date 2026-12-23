#!/bin/sh
# Delayed USB host DTB for the client-select kernel. Overlay daily gpu-dma.
# Do not install, launch or replace the daily DTB here.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
test "$(dtc -v)" = "Version: DTC 1.7.2"

base=build/full/j210-gpu-dma.dtb
out=build/288/j210-usb-client.dtb
/usr/bin/python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
p = Path('build/full/j210-gpu-dma.dtb')
if sha256(p.read_bytes()).hexdigest() != 'b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191':
    raise SystemExit('expected daily gpu-dma DTB')
PY

mkdir -p build/288
work=$(mktemp -d build/288/client.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
dtc -@ -I dts -O dtb -o "$work/off.dtbo" tools/peripherals/j210-usbdev-off.dtso
fdtoverlay -i "$base" -o "$work/out.dtb" "$work/off.dtbo"
fdtoverlay -i "$base" -o "$work/rebuild.dtb" "$work/off.dtbo"
cmp "$work/out.dtb" "$work/rebuild.dtb"

root=/soc/bus@239000000
usbdev=$(fdtget "$base" /__symbols__ usbdev)
test "$usbdev" = /soc/bus@239000000/usbdev@239100000
test "$(fdtget -t s "$work/out.dtb" "$usbdev" status)" = disabled
test "$(fdtget -t s "$work/out.dtb" /soc/pcie@610000000 status)" = okay
test "$(fdtget -t s "$work/out.dtb" /soc/i2c@23501c000 status)" = disabled
test "$(fdtget -l "$work/out.dtb" "$root")" = "$(printf '%s\n' phy@239000060 usbdev@239100000)"
if fdtget "$work/out.dtb" "$root/ehci@239200000" status >/dev/null 2>&1; then
    echo 'EHCI must stay unpublished' >&2
    exit 1
fi
if fdtget "$work/out.dtb" "$root/ohci@239300000" status >/dev/null 2>&1; then
    echo 'OHCI must stay unpublished' >&2
    exit 1
fi

cp "$work/out.dtb" "$out"
/usr/bin/python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
p = Path('build/288/j210-usb-client.dtb')
digest = sha256(p.read_bytes()).hexdigest()
if digest != '58d13155768c81e3bc1c1de40675535dfc02b49bcda3faa76541a41a71974a4d':
    raise SystemExit('usb-client DTB hash changed')
print('base_sha256 b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191')
print('test_sha256', digest)
print('test_bytes', p.stat().st_size)
print('PASS delayed USB host DTB. usbdev disabled, EHCI/OHCI unpublished.')
PY
