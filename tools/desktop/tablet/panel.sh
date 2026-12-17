#!/bin/sh
set -eu
cd "$(dirname "$0")"
bin="$HOME/.local/bin"
panel="$HOME/.config/xfce4/panel"
mkdir -p "$bin" "$panel"
for f in j210-keys j210-battery j210-controls;do install -m755 "$f" "$bin/$f";done
setprop(){
 if xfconf-query -c "$1" -p "$2" >/dev/null 2>&1; then
  xfconf-query -c "$1" -p "$2" -s "$4"
 else
  xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4"
 fi
}
config(){ setprop xfce4-panel "$@"; }
launcher(){
 mkdir -p "$panel/launcher-$1"
 printf '%s\n' '[Desktop Entry]' Type=Application "Name=$2" "Icon=$3" "Exec=$4" Terminal=false > "$panel/launcher-$1/j210-$1.desktop"
 config "/plugins/plugin-$1" string launcher
 xfconf-query -c xfce4-panel -p "/plugins/plugin-$1/items" -n -a -t string -s "j210-$1.desktop"
}
ids(){
 which=$1; shift
 arr=''
 for id in "$@"; do arr="$arr -t int -s $id";done
 xfconf-query -c xfce4-panel -p "/panels/panel-$which/plugin-ids" -a $arr
}
setprop xsettings /Net/ThemeName string Yaru-dark
setprop xsettings /Net/IconThemeName string Yaru
setprop xfwm4 /general/theme string Yaru-dark-xhdpi
setprop xfce4-desktop /desktop-icons/style int 0
# Xfce 4.20 uses snap position 7 for the middle of the left screen edge.
config /panels/panel-2/mode uint 1
config /panels/panel-2/position string 'p=7;x=0;y=768'
config /panels/panel-2/size uint 88
config /panels/panel-2/icon-size uint 54
config /panels/panel-2/autohide-behavior uint 0
config /panels/panel-1/size uint 64
config /panels/panel-1/icon-size uint 36
config /plugins/plugin-1/button-icon string view-app-grid-ubuntu-symbolic
config /plugins/plugin-1/show-button-title bool true
config /plugins/plugin-2/show-labels bool false
config /plugins/plugin-2/show-handle bool false
config /plugins/plugin-2/flat-buttons bool true
config /plugins/plugin-1/button-title string '应用'
config /plugins/plugin-8/digital-layout uint 3
config /plugins/plugin-8/digital-time-format string '%H:%M'
config /plugins/plugin-8/digital-time-font string 'Sans Bold 12'
cat >"$panel/genmon-41.rc" <<EOT
Command=$bin/j210-battery
UseLabel=0
UpdatePeriod=30000
Font=Sans Bold 12
EOT
config /plugins/plugin-41 string genmon
launcher 42 '快捷设置' system-shutdown-symbolic "$bin/j210-controls"
launcher 43 '软键盘' input-keyboard-symbolic "$bin/j210-screen keyboard"
launcher 44 '旋转屏幕' object-rotate-right-symbolic "$bin/j210-screen cycle"
launcher 45 '锁屏' system-lock-screen-symbolic "$bin/j210-keys lock"
launcher 46 '回到桌面' go-home-symbolic "$bin/j210-keys home"
launcher 47 '系统设置' preferences-system 'xfce4-settings-manager'
ids 1 1 2 3 6 8 41 45 42
if [ -f "$panel/launcher-48/j210-48.desktop" ]; then ids 2 46 48 14 13 47 43 44 16; else ids 2 46 14 13 47 43 44 16; fi
xfce4-panel -r
gsettings set org.gnome.desktop.interface toolkit-accessibility true
gsettings set org.onboard.auto-show tablet-mode-detection-enabled false
gsettings set org.onboard.auto-show keyboard-device-detection-enabled false
gsettings set org.onboard.auto-show enabled true
gsettings set org.onboard.icon-palette in-use false
gsettings set org.onboard.keyboard key-synth XTest
gsettings set org.onboard.keyboard input-event-source GTK
gsettings set org.onboard.keyboard touch-input single
gsettings set org.onboard.keyboard touch-feedback-enabled true
