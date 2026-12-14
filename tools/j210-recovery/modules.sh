#!/bin/sh
# Produce a dependency diagnostic from existing module files, never load them.
set -eu
cd /mnt
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/lib/modules/7.3.0-rc1-orchard-apple-16k/kernel"
tar xf modules.tar -C "$work"
cp -R "$work/out/"* "$work/lib/modules/7.3.0-rc1-orchard-apple-16k/kernel/"
depmod -b "$work" 7.3.0-rc1-orchard-apple-16k >module-depmod.log 2>&1
cp "$work/lib/modules/7.3.0-rc1-orchard-apple-16k/modules.dep" module-dependencies.txt
for module in nvme-apple agx apple_z2 brcmfmac hci_bcm4377; do
  modprobe -d "$work" -S 7.3.0-rc1-orchard-apple-16k --show-depends "$module"
done >module-probe-plan.txt
test "$(find "$work/lib/modules" -name '*.ko' |wc -l)" -eq 150
echo MODULE_INDEX_DIAGNOSTIC_OK
