#!/bin/sh
# Offline comparison only. Run from repository root on the lab Mac.
set -eu
export LC_ALL=C
echo '44aaed831d255a343601b2dfba6e266fbd9c62394fa649c4c3a60ea67d14d081  tools/arm64-lab/guest.sh' | shasum -a 256 -c -

root=$PWD
old=$root/build/v031
run=$root/build/j210-protocol
work=$(mktemp -d "$run/vm.XXXXXXXX")
echo "$work"
mkdir -p "$work/exchange/lab" "$work/boot"
cp -c "$old/launcher" "$old/Image" "$old/alpine.iso" "$work/"
cp -c "$old/boot/initramfs-virt" "$work/boot/"
cp -cR "$old/exchange/apks" "$old/exchange/source.tar" "$old/exchange/source.sha256" "$work/exchange/"
cp tools/buttons/j210_keys.c "$run/config" "$work/exchange/"
sed -n '1,19p;39,52p' tools/arm64-lab/guest.sh > "$work/exchange/lab/guest.sh"
cat >>"$work/exchange/lab/guest.sh" <<'GUEST'
cp /mnt/config out/.config
mkdir /scratch/buttons
cp /mnt/j210_keys.c /scratch/buttons/
echo "obj-m := j210_keys.o" >/scratch/buttons/Makefile
kbuild(){ make -C src O=/scratch/out LOCALVERSION=-orchard-apple-16k -j4 "$@"; }
kbuild olddefconfig
diff -U0 /mnt/config out/.config > /mnt/config.diff || true
kbuild modules_prepare
kbuild M=/scratch/buttons KBUILD_MODPOST_WARN=1 modules
llvm-strip --strip-debug -o /mnt/j210_keys.ko /scratch/buttons/j210_keys.ko
llvm-nm -u /mnt/j210_keys.ko > /mnt/undefined
modinfo -F vermagic /mnt/j210_keys.ko
sha256sum /mnt/j210_keys.ko
GUEST
cd "$work"
PYTHONPATH="$root/tools/arm64-lab" /usr/bin/python3 -B -c 'import run; run.guest("check")'
cat exchange/undefined
