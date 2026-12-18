#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
base=build/touch/j210-smc-test.dtb
echo "b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a  $base"|shasum -a 256 -c -
dtc -@ -I dts -O dtb -o "$d/radio.dtbo" tools/peripherals/j210-radio-draft.dtso
fdtoverlay -i "$base" -o "$d/test" "$d/radio.dtbo"
p=/soc/pcie@610000000
for node in "$p" "$p/pci@2,0" "$p/pci@2,0/wifi@0,0" "$p/pci@2,0/bluetooth@0,1" /soc/iommu@603008000;do
 test "$(fdtget "$d/test" "$node" status)" = disabled
done
pin=$(fdtget -tu "$d/test" /soc/pinctrl@23c100000 phandle)
test "$(fdtget -tu "$d/test" "$p/pci@2,0/wifi@0,0" device-wake-gpios)" = "$pin 39 0"
test "$(fdtget -tu "$d/test" "$p/pci@2,0" reset-gpios)" = "$pin 106 1"
export SYS_ROOT="$d/sys" FW_ROOT="$d/fw"
dt=$SYS_ROOT/firmware/devicetree/base
mkdir -p "$dt$p" "$FW_ROOT"
printf 'apple,j210\000' > "$dt/compatible"
printf disabled > "$dt$p/status"
probe() { sh tools/peripherals/wifi-status.sh | tail -1; }
test "$(probe)" = blocked_pcie_disabled
echo okay > "$dt$p/status"
mkdir -p "$dt/soc/iommu@603008000"
echo disabled > "$dt/soc/iommu@603008000/status"
test "$(probe)" = blocked_dart_disabled
echo okay > "$dt/soc/iommu@603008000/status"
test "$(probe)" = no_pci_devices
mkdir -p "$SYS_ROOT/bus/pci/devices/fixture"
test "$(probe)" = no_wireless_phy
dev=$SYS_ROOT/bus/pci/devices/fixture
echo 0x14e4 > "$dev/vendor"
echo 0x028000 > "$dev/class"
echo 0x5fa0 > "$dev/device"
test "$(probe)" = no_wireless_phy
echo 0x4488 > "$dev/device"
test "$(probe)" = broadcom_unbound
mkdir -p "$dev/driver"
test "$(probe)" = no_wireless_phy
mkdir -p "$SYS_ROOT/class/ieee80211/phy0"
test "$(probe)" = no_wifi_interface
mkdir -p "$SYS_ROOT/class/net/wlan0/phy80211"
test "$(probe)" = interface_present_link_untested
echo 'PASS inert radio tree and seven diagnostic states'
