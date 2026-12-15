#!/bin/sh
set -eu
test "$(uname -sm)" = 'Linux aarch64'
grep -q ' /mnt virtiofs ' /proc/mounts
test -e /mnt/desktop-lab
test ! -e /sys/class/net/eth0
cd /mnt
printf 'https://dl-cdn.alpinelinux.org/alpine/v3.22/%s\n' main community >/etc/apk/repositories
apk --cache-dir /mnt/apks --no-network --cache-max-age 999999 --no-progress add perl binutils xz bash coreutils e2fsprogs
modprobe ext4
mkdir /target
if [ ! -e root.img ]; then
  truncate -s 6G root.img
  mkfs.ext4 -q -F root.img
fi
mount -o loop root.img /target
export DEBOOTSTRAP_DIR=/mnt/bootstrap/usr/share/debootstrap
if [ ! -e /target/.base ]; then
  bash bootstrap/usr/sbin/debootstrap --arch=arm64 --variant=minbase --no-check-gpg --extractor=ar trixie /target file:///mnt || { tail -20 /target/debootstrap/debootstrap.log; exit 1; }
  touch /target/.base
fi
for d in dev proc sys; do mount --rbind /$d /target/$d; done
mkdir -p /target/mnt/dists /target/mnt/pool
for d in dists pool; do mount --bind /mnt/$d /target/mnt/$d; done
cp /mnt/desktop.sh /target/desktop.sh
chroot /target /bin/bash -e /desktop.sh
cp /target/boot/vmlinuz-* /mnt/vmlinuz
cp /target/boot/initrd.img-* /mnt/initrd
sync
