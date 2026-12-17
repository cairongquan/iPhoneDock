#!/bin/bash
set -eu
if [ "${1:-}" = session ]; then
    role=$2
    peer=$3
    size=$4
    export XDG_CURRENT_DESKTOP=XFCE
    xfce4-session >"$HOME/xfce.log" 2>&1 &
    session=$!
    trap 'kill "$session" 2>/dev/null || true' EXIT
    for i in {1..30}; do
        if xprop -root _NET_SUPPORTING_WM_CHECK | grep -q 'window id'; then break; fi
        sleep 1
    done
    xprop -root _NET_SUPPORTING_WM_CHECK | grep -q 'window id'
    sleep 3
    xdpyinfo | grep -F "dimensions:    $size pixels"
    xfce4-terminal --disable-server --title="Dock-$role" --geometry=72x20+120+160 -x bash -c '
        echo "iPhoneDock  /  Debian ARM64  /  XFCE"
        echo "Independent X11 session: $1 ($2)"
        echo "Virtual screen only - no physical display"
        exec bash --noprofile --norc -i' _ "$role" "$size" &
    for i in {1..15}; do
        win=$(xdotool search --onlyvisible --name "^Dock-$role" |head -1)
        [ -n "$win" ] && break
        sleep 1
    done
    test -n "$win"
    touch "$HOME/ready"
    for i in {1..30}; do [ -e "/run/$peer/ready" ] && break; sleep 1; done
    test -e "/run/$peer/ready"
    if xdotool search --onlyvisible --name "^Dock-$peer"; then exit 1; fi
    xdotool windowactivate --sync "$win"
    xdotool type --delay 10 "echo $role | tee ~/received"
    xdotool key Return
    sleep 1
    grep -qx "$role" "$HOME/received"
    xwd -silent -root -out "$HOME/screen.xwd"
    echo DUAL_INPUT "$role" "$size"
    touch "$HOME/done"
    for i in {1..20}; do [ -e "/run/$peer/done" ] && break; sleep 1; done
    test -e "/run/$peer/done"
    exit 0
fi
test "$(uname -m)" = aarch64
test "$(ls /sys/class/net)" = lo
grep -q ' /mnt virtiofs ' /proc/mounts
echo DUAL_OS "$(cat /etc/debian_version)" "$(getconf PAGESIZE)"
base=/run/kmod-test
release=7.3.0-test
dir=$base/lib/modules/$release
mkdir -p "$dir" "$base/empty"
cp /mnt/apple_z2.ko "$dir/"
touch "$dir/modules.order" "$dir/modules.builtin" "$dir/modules.builtin.modinfo"
depmod -b "$base" "$release"
resolve() { modprobe -d "$base" -S "$release" -C "$1" -R "$2"; }
resolve "$base/empty" spi:j171a-touchscreen |grep -qx apple_z2
if resolve "$base/empty" spi:j210-touchscreen 2>/dev/null |grep -qx apple_z2; then exit 1; fi
resolve /mnt/j210-touch.conf spi:j210-touchscreen |grep -qx apple_z2
if resolve /mnt/j210-touch.conf spi:other 2>/dev/null |grep -qx apple_z2; then exit 1; fi
test ! -e /sys/module/apple_z2
echo DUAL_KMOD_OK
python3 -B /mnt/test_contacts.py
start() {
    install -d -o desktop -g desktop -m 700 "/run/$1"
    runuser -u desktop -- env HOME="/run/$1" XDG_RUNTIME_DIR="/run/$1" LANG=C.UTF-8         timeout 95 xvfb-run -n "$4" -s "-screen 0 ${3}x24 -nolisten tcp" dbus-run-session -- bash /mnt/test.sh session "$1" "$2" "$3"
}
start tablet monitor 1536x2048 91 &
first=$!
start monitor tablet 1920x1080 92 &
second=$!
wait "$first"
wait "$second"
for role in tablet monitor; do
    cp "/run/$role/screen.xwd" "/mnt/$role.xwd"
done
sync
echo DUAL_COMPLETE
