#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
/usr/bin/python3 tools/peripherals/j210-board.py |grep -F '"reg_on_smc_gpio": 19'
sh tools/peripherals/build-wifi-test.sh
base=build/touch/j210-wifi-test.dtb
echo "9cb124f8ff0ded4ed080e2528b6b0d9db14e4f05d5da55c2e5c4a1ecbbc010e3  $base"|shasum -a 256 -c -
d=$(mktemp -d build/touch/power.XXXXXXXX)
trap 'rm -rf "$d"' EXIT
dtc -@ -I dts -O dtb -o "$d/change" tools/peripherals/j210-wifi-power.dtso
fdtoverlay -i "$base" -o "$d/test" "$d/change"
wifi=/soc/pcie@610000000/pci@2,0/wifi@0,0
v=/regulator-wlan-vdd
get(){ fdtget -tu "$d/test" "$@"; }
test "$(get "$v" gpio)" = "$(get /soc/smc@23e400000/gpio phandle) 19 0"
test "$(get "$wifi" vdd-supply)" = "$(get "$v" phandle)"
test "$(fdtget "$d/test" "$wifi" compatible)" = pci14e4,4488
test "$(fdtget "$d/test" "$wifi" brcm,board-type)" = apple,meekoa
fdtget "$d/test" "$v" enable-active-high >/dev/null
mv "$d/test" build/touch/j210-wifi-power.dtb
shasum -a 256 build/touch/j210-wifi-power.dtb
