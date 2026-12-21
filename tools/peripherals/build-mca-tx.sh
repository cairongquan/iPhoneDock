#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
base=build/full/j210-full.dtb
out=build/full/j210-gpu-dma.dtb
echo "048c39278a75b3aba680bb4320b07ccafc5bfd2bd93dc8b813ea7ff7b4fa44a8  $base" | shasum -a 256 -c -
/usr/bin/python3 -B tools/peripherals/j210-media-lab.py
d=$(mktemp -d build/full/mca.XXXXXXXX)
trap 'rm -rf "$d"' EXIT
dtc -@ -I dts -O dtb -o "$d/tx.dtbo" tools/peripherals/j210-mca-tx.dtso
fdtoverlay -i "$base" -o "$d/out" "$d/tx.dtbo"
sio=/soc/dma-controller@236400000
mca=/soc/i2s@238400000
test "$(fdtget -tu "$d/out" "$sio" apple,dma-configs)" = '44 33 0 192 96 0 0 0'
test "$(fdtget -tu "$d/out" "$mca" dmas)" = "$(fdtget -tu "$base" "$sio" phandle) 44"
test "$(fdtget "$d/out" "$mca" dma-names)" = tx1a
test "$(fdtget "$d/out" /soc/i2c@235018000 status)" = disabled
# Removing just the new properties must reproduce the complete sorted tree.
dtc -q -s -I dtb -O dts "$base" > "$d/base.dts"
dtc -q -s -I dtb -O dts "$d/out" > "$d/new.dts"
/usr/bin/python3 - "$d" <<'PYCODE'
from pathlib import Path
import sys
from difflib import SequenceMatcher
root=Path(sys.argv[1])
a,b=[(root/n).read_text().splitlines() for n in ('base.dts','new.dts')]
added=[]
for tag,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if tag=='insert':
        added.extend(line.split(' = ')[0].strip() for line in b[k:l])
    elif tag!='equal':
        raise SystemExit('Unexpected full tree changes')
if sorted(added)!=['apple,dma-configs','dma-names','dmas']:
    raise SystemExit('Unexpected properties')
PYCODE
mv "$d/out" "$out"
shasum -a 256 "$out"
