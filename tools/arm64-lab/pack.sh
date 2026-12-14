#!/bin/sh
# Run in an Alpine arm64 guest. Creates a disposable VM-only test initramfs.
set -eu
[ "$(uname -sm)" = "Linux aarch64" ]
here=$(cd "$(dirname "$0")" && pwd)
out="$PWD/lab.cpio.gz"
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
mkdir -p bin sbin usr/bin usr/sbin usr/lib lib dev proc sys root etc run tmp
cp /bin/busybox.static bin/busybox
ln -s busybox bin/sh
for path in /usr/sbin/dropbear /usr/bin/dropbearkey /usr/bin/ssh /usr/bin/ssh-keygen \
  /lib/ld-musl-aarch64.so.1 /usr/lib/libz.so.1 /usr/lib/libutmps.so.0.1 \
  /usr/lib/libskarnet.so.2.14 /usr/lib/libcrypto.so.3; do
  cp -L "$path" ".$path"
done
ln -s ld-musl-aarch64.so.1 lib/libc.musl-aarch64.so.1
printf 'root:x:0:0:lab:/root:/bin/sh\n' > etc/passwd
printf 'root:x:0:\n' > etc/group
echo /bin/sh > etc/shells
cp "$here/init" init
chmod 755 init
find . -exec touch -h -d @0 {} +
find . -print | LC_ALL=C sort | cpio --reproducible -o -H newc > "$out.raw"
gzip -n -c "$out.raw" > "$out"
rm "$out.raw"
sha256sum "$out"
