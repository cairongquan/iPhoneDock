#!/bin/sh
# XFCE/X11 on the internal J210 panel. Keep display and touch in sync.
set -eu
touch='iPad 8 Touchscreen'
state="${XDG_CONFIG_HOME:-$HOME/.config}/iphonedock"
mkdir -p "$state"
case ${1:-start} in
  keyboard)
    gdbus call --session --dest org.onboard.Onboard --object-path /org/onboard/Onboard/Keyboard --method org.onboard.Onboard.Keyboard.ToggleVisible >/dev/null 2>&1 || exec onboard
    exit 0 ;;
  start)
    orientation=right
    if [ -f "$state/orientation" ]; then orientation=$(cat "$state/orientation"); fi ;;
  cycle)
    case "$(xrandr --current | grep '^None-1 connected')" in
      *' right ('*) orientation=left ;;
      *' left ('*) orientation=normal ;;
      *) orientation=right ;;
    esac ;;
  normal|right|left|inverted) orientation=$1 ;;
  *) exit 2 ;;
esac
case $orientation in
  right) matrix='0 1 0 -1 0 1 0 0 1' ;;
  left) matrix='0 -1 1 1 0 0 0 0 1' ;;
  inverted) matrix='-1 0 1 0 -1 1 0 0 1' ;;
  normal) matrix='1 0 0 0 1 0 0 0 1' ;;
  *) exit 2 ;;
esac
xrandr --output None-1 --rotate "$orientation"
if xinput list --id-only "$touch" >/dev/null 2>&1; then
    if ! xinput set-prop "$touch" 'Coordinate Transformation Matrix' $matrix; then
        xrandr --output None-1 --rotate normal
        xinput set-prop "$touch" 'Coordinate Transformation Matrix' 1 0 0 0 1 0 0 0 1
        exit 1
    fi
fi
printf '%s\n' "$orientation" > "$state/orientation"
if [ "${1:-start}" = start ]; then
    if [ -x "$HOME/.local/bin/j210-orientation" ]; then
        "$HOME/.local/bin/j210-orientation" &
    fi
    exec onboard
fi
