#!/bin/bash
set -eu
export LC_ALL=C
mkdir -p build/v034
cd build/v034
/usr/bin/python3 ../../tools/desktop/prepare.py
/usr/bin/python3 ../../tools/desktop/fetch.py
cp -f ../v031/{Image,launcher,alpine.iso} .
mkdir -p boot exchange/bootstrap
cp -f ../v031/boot/initramfs-virt boot/
[ -d exchange/apks ] || cp -R ../v031/exchange/apks exchange/
tar -xOf exchange/pool/main/d/debootstrap/*.deb data.tar.gz |tar -xzf - -C exchange/bootstrap
cp ../../tools/desktop/{guest,desktop}.sh exchange/
touch exchange/desktop-lab
/usr/bin/python3 ../../tools/arm64-lab/run.py desktop
