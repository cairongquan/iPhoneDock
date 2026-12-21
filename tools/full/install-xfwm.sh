#!/bin/sh
# Run as the regular J210 desktop user from the directory with these two sources.
set -eu
umask 077
grep -aq apple,j210 /proc/device-tree/compatible
cd "$(dirname "$0")"
sha256sum -c --status <<'PINS'
c9626f7e6e1821b0dd033033107da75d13b1e9e4e2bf9a74c30396c377cd5901  /usr/bin/xfwm4
e25b28372311013fb0f5a435786b0f43c0f30eca6643c4c961bc8f3fccbe3266  xfwm-upload.c
PINS
dest="$HOME/.local/share/j210-gpu"
test -f "$dest/gpu-session.py"
test -f "$dest/j210-login.sh"
for f in j210-xfwm xfwm-upload.so xfwm.sha256; do test ! -e "$dest/$f"; done
cc -O2 -fPIC -Wall -Werror -shared xfwm-upload.c -o xfwm-upload.so -l:libGL.so.1 -l:libX11.so.6
install -m700 xfwm-upload.so "$dest/"
install -m700 j210-xfwm "$dest/"
cd "$dest"
sha256sum /usr/bin/xfwm4 xfwm-upload.so j210-xfwm > xfwm.sha256
