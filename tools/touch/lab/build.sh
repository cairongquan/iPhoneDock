#!/bin/sh
# macOS host, cached v031 Alpine lab only. No network or device.
set -eu
export LC_ALL=C
cd "$(dirname "$0")/../../.."
root=$PWD
old=$root/build/v031
run=$root/build/v035
mkdir -p "$run"
echo "3f7795788a098a23b300c0f63e7ee64adaf7cb5e784418e8e8658632e85b6566  $old/exchange/source.tar" | sha256sum -c -
tar xf "$old/exchange/source.tar" -C "$run" drivers/mfd/macsmc.c drivers/input/touchscreen/apple_z2.c
/usr/bin/python3 tools/touch/candidates.py
work=$(mktemp -d "$run/vm.XXXXXXXX")
echo "$work"
mkdir -p "$work/exchange/lab" "$work/boot"
cp -c "$old/launcher" "$old/Image" "$old/alpine.iso" "$work/"
cp -c "$old/boot/initramfs-virt" "$work/boot/"
cp -cR "$old/exchange/apks" "$old/exchange/source.tar" "$old/exchange/source.sha256" "$work/exchange/"
cp "$run"/lab/*.patch "$work/exchange/"
# Reuse cache installation and temporary scratch volume setup only.
echo "44aaed831d255a343601b2dfba6e266fbd9c62394fa649c4c3a60ea67d14d081  tools/arm64-lab/guest.sh" | sha256sum -c -
sed -n '1,19p;39,53p' tools/arm64-lab/guest.sh > "$work/exchange/lab/guest.sh"
cat >> "$work/exchange/lab/guest.sh" <<'GUEST'
for p in /mnt/*.patch; do git -C src apply --check "$p"; git -C src apply "$p"; done
make -C src O=/scratch/out -j4 drivers/mfd/macsmc.o drivers/input/touchscreen/apple_z2.o
for obj in out/drivers/mfd/macsmc.o out/drivers/input/touchscreen/apple_z2.o; do
    llvm-readelf -h "$obj" | grep AArch64
    cp "$obj" /mnt
done
strings /mnt/apple_z2.o | grep j210-touchscreen
strings /mnt/macsmc.o | grep 'phase=send'
GUEST
cd "$work"
PYTHONPATH="$root/tools/arm64-lab" /usr/bin/python3 -B -c 'import run; run.guest("check")'
