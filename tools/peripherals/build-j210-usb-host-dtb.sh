#!/bin/sh
# Dedicated J210 USB Host test DTB. Overlay the daily gpu-dma tree.
# Do not install, launch or replace the daily DTB here.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
test "$(dtc -v)" = "Version: DTC 1.7.2"

base=build/full/j210-gpu-dma.dtb
out=build/277/j210-usb-host-dtb.dtb
/usr/bin/python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
p = Path('build/full/j210-gpu-dma.dtb')
if sha256(p.read_bytes()).hexdigest() != 'b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191':
    raise SystemExit('expected daily gpu-dma DTB')
if Path('build/274/test/t8020-j210.dtb').is_file():
    raw = Path('build/274/test/t8020-j210.dtb').read_bytes()
    if sha256(raw).hexdigest() != '14f2f2ab9c2ef2543d3e587a6ca04aaf5941dfbb8bf6d1c83702b17c41adf6e8':
        raise SystemExit('round 274 test DTB hash changed')
PY

mkdir -p build/277
work=$(mktemp -d build/277/host.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
dtc -@ -I dts -O dtb -o "$work/host.dtbo" tools/peripherals/j210-usb-host-dtb.dtso
fdtoverlay -i "$base" -o "$work/out.dtb" "$work/host.dtbo"
fdtoverlay -i "$base" -o "$work/rebuild.dtb" "$work/host.dtbo"
cmp "$work/out.dtb" "$work/rebuild.dtb"

root=/soc/bus@239000000
usbdev=$(fdtget "$base" /__symbols__ usbdev)
test "$usbdev" = /soc/bus@239000000/usbdev@239100000
test "$(fdtget -t s "$base" "$usbdev" dr_mode)" = peripheral
test "$(fdtget -d missing -t s "$base" "$usbdev" status)" = missing
test "$(fdtget -l "$base" "$root")" = "$(printf '%s\n' phy@239000060 usbdev@239100000)"
test "$(fdtget -t s "$base" /soc/pcie@610000000 status)" = okay
test "$(fdtget -t s "$base" /soc/i2c@235018000 status)" = disabled
test "$(fdtget -t s "$base" /soc/i2c@23501c000 status)" = disabled
test "$(fdtget -t s "$work/out.dtb" "$usbdev" status)" = disabled
test "$(fdtget -t s "$work/out.dtb" "$usbdev" dr_mode)" = peripheral
test "$(fdtget -t s "$work/out.dtb" /soc/pcie@610000000 status)" = okay
test "$(fdtget -t s "$work/out.dtb" /soc/i2c@235018000 status)" = disabled
test "$(fdtget -t s "$work/out.dtb" /soc/i2c@23501c000 status)" = disabled
test "$(fdtget -l "$work/out.dtb" /soc/i2c@23501c000 2>/dev/null || true)" = ""
phy=$(fdtget "$work/out.dtb" /__symbols__ ausbphy0)
dart=$(fdtget "$work/out.dtb" /__symbols__ dart_usb)
pd=$(fdtget "$work/out.dtb" /__symbols__ ps_usb2host0)
phy_h=$(fdtget "$work/out.dtb" "$phy" phandle)
dart_h=$(fdtget "$work/out.dtb" "$dart" phandle)
pd_h=$(fdtget "$work/out.dtb" "$pd" phandle)
test "$(fdtget "$work/out.dtb" /__symbols__ usb_ehci)" = "$root/ehci@239200000"
test "$(fdtget "$work/out.dtb" /__symbols__ usb_ohci)" = "$root/ohci@239300000"
test "$(fdtget -t s "$work/out.dtb" "$root/ehci@239200000" compatible)" = "apple,t8020-ehci generic-ehci"
test "$(fdtget -t s "$work/out.dtb" "$root/ohci@239300000" compatible)" = "apple,t8020-ohci generic-ohci"
test "$(fdtget -t s "$work/out.dtb" "$root/ehci@239200000" status)" = okay
test "$(fdtget -t s "$work/out.dtb" "$root/ohci@239300000" status)" = okay
test "$(fdtget -t s "$work/out.dtb" "$root/ehci@239200000" phy-names)" = usb2-phy
test "$(fdtget -t s "$work/out.dtb" "$root/ohci@239300000" phy-names)" = usb2-phy
test "$(fdtget -t u "$work/out.dtb" "$root/ehci@239200000" phys)" = "$phy_h 3"
test "$(fdtget -t u "$work/out.dtb" "$root/ohci@239300000" phys)" = "$phy_h 3"
test "$(fdtget -t u "$work/out.dtb" "$root/ehci@239200000" iommus)" = "$dart_h 1"
test "$(fdtget -t u "$work/out.dtb" "$root/ohci@239300000" iommus)" = "$dart_h 2"
test "$(fdtget -t u "$work/out.dtb" "$root/ehci@239200000" power-domains)" = "$pd_h"
test "$(fdtget -t u "$work/out.dtb" "$root/ohci@239300000" power-domains)" = "$pd_h"
test "$(fdtget -t u "$work/out.dtb" "$root/ehci@239200000" interrupts)" = "0 446 4"
test "$(fdtget -t u "$work/out.dtb" "$root/ohci@239300000" interrupts)" = "0 447 4"
if fdtget "$work/out.dtb" "$root/ehci@239200000" clocks >/dev/null 2>&1; then
    echo 'EHCI clocks must stay absent' >&2
    exit 1
fi
if fdtget "$work/out.dtb" "$root/ohci@239300000" clocks >/dev/null 2>&1; then
    echo 'OHCI clocks must stay absent' >&2
    exit 1
fi

dtc -q -s -I dtb -O dts "$base" > "$work/base.dts"
dtc -q -s -I dtb -O dts "$work/out.dtb" > "$work/out.dts"
/usr/bin/python3 -B - "$work" <<'PY'
from pathlib import Path
import re
import sys
work = Path(sys.argv[1])
text = (work / 'out.dts').read_text()
for name in ('ehci@239200000', 'ohci@239300000'):
    pattern = r'\n\t+'+re.escape(name)+r' \{[^{}]*\n\t+\};\n'
    text, count = re.subn(pattern, '\n', text)
    if count != 1:
        raise SystemExit('expected exactly one '+name)
text, count = re.subn(
    r'(usbdev@239100000 \{[^{}]*?)\n\t+status = "disabled";',
    r'\1',
    text,
    count=1,
)
if count != 1:
    raise SystemExit('expected usbdev disabled status')
# Overlay labels add symbol lines; daily tree must otherwise stay intact.
def drop_symbols(src):
    return re.sub(r'\n\t+usb_(?:ehci|ohci) = "[^"]+";', '', src)
normalize = lambda s: re.sub(r'\n\s*\n', '\n', s)
if normalize(drop_symbols(text)) != normalize((work / 'base.dts').read_text()):
    raise SystemExit('dedicated DTB changed properties outside USB host nodes and usbdev status')
PY

cp "$work/out.dtb" "$out"
/usr/bin/python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
p = Path('build/277/j210-usb-host-dtb.dtb')
print('base_sha256 b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191')
print('test_sha256', sha256(p.read_bytes()).hexdigest())
print('test_bytes', p.stat().st_size)
print('PASS dedicated USB Host DTB from daily gpu-dma tree. Not installed, not bootable by current entries.')
PY
