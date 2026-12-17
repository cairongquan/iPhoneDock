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
if [ "$wlan" -gt 0 ]; then echo interface_present_link_untested
elif [ "$pcie" = disabled ]; then echo blocked_pcie_disabled
elif [ "$pci" -eq 0 ]; then echo no_pci_devices
elif [ "$phy" -eq 0 ]; then echo no_wireless_phy
else echo no_wifi_interface; fi
