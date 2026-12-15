#!/bin/sh
# Run only in the isolated ARM64 build VM.
set -eu
[ "$(uname -sm)" = "Linux aarch64" ]
cd /mnt
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work"/bin "$work"/sbin "$work"/usr/bin "$work"/usr/sbin "$work"/usr/lib "$work"/lib "$work"/root "$work"/etc "$work"/dev "$work"/sys "$work"/proc "$work"/run "$work"/tmp
cp /bin/busybox.static "$work/bin/busybox"
ln -s busybox "$work/bin/sh"
for p in /usr/sbin/dropbear /usr/bin/dropbearkey /lib/ld-musl-aarch64.so.1 /usr/lib/libz.so.1 /usr/lib/libutmps.so.0.1 /usr/lib/libskarnet.so.2.14; do cp -L "$p" "$work$p"; done
ln -s ld-musl-aarch64.so.1 "$work/lib/libc.musl-aarch64.so.1"
cp candidate/init "$work/init"
cp candidate/authorize-key "$work/sbin/authorize-key"
cp candidate/start-ssh "$work/sbin/recovery-start-ssh"
chmod 755 "$work/init" "$work/sbin/"*
printf 'root:x:0:0:diagnostic:/root:/bin/sh\n' >"$work/etc/passwd"
printf 'root:x:0:\n' >"$work/etc/group"
printf 'root:!:0:0:99999:7:::\n' >"$work/etc/shadow"
chmod 600 "$work/etc/shadow"
echo /bin/sh >"$work/etc/shells"
if [ -s candidate/client.pub ]; then
    mkdir -m 700 "$work/root/.ssh"
    cp candidate/client.pub "$work/root/.ssh/authorized_keys"
    chmod 600 "$work/root/.ssh/authorized_keys"
fi
for cmd in ip poweroff mount tr grep sleep; do /bin/busybox.static --list |grep -qx "$cmd"; done
cd "$work"
find . -exec touch -h -d @0 {} +
find . -print |LC_ALL=C sort |cpio --reproducible -o -H newc >/mnt/candidate.cpio
gzip -n -c /mnt/candidate.cpio >/mnt/candidate.cpio.gz
(cd /mnt && sha256sum candidate.cpio.gz >candidate.sha256)
