#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
base=build/touch/j210-smc-test.dtb
echo "b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a  $base"|shasum -a 256 -c -
d=$(mktemp -d build/touch/wi-fi.XXXXXXXX)
trap 'rm -rf "$d"' EXIT
dtc -@ -I dts -O dtb -o "$d/change" tools/peripherals/j210-wifi-test.dtso
fdtoverlay -i "$base" -o "$d/test" "$d/change"
p=/soc/pcie@610000000
port=$p/pci@2,0
dart=/soc/iommu@603008000
pin=/soc/pinctrl@23c100000
get(){ fdtget -tu "$d/test" "$@"; }
for node in "$p" "$dart";do
    test "$(fdtget "$base" "$node" status)" = disabled
    test "$(fdtget "$d/test" "$node" status)" = okay
done
test "$(get "$p" iommu-map)" = "256 $(get "$dart" phandle) 0 1"
test "$(get "$p" iommu-map-mask)" = 65280
test "$(get "$p" pinctrl-0)" = "$(get "$pin/j210-wifi-clkreq-pins" phandle)"
test "$(get "$pin/j210-wifi-clkreq-pins" pinmux)" = 65637
test "$(get "$port" reset-gpios)" = "$(get "$pin" phandle) 106 1"
test "$(get "$port/wifi@0,0" device-wake-gpios)" = "$(get "$pin" phandle) 39 0"
test "$(get "$port/wifi@0,0" reg)" = "65536 0 0 0 0"
test "$(get "$port/bluetooth@0,1" reg)" = "65792 0 0 0 0"
irq=$(get "$port" phandle)
test "$(get "$port" interrupt-map)" = "0 0 0 1 $irq 0 0 0 0 0 0 0 2 $irq 0 0 0 1 0 0 0 3 $irq 0 0 0 2 0 0 0 4 $irq 0 0 0 3"
if fdtget "$d/test" "$port/wifi@0,0" vdd-supply 2>/dev/null; then exit 1; fi
mv "$d/test" build/touch/j210-wifi-test.dtb
shasum -a 256 build/touch/j210-wifi-test.dtb
