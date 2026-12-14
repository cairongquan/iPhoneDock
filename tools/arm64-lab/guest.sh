#!/bin/sh
# The launcher runs this in a disposable Alpine VM only.
set -eu
[ "$(uname -sm)" = "Linux aarch64" ]
[ -e /mnt/lab/guest.sh ] && grep -q " /mnt virtiofs " /proc/mounts || exit 2
cd /mnt
printf 'https://dl-cdn.alpinelinux.org/alpine/v3.22/%s\n' main community > /etc/apk/repositories
case "$1" in
  prepare) ip link set eth0 up; udhcpc -q -i eth0; mkdir -p /mnt/apks; apk --cache-dir /mnt/apks update; opts='' ;;
  check|kernel|candidate) opts='--no-network --cache-max-age 999999' ;;
  *) exit 2 ;;
esac
apk --cache-dir /mnt/apks $opts --no-progress add build-base bison flex bc perl python3 openssl-dev \
  elfutils-dev linux-headers xz zstd clang19 llvm19 lld19 bash cpio gzip dtc busybox-static dropbear \
  openssh-client-default e2fsprogs kmod rsync git diffutils findutils coreutils gawk
export PATH=/usr/lib/llvm19/bin:$PATH
clang --version | head -1
ld.lld --version
dtc -v
mkdir -p /tmp/link-test
cd /tmp/link-test
printf 'int main(void) { return 0; }\n' > stub.c
clang -fuse-ld=lld -Wl,-z,max-page-size=16384 -o stub stub.c
./stub
llvm-readelf -lW stub | grep LOAD | grep -q 0x4000
echo ARM64_LINK_OK
cd /mnt
clang -E -P -x assembler-with-cpp -nostdinc -undef -D__DTS__ -Iinputs/include \
  inputs/arch/arm64/boot/dts/apple/t8020-j210.dts -o board.dts
dtc -@ -I dts -O dtb -o j210.dtb board.dts
echo '14f30ac4ba45dd8e6a4c45789f5d52076c1ddb4800a9d7dd03e204d04816823f  j210.dtb' | sha256sum -c -
sh lab/pack.sh
if [ "$1" = candidate ]; then
  sh candidate/pack.sh
  sh candidate/modules.sh
  exit 0
fi
[ "$1" = kernel ] || exit 0
sha256sum -c source.sha256
modprobe ext4
mkdir -p /scratch
# Only format a newly created, private sparse file, never a device.
disk=$(mktemp /mnt/kbuild.XXXXXXXX)
truncate -s 24G "$disk"
mkfs.ext4 -q "$disk"
mount -t ext4 -o loop "$disk" /scratch
trap 'cd /; umount /scratch && rm "$disk"' EXIT
cd /scratch
mkdir src out
tar xf /mnt/source.tar -C src
export ARCH=arm64 LLVM=1 KBUILD_BUILD_USER=builder KBUILD_BUILD_HOST=arm64-lab
export KBUILD_BUILD_TIMESTAMP='2026-12-14 00:00:00 UTC'
make -C src O=/scratch/out orchard_apple16k_defconfig
cp out/.config /mnt/baseline.config
if ! grep -qx CONFIG_BLK_DEV_INITRD=y out/.config || ! grep -qx CONFIG_RD_GZIP=y out/.config; then
  echo "Explicit lab overlay required for gzip initramfs"
  src/scripts/config --file out/.config -e BLK_DEV_INITRD -e RD_GZIP
  make -C src O=/scratch/out olddefconfig
fi
diff -u /mnt/baseline.config out/.config > /mnt/config.diff || test "$?" -eq 1
for key in ARM64_16K_PAGES BLK_DEV_INITRD RD_GZIP USB_DWC2 USB_GADGET USB_CONFIGFS_NCM USB_CONFIGFS_ACM PHY_APPLE_AUSB INET; do
  grep -Fx "CONFIG_$key=y" out/.config || { echo "Missing required option $key"; exit 1; }
done
cp out/.config /mnt/kernel.config
build() {
  make -C src O=/scratch/out -j4 LOCALVERSION=-orchard-apple-16k DTC_FLAGS=-@ "$@"
}
build apple/t8020-j210.dtb
cp out/arch/arm64/boot/dts/apple/t8020-j210.dtb /mnt/kbuild.dtb
echo J210_KBUILD_DTB_OK
build Image.gz modules
cp out/arch/arm64/boot/Image.gz /mnt/Image.gz
gzip -t /mnt/Image.gz
find out -name '*.ko' -print > /mnt/modules.list
test -s /mnt/modules.list
tar -cf /mnt/modules.tar -T /mnt/modules.list
cd /mnt
sha256sum baseline.config config.diff kernel.config kbuild.dtb Image.gz modules.tar > kernel.sha256
echo KBUILD_COMPLETE
