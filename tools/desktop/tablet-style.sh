#!/bin/sh
# Apply from the logged-in XFCE account after backing up XFCE and dconf.
set -eu
test "$(id -u)" != 0
test -d /usr/share/icons/Papirus-Dark
test -f /usr/share/onboard/themes/Nightshade.theme
base="$HOME/.config/iphonedock"
mkdir -p "$base"
cp "$(dirname "$0")/twilight.svg" "$base/twilight.svg"
# Render once for xfdesktop installations without SVG wallpaper support.
python3 - "$base" <<'PY'
import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
import sys
path=sys.argv[1]+'/twilight'
GdkPixbuf.Pixbuf.new_from_file(path+'.svg').savev(path+'.png','png',[],[])
PY
setprop() {
 if xfconf-query -c "$1" -p "$2" >/dev/null 2>&1; then
    xfconf-query -c "$1" -p "$2" -s "$4"
 else
    xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4"
 fi
}
setprop xsettings /Net/ThemeName string Adwaita-dark
setprop xsettings /Net/IconThemeName string Papirus-Dark
setprop xsettings /Gtk/FontName string 'Sans 12'
setprop xsettings /Gtk/MonospaceFontName string 'Monospace 12'
setprop xsettings /Xft/DPI int 144
setprop xfwm4 /general/theme string Default-xhdpi
setprop xfwm4 /general/title_font string 'Sans Bold 11'
setprop xfce4-panel /panels/panel-1/size uint 56
setprop xfce4-panel /panels/panel-1/icon-size uint 34
setprop xfce4-panel /panels/panel-2/size uint 76
setprop xfce4-panel /plugins/plugin-1/show-button-title bool false
setprop xfce4-desktop /desktop-icons/icon-size uint 76
setprop xfce4-desktop /desktop-icons/single-click bool true
for monitor in monitorNone-1 monitor0; do
 for i in 0 1 2 3; do
    prefix=/backdrop/screen0/$monitor/workspace$i
    setprop xfce4-desktop "$prefix/image-style" int 5
    setprop xfce4-desktop "$prefix/last-image" string "$base/twilight.png"
 done
done
gsettings set org.onboard system-theme-tracking-enabled false
gsettings set org.onboard theme /usr/share/onboard/themes/Nightshade.theme
gsettings set org.onboard.theme-settings color-scheme Charcoal
gsettings set org.onboard.theme-settings key-size 94.0
gsettings set org.onboard.theme-settings roundrect-radius 20.0
gsettings set org.onboard.theme-settings key-stroke-width 0.0
gsettings set org.onboard.window.landscape dock-height 440
gsettings set org.onboard.window.portrait dock-height 540
gsettings set org.onboard.icon-palette in-use true
gsettings set org.onboard.keyboard show-secondary-labels true
gsettings set org.onboard show-tooltips false
xfdesktop --reload
