#!/bin/sh
# Run over a pinned J210 SSH session. Experimental full-frame readback requires explicit opt-in.
set -eu
export DISPLAY=:0 XDG_RUNTIME_DIR="/run/user/$(id -u)"
export DBUS_SESSION_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/bus"
base="$HOME/.local/share/j210-gpu"
state="$XDG_RUNTIME_DIR/j210-xfwm"
check_owner() {
    systemctl --user is-active --quiet j210-xfwm || return 1
    pid=$(cat "$state/status" 2>/dev/null) || return 1
    case "$pid" in ''|*[!0-9]*) return 1;; esac
    owner=$(xprop -root _NET_SUPPORTING_WM_CHECK | awk '{print $NF}')
    case "$owner" in 0x*) ;; *) return 1;; esac
    xprop -id "$owner" _NET_WM_PID | grep -q " = $pid$" &&
        grep -q libvulkan_asahi "/proc/$pid/maps" &&
        grep -q xfwm-upload.so "/proc/$pid/maps" &&
        ls -l "/proc/$pid/fd" | grep -q '/dev/dri/renderD128$' &&
        grep -q 'J210 GL upload' "$state/initial.log"
}
if [ "$1" = boot ] && [ -f "$base/enable-experimental-xfwm" ] &&
    [ -x "$base/j210-xfwm" ] && [ ! -e "$base/disable-xfwm" ] &&
    [ ! -e "$base/disable-login" ] && ! systemctl --user is-active --quiet j210-xfwm; then
    if (cd "$base" && sha256sum -c --status xfwm.sha256) &&
        systemd-run --user --quiet --collect --unit=j210-xfwm "$base/j210-xfwm"; then
        for i in $(seq 1 36); do
            check_owner && break
            systemctl --user is-active --quiet j210-xfwm || break
            sleep .5
        done
    fi
fi
if check_owner; then
    echo glx-upload
else
    owner=$(xprop -root _NET_SUPPORTING_WM_CHECK 2>/dev/null | awk '{print $NF}')
    pid=$(xprop -id "$owner" _NET_WM_PID 2>/dev/null | awk '{print $NF}')
    case "$pid" in ''|*[!0-9]*) echo unconfirmed; exit 0;; esac
    if [ "$(readlink "/proc/$pid/exe")" = /usr/bin/xfwm4 ] &&
        tr '\000' '\n' <"/proc/$pid/cmdline" | grep -qx -- '--vblank=off'; then
        echo low-latency
    else
        echo unconfirmed
    fi
fi
