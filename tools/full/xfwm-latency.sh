#!/bin/sh
# Change only this login session. Preserve the saved XPresent preference.
set -eu
case "${1:-}" in off|xpresent) mode=$1;; *) exit 2;; esac
export DISPLAY=:0 XDG_RUNTIME_DIR="/run/user/$(id -u)"
export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
tr '\000' '\n' </proc/device-tree/compatible | grep -qx apple,j210
test "$(xfconf-query -c xfwm4 -p /general/use_compositing)" = true
test "$(xfconf-query -c xfwm4 -p /general/vblank_mode)" = xpresent
owner() {
    id=$(xprop -root _NET_SUPPORTING_WM_CHECK | awk '{print $NF}')
    case "$id" in 0x*) ;; *) return 1;; esac
    prop=$(xprop -id "$id" _NET_WM_PID 2>/dev/null) || return 1
    value=${prop##* }
    case "$value" in ''|*[!0-9]*) return 1;; esac
    echo "$value"
}
pid=$(owner)
test "$(readlink "/proc/$pid/exe")" = /usr/bin/xfwm4
if grep -Eq 'xfwm-(damage-)?upload.so' "/proc/$pid/maps"; then exit 1; fi
if tr '\000' '\n' <"/proc/$pid/cmdline" | grep -qx -- "--vblank=$mode"; then
    echo "$mode"
    exit 0
fi
wm=/usr/bin/xfwm4
# An independent timer restores the normal WM if replacement or SSH fails.
timer="j210-restore-$$"
systemd-run --user --quiet --collect --unit="$timer" --on-active=20s -- \
    "$wm" --replace --sm-client-disable --compositor=on --vblank=xpresent
systemd-run --user --quiet --collect --unit="j210-wm-$mode-$$" -- \
    "$wm" --replace --sm-client-disable --compositor=on "--vblank=$mode"
for i in $(seq 1 16); do
    sleep .5
    new=$(owner) || continue
    test "$new" != "$pid" || continue
    test "$(systemctl --user show "j210-wm-$mode-$$" -p MainPID --value)" = "$new" || continue
    tr '\000' '\n' <"/proc/$new/cmdline" | grep -qx -- "--vblank=$mode" || continue
    sleep 1
    test "$(owner)" = "$new" || continue
    systemctl --user stop "$timer.timer"
    echo "$mode"
    exit 0
done
exit 1
