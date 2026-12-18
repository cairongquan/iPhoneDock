#!/bin/sh
set -eu
cd "$(dirname "$0")"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export PATH="$d:$PATH" HOME="$d"
printf '%s\n' '#!/bin/sh' 'if [ "$WIFI" = 1 ];then echo "default dev wlan0";fi' >"$d/ip"
printf '%s\n' '#!/bin/sh' 'if [ "$USB" = 1 ];then echo "LISTEN 0 128 127.0.0.1:18481 0.0.0.0:*";fi' >"$d/ss"
printf '%s\n' '#!/bin/sh' 'test "$1" = --profile' >"$d/firefox-esr"
chmod +x "$d/ip" "$d/ss" "$d/firefox-esr"
check() {
    WIFI=$1 USB=$2 sh ./j210-browser
    grep -Fxq "user_pref(\"network.proxy.type\", $3);" "$HOME/.mozilla/iphonedock/user.js"
}
check 0 0 0
check 0 1 1
check 1 0 0
check 1 1 0
echo 'PASS browser Wi-Fi priority and USB fallback'
