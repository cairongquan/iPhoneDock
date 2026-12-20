#!/bin/sh
# macOS, disposable offline ARM64 guest. No deployment.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
root=$PWD
old=$root/build/v031
mkdir -p build/perf
work=$(mktemp -d "$root/build/perf/agx.XXXXXXXX")
echo "$work"
mkdir -p "$work/exchange/lab" "$work/boot"
cp -c "$old/launcher" "$old/Image" "$old/alpine.iso" "$work/"
cp -c "$old/boot/initramfs-virt" "$work/boot/"
cp -cR "$old/exchange/apks" "$old/exchange/source.tar" "$work/exchange/"
echo '3f7795788a098a23b300c0f63e7ee64adaf7cb5e784418e8e8658632e85b6566  source.tar' > "$work/exchange/source.sha256"
cp build/j210-protocol/config "$work/exchange/"
echo "858af47f02af0b2bdc62f30773a135baa0f9b5f89893607d9c0cf05a16151944  $work/exchange/config" | shasum -a 256 -c -
# Overlay only the three changed AGX compilation inputs from 189dc4e4c75b.
(cd build/agx-1220 && shasum -a 256 -c - <<'HASH'
394e277e5de6ffadd9cf2eaf365a6ef4523e39721d4764d5bbf750c697396a26  agx.h
cde32017f884470674e32bc154724ab4b4c94f46a4e250130ddef5f97090b04a  agx_drv.c
0b3fc5d516b3f68189fdc98427e167b169b355903c2ab38f5fb445f06eb76cbe  agx_fw.c
HASH
)
cp build/agx-1220/agx.h build/agx-1220/agx_drv.c build/agx-1220/agx_fw.c "$work/exchange/"
cp tools/perf/agx-diag.py "$work/exchange/"
sed -n '1,19p;39,52p' tools/arm64-lab/guest.sh > "$work/exchange/lab/guest.sh"
cat >>"$work/exchange/lab/guest.sh" <<'GUEST'
cp /mnt/config out/.config
kbuild(){ make -C src O=/scratch/out LOCALVERSION=-orchard-apple-16k -j4 "$@"; }
kbuild olddefconfig
diff -U0 /mnt/config out/.config > /mnt/config.diff || true
kbuild modules_prepare
dir=drivers/gpu/drm/agx
cp /mnt/agx.h /mnt/agx_drv.c /mnt/agx_fw.c src/$dir/
python3 /mnt/agx-diag.py src/$dir/agx_drv.c /scratch/diag.c
for name in baseline diag; do
    if [ "$name" = diag ]; then cp /scratch/diag.c src/$dir/agx_drv.c; fi
    kbuild KBUILD_MODPOST_WARN=1 "$dir/agx.ko"
    llvm-strip --strip-debug -o "/mnt/$name.ko" "out/$dir/agx.ko"
    llvm-nm -u "/mnt/$name.ko" | sort > "/mnt/$name.undefined"
    modinfo -F vermagic "/mnt/$name.ko"
done
strings /mnt/diag.ko | grep 'j210-agx'
sha256sum /mnt/*.ko
GUEST
cd "$work"
PYTHONPATH="$root/tools/arm64-lab" /usr/bin/python3 -B -c 'import run; run.guest("check")'
