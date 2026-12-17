#!/bin/sh
# Offline comparison only. Run from repository root on the lab Mac.
set -eu
export LC_ALL=C
echo '44aaed831d255a343601b2dfba6e266fbd9c62394fa649c4c3a60ea67d14d081  tools/arm64-lab/guest.sh' | shasum -a 256 -c -
/usr/bin/python3 tools/touch/lab/test-j210-9d.py
root=$PWD
old=$root/build/v031
run=$root/build/j210-protocol
work=$(mktemp -d "$run/vm.XXXXXXXX")
echo "$work"
mkdir -p "$work/exchange/lab" "$work/boot"
cp -c "$old/launcher" "$old/Image" "$old/alpine.iso" "$work/"
cp -c "$old/boot/initramfs-virt" "$work/boot/"
cp -cR "$old/exchange/apks" "$old/exchange/source.tar" "$old/exchange/source.sha256" "$work/exchange/"
cp "$run"/apple_z2.c "$run"/apple_z2*.h "$run"/candidate.c "$run/config" "$run/original.ko" "$work/exchange/"
sed -n '1,19p;39,52p' tools/arm64-lab/guest.sh > "$work/exchange/lab/guest.sh"
cat >>"$work/exchange/lab/guest.sh" <<'GUEST'
cp /mnt/config out/.config
cp /mnt/apple_z2*.h src/drivers/input/touchscreen/
kbuild(){ make -C src O=/scratch/out LOCALVERSION=-orchard-apple-16k -j4 "$@"; }
kbuild olddefconfig
diff -U0 /mnt/config out/.config > /mnt/config.diff || true
kbuild modules_prepare
for name in apple_z2 candidate;do
 cp /mnt/$name.c src/drivers/input/touchscreen/apple_z2.c
 kbuild KBUILD_MODPOST_WARN=1 drivers/input/touchscreen/apple_z2.ko
 llvm-strip --strip-debug -o /mnt/$name.ko out/drivers/input/touchscreen/apple_z2.ko
done
for name in original apple_z2 candidate;do
 llvm-objcopy --dump-section .text=/mnt/$name.text /mnt/$name.ko /tmp/temp.ko
 llvm-nm -u /mnt/$name.ko > /mnt/$name.undefined
 llvm-readelf -SW /mnt/$name.ko >/mnt/$name.sections
 modinfo -F vermagic /mnt/$name.ko
done
sha256sum /mnt/*.text
GUEST
cd "$work"
PYTHONPATH="$root/tools/arm64-lab" /usr/bin/python3 -B -c 'import run; run.guest("check")'
cd exchange
cmp original.text apple_z2.text
cmp original.undefined apple_z2.undefined
diff -u original.undefined candidate.undefined || [ "$?" = 1 ]
echo 'Comparison only. Review config.diff and verify kernel exports before device use.'
