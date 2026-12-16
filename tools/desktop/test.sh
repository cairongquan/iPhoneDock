#!/bin/bash
set -eu
test "$(dpkg --print-architecture)" = arm64
test "$(uname -m)" = aarch64
test "$(ls /sys/class/net)" = lo
echo LAB_OS "$(cat /etc/debian_version)" "$(uname -srmo)" "page=$(getconf PAGESIZE)"
echo LAB_XFCE "$(dpkg-query -W -f='${Version}' xfce4)"
test -z "$(find /dev/dri -name 'renderD*' 2>/dev/null || true)"
echo LAB_NO_RENDER_NODE
python3 /mnt/elf_pages.py
dpkg-query -W > /mnt/versions.tsv
apt-get check >/dev/null
test -z "$(dpkg --audit)"
install -d -o desktop -g desktop -m 700 /run/lab
runuser -u desktop -- env XDG_RUNTIME_DIR=/run/lab LANG=C.UTF-8 \
  timeout 75 xvfb-run -a -s '-screen 0 1280x800x24 -nolisten tcp' dbus-run-session -- bash /mnt/session.sh
cp /run/lab/screen.xwd /mnt/screen.xwd
echo DESKTOP_VERIFIED
sync
