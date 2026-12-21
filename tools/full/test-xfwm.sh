#!/bin/sh
# Offline. No X server, systemd service or iPad required.
set -eu
cd "$(dirname "$0")/../.."
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
export HOME="$d" PATH="$d:$PATH"
base="$d/.local/share/j210-gpu"
mkdir -p "$base"
printf '#!/bin/sh\nexit 1\n' > "$d/systemctl"
printf '#!/bin/sh\ntouch "$HOME/requested"\nexit 1\n' > "$d/systemd-run"
printf '#!/bin/sh\nexit 0\n' > "$base/j210-xfwm"
chmod +x "$d/systemctl" "$d/systemd-run" "$base/j210-xfwm"
printf '#!/bin/sh\ntest ! -e "$HOME/bad-hash"\n' > "$d/sha256sum"
chmod +x "$d/sha256sum"
check() {
    test "$(sh tools/full/xfwm-session.sh "$1")" = unconfirmed
}
# Default boot must never switch the WM even if the shim is installed.
check boot
test ! -f "$d/requested"
touch "$base/enable-experimental-xfwm"
check online
test ! -f "$d/requested"
touch "$base/disable-xfwm"
check boot
test ! -f "$d/requested"
rm "$base/disable-xfwm"
touch "$d/bad-hash"
check boot
test ! -f "$d/requested"
rm "$d/bad-hash"
check boot
test -f "$d/requested"
digest=$(openssl dgst -sha256 tools/full/xfwm-upload.c | awk '{print $NF}')
grep -Fqx "$digest  xfwm-upload.c" tools/full/install-xfwm.sh
echo 'PASS XFWM4 default XPresent, opt-in cold launch, opt-out, source pin and fallback'
