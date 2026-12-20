#!/bin/bash
# Run on J210 as root. Restore the previous XFCE desktop (lightdm).
# Keeps AGX nodes available; does not change boot firmware (use ./iphonedock_test.sh gpu).
set -euo pipefail

pkill -u tablet -x labwc || true
pkill -u tablet -x swaybg || true
systemctl stop agx-desktop.service 2>/dev/null || true
systemctl disable agx-desktop.service 2>/dev/null || true

rm -f /etc/lightdm/lightdm.conf.d/50-agx.conf
mkdir -p /etc/lightdm/lightdm.conf.d
cat > /etc/lightdm/lightdm.conf.d/50-autologin.conf <<'LD'
[Seat:*]
autologin-user=tablet
autologin-user-timeout=0
user-session=xfce
greeter-session=lightdm-gtk-greeter
LD

# Prefer XFCE in account defaults
install -d -o tablet -g tablet /home/tablet
cat > /home/tablet/.dmrc <<'DM'
[Desktop]
Session=xfce
DM
chown tablet:tablet /home/tablet/.dmrc

# Backlight up
for b in /sys/class/backlight/*/brightness; do
  [ -e "$b" ] || continue
  echo "$(cat "${b%/brightness}/max_brightness")" > "$b" || true
done

# Landscape + simpledrm often hits "failed to add fb -22" → black panel.
# Pin upright native mode after login.
install -d -o tablet -g tablet /home/tablet/.config/iphonedock
printf 'normal\n' > /home/tablet/.config/iphonedock/orientation
chown tablet:tablet /home/tablet/.config/iphonedock/orientation
pkill -u tablet -f j210-orientation || true

systemctl enable lightdm.service
systemctl enable seatd.service 2>/dev/null || true
systemctl daemon-reload
systemctl restart lightdm.service
sleep 5

# Force portrait once X is up
if [ -S /tmp/.X11-unix/X0 ]; then
  sudo -u tablet env DISPLAY=:0 XAUTHORITY=/home/tablet/.Xauthority \
    xrandr --output None-1 --mode 1536x2048 --rotate normal || true
fi

if pgrep -x Xorg >/dev/null && pgrep -u tablet -f xfce4-session >/dev/null; then
  echo XFCE_DESKTOP_OK
else
  echo XFCE_DESKTOP_WAIT
  sleep 4
  pgrep -a Xorg || true
  pgrep -a -u tablet xfce || true
  systemctl is-active lightdm
fi

systemctl is-enabled lightdm agx-desktop 2>&1 || true
