#!/bin/sh
set -eu
cd "$(dirname "$0")"
install -m755 j210-browser "$HOME/.local/bin/j210-browser"
panel="$HOME/.config/xfce4/panel/launcher-48"
apps="$HOME/.local/share/applications"
mkdir -p "$panel" "$apps"
cat >"$apps/iphonedock-firefox.desktop" <<END
[Desktop Entry]
Type=Application
Name=Firefox 浏览器
Icon=firefox-esr
Exec=$HOME/.local/bin/j210-browser %u
Terminal=false
Categories=Network;WebBrowser;
MimeType=text/html;x-scheme-handler/http;x-scheme-handler/https;
END
cp "$apps/iphonedock-firefox.desktop" "$panel/j210-48.desktop"
desktop-file-validate "$apps/iphonedock-firefox.desktop"
xfconf-query -c xfce4-panel -p /plugins/plugin-48 -n -t string -s launcher
xfconf-query -c xfce4-panel -p /plugins/plugin-48/items -n -a -t string -s j210-48.desktop
xfconf-query -c xfce4-panel -p /panels/panel-2/plugin-ids -a -t int -s 46 -t int -s 48 -t int -s 14 -t int -s 13 -t int -s 47 -t int -s 43 -t int -s 44 -t int -s 16
for mime in text/html x-scheme-handler/http x-scheme-handler/https;do
 gio mime "$mime" iphonedock-firefox.desktop
done
xfce4-panel -r
