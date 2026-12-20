#!/bin/bash
# Run on J210 as root. Default desktop: labwc with pixman scanout (visible on
# simpledrm) and AGX available to clients via /dev/dri/renderD128.
# GLES compositor currently presents a black panel on this device.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get install -y -qq labwc seatd foot xfce4-terminal grim wlr-randr swaybg mesa-utils mesa-utils-bin 2>/dev/null || \
  apt-get install -y labwc seatd foot xfce4-terminal grim wlr-randr swaybg mesa-utils mesa-utils-bin

for b in /sys/class/backlight/*/brightness; do
  [ -e "$b" ] || continue
  max=$(cat "${b%/brightness}/max_brightness")
  echo "$max" > "$b"
  echo "backlight=$(cat "$b")/$max"
done

install -d -o tablet -g tablet /home/tablet/.config/labwc
cat > /home/tablet/.config/labwc/rc.xml <<'XML'
<?xml version="1.0"?>
<labwc_config>
  <core><gap>0</gap></core>
  <keyboard>
    <default/>
    <keybind key="W-Return"><action name="Execute" command="xfce4-terminal"/></keybind>
  </keyboard>
</labwc_config>
XML
cat > /home/tablet/.config/labwc/autostart <<'AS'
#!/bin/sh
swaybg -c '#102040' >/dev/null 2>&1 &
xfce4-terminal --maximize -e 'bash -lc "echo === J210 GPU desktop ===; echo compositor: pixman scanout + AGX clients; eglinfo -B 2>/dev/null | head -20; echo; echo Super+Enter new terminal; exec bash"' &
AS
chmod +x /home/tablet/.config/labwc/autostart
chown -R tablet:tablet /home/tablet/.config/labwc

cat > /usr/local/bin/labwc-agx-session <<'SES'
#!/bin/bash
export XDG_SESSION_TYPE=wayland
export XDG_CURRENT_DESKTOP=labwc
# Visible path on simpledrm. Override with WLR_RENDERER=gles2 to try AGX compose.
export WLR_RENDERER=${WLR_RENDERER:-pixman}
export LIBSEAT_BACKEND=seatd
export MOZ_ENABLE_WAYLAND=1
exec labwc
SES
chmod +x /usr/local/bin/labwc-agx-session

cat > /usr/local/bin/labwc-gles-session <<'SES'
#!/bin/bash
# Experimental: G11P compositor. On J210 this often presents a black panel.
export XDG_SESSION_TYPE=wayland
export XDG_CURRENT_DESKTOP=labwc
export WLR_RENDER_DRM_DEVICE=/dev/dri/renderD128
export WLR_RENDERER=gles2
export LIBSEAT_BACKEND=seatd
export MOZ_ENABLE_WAYLAND=1
exec labwc
SES
chmod +x /usr/local/bin/labwc-gles-session

install -d /usr/share/wayland-sessions
cat > /usr/share/wayland-sessions/labwc-agx.desktop <<'DES'
[Desktop Entry]
Name=Labwc GPU (pixman+AGX clients)
Comment=Visible labwc; clients may use Apple AGX
Exec=/usr/local/bin/labwc-agx-session
Type=Application
DES

cat > /usr/local/bin/start-agx-desktop <<'ST'
#!/bin/bash
set -euo pipefail
systemctl stop lightdm 2>/dev/null || true
pkill -x Xorg || true
pkill -u tablet -x labwc || true
sleep 1
systemctl start seatd 2>/dev/null || true
install -d -m 700 -o tablet -g tablet /run/user/1000
sudo -u tablet env HOME=/home/tablet XDG_RUNTIME_DIR=/run/user/1000 \
  XDG_SESSION_TYPE=wayland XDG_CURRENT_DESKTOP=labwc \
  WLR_RENDERER="${WLR_RENDERER:-pixman}" LIBSEAT_BACKEND=seatd MOZ_ENABLE_WAYLAND=1 \
  bash -lc 'nohup /usr/local/bin/labwc-agx-session >/tmp/labwc-agx.log 2>&1 & echo $! >/tmp/labwc-agx.pid'
sleep 3
kill -0 "$(cat /tmp/labwc-agx.pid)"
echo AGX_DESKTOP_OK
tail -20 /tmp/labwc-agx.log || true
ST
chmod +x /usr/local/bin/start-agx-desktop

cat > /etc/systemd/system/agx-desktop.service <<'UNIT'
[Unit]
Description=J210 labwc GPU desktop (pixman scanout, AGX clients)
After=seatd.service systemd-user-sessions.service
Wants=seatd.service
Conflicts=lightdm.service

[Service]
Type=simple
User=tablet
Group=tablet
PAMName=login
WorkingDirectory=/home/tablet
Environment=HOME=/home/tablet
Environment=XDG_RUNTIME_DIR=/run/user/1000
Environment=XDG_SESSION_TYPE=wayland
Environment=XDG_CURRENT_DESKTOP=labwc
Environment=WLR_RENDERER=pixman
Environment=LIBSEAT_BACKEND=seatd
Environment=MOZ_ENABLE_WAYLAND=1
ExecStartPre=/bin/mkdir -p /run/user/1000
ExecStartPre=/bin/chmod 700 /run/user/1000
ExecStartPre=/bin/chown tablet:tablet /run/user/1000
ExecStart=/usr/local/bin/labwc-agx-session
Restart=on-failure
RestartSec=2

[Install]
WantedBy=multi-user.target
UNIT

systemctl disable lightdm.service || true
systemctl enable seatd.service
systemctl enable agx-desktop.service
systemctl daemon-reload
/usr/local/bin/start-agx-desktop
sleep 2
sudo -u tablet env XDG_RUNTIME_DIR=/run/user/1000 WAYLAND_DISPLAY=wayland-0 grim /tmp/agx-desktop.png || true
ls -la /tmp/agx-desktop.png 2>/dev/null || true
systemctl is-enabled agx-desktop seatd || true
systemctl is-enabled lightdm 2>&1 || true
