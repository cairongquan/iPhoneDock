#!/bin/sh
# Offline resource merge only. No installation or boot entry is produced.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
base=build/full/j210-gpu-dma.dtb
out=build/full/j210-usb-host-disabled.dtb
/usr/bin/python3 -B - <<'PYCODE'
from pathlib import Path
from hashlib import sha256
p=Path('build/full/j210-gpu-dma.dtb')
if sha256(p.read_bytes()).hexdigest()!='b1dd31b5895b9987287918848c047ddaacc849dad07fb25b9324ad4234b94191':
    raise SystemExit('expected pinned J210 speaker-disabled baseline')
PYCODE
/usr/bin/python3 -B tools/peripherals/j210-host-audit.py
work=$(mktemp -d build/full/host.XXXXXXXX)
trap 'rm -rf "$work"' EXIT
# Reuse the verified speaker-disabled baseline, never an arbitrary device DTB.
/usr/bin/python3 -B tools/peripherals/j210-media-lab.py
dtc -@ -I dts -O dtb -o "$work/host.dtbo" tools/peripherals/j210-usb-host-draft.dtso
fdtoverlay -i "$base" -o "$work/merged.dtb" "$work/host.dtbo"
root=/soc/bus@239000000
phy=$(fdtget "$base" /__symbols__ ausbphy0)
handle=$(fdtget "$base" "$phy" phandle)
test "$(fdtget "$base" "$root/usbdev@239100000" phys)" = "$handle 3"
dart=$(fdtget "$base" /__symbols__ dart_usb)
dart_handle=$(fdtget "$base" "$dart" phandle)
stream=1
for node in ehci@239200000 ohci@239300000; do
    test "$(fdtget "$work/merged.dtb" "$root/$node" status)" = disabled
    test "$(fdtget "$work/merged.dtb" "$root/$node" phys)" = "$handle 3"
    test "$(fdtget "$work/merged.dtb" "$root/$node" phy-names)" = usb2-phy
    test "$(fdtget "$work/merged.dtb" "$root/$node" iommus)" = "$dart_handle $stream"
    stream=$((stream+1))
done
test "$(fdtget "$work/merged.dtb" "$root/usbdev@239100000" dr_mode)" = peripheral
test "$(fdtget "$work/merged.dtb" /soc/i2c@235018000 status)" = disabled
dtc -q -s -I dtb -O dts "$base" > "$work/base.dts"
dtc -q -s -I dtb -O dts "$work/merged.dtb" > "$work/merged.dts"
/usr/bin/python3 -B - "$work" <<'PYCODE'
from pathlib import Path
import re
import sys
p=Path(sys.argv[1])
s=(p/'merged.dts').read_text()
for name in ('ehci@239200000','ohci@239300000'):
    # These draft nodes have properties only, with no nested node bodies.
    pattern=r'\n\t{3}'+name+r' \{[^{}]*\n\t{3}\};\n'
    s,count=re.subn(pattern,'',s)
    if count!=1:
        raise SystemExit('expected exactly one disabled draft node')
# dtc inserts a blank line between nodes.
normalize=lambda text:re.sub(r'\n\s*\n','\n',text)
if normalize(s)!=normalize((p/'base.dts').read_text()):
    raise SystemExit('host draft changed properties outside the two new nodes')
PYCODE
cp "$work/merged.dtb" "$out"
echo 'PASS disabled host resource merge only. No host boot artifact.'
