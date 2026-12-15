#!/bin/bash
set -eu
export DEBIAN_FRONTEND=noninteractive
echo 'deb file:/mnt trixie main' >/etc/apt/sources.list
printf '#!/bin/sh\nexit 101\n' >/usr/sbin/policy-rc.d
chmod +x /usr/sbin/policy-rc.d
apt-get -o Acquire::Languages=none -o Acquire::By-Hash=no update
apt-get install -y --no-install-recommends xfce4 xfce4-terminal dbus-x11 xvfb x11-utils x11-apps xdotool mesa-utils libgl1-mesa-dri fonts-dejavu-core fonts-wqy-zenhei xauth systemd-sysv udev linux-image-arm64 initramfs-tools
apt-get check
dpkg --audit
rm -f /usr/sbin/policy-rc.d
: >/etc/apt/sources.list
id desktop >/dev/null 2>&1 || useradd -m -s /bin/bash desktop
echo 'desktop-lab' >/etc/hostname
echo '127.0.0.1 localhost desktop-lab' >/etc/hosts
cat > /usr/local/sbin/desktop-test <<'RUN'
#!/bin/bash
set -eu
exec >/dev/hvc0 2>&1
mount -t virtiofs exchange /mnt
bash /mnt/test.sh
RUN
chmod 755 /usr/local/sbin/desktop-test
