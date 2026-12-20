#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
base=build/touch/j210-wifi-power.dtb
echo "8d9fff09b603d246d3ae3eef21efd5a92b002c0d9cf48df708d46c1c7d4d8646  $base" | shasum -a 256 -c -
mkdir -p build/full
dtc -@ -I dts -O dtb -o build/full/bt.dtbo tools/peripherals/j210-full.dtso
out=build/full/j210-full.dtb
fdtoverlay -i "$base" -o "$out" build/full/bt.dtbo
bt=/soc/pcie@610000000/pci@2,0/bluetooth@0,1
test "$(fdtget "$out" /aliases bluetooth0)" = "$bt"
test "$(fdtget "$out" "$bt" compatible)" = pci14e4,5fa0
test "$(fdtget "$out" "$bt" brcm,board-type)" = apple,meekoa
test "$(fdtget -tx "$out" "$bt" reg)" = '10100 0 0 0 0'
for node in /soc/gpu@206400000 /soc/mbox@206408000; do
    test "$(fdtget "$out" "$node" status)" = disabled
done
shasum -a 256 "$out"
