#!/bin/sh
# No network requests, identifiers, module loads or radio writes.
set -eu
root=${SYS_ROOT:-/sys}
dt=$root/firmware/devicetree/base
tr '\000' '\n' <"$dt/compatible" | grep -qx 'apple,j210' || exit 2
status() {
 if [ -e "$1/status" ]; then tr -d '\000' < "$1/status"
 elif [ -d "$1" ]; then echo implicit-okay
 else echo absent; fi
}
count() {
 n=0
 for d in "$@"; do if [ -d "$d" ]; then n=$((n+1)); fi; done
 echo "$n"
}
pcie=$(status "$dt/soc/pcie@610000000")
dart=$(status "$dt/soc/iommu@603008000")
phy=$(count "$root"/class/ieee80211/phy*)
pci=$(count "$root"/bus/pci/devices/*)
wlan=$(count "$root"/class/net/*/phy80211)
fw=$(find "${FW_ROOT:-/lib/firmware}" -name '*4377*' -type f | wc -l)
printf 'pcie=%s dart2=%s pci_devices=%s firmware_files_4377=%s phy=%s wifi_interfaces=%s\n' "$pcie" "$dart" "$pci" "$fw" "$phy" "$wlan"
# Count PCI class 0280 endpoints separately from root ports and USB adapters.
broadcom=0
bound=0
for dev in "$root"/bus/pci/devices/*; do
 [ -r "$dev/vendor" ] && [ -r "$dev/class" ] || continue
 [ "$(cat "$dev/vendor")" = 0x14e4 ] || continue
 # The Bluetooth sibling 5fa0 also reports class 028000.
 [ -r "$dev/device" ] && [ "$(cat "$dev/device")" = 0x4488 ] || continue
 case $(cat "$dev/class") in
  0x0280??)
   broadcom=$((broadcom + 1))
   if [ -d "$dev/driver" ]; then bound=$((bound + 1)); fi ;;
 esac
done
echo "broadcom_network=$broadcom bound=$bound"
if [ "$broadcom" -gt 0 ] && [ "$bound" -eq 0 ]; then echo broadcom_unbound
elif [ "$wlan" -gt 0 ]; then echo interface_present_link_untested
elif [ "$pcie" = disabled ]; then echo blocked_pcie_disabled
elif [ "$dart" = disabled ]; then echo blocked_dart_disabled
elif [ "$pci" -eq 0 ]; then echo no_pci_devices
elif [ "$phy" -eq 0 ]; then echo no_wireless_phy
else echo no_wifi_interface; fi
