#!/bin/sh
# From the repository root on an Apple Silicon Mac.
set -eu
export LC_ALL=C
case "${1:-}" in prepare|check|kernel|lab|candidate) ;; *) echo "Use prepare, check, kernel or lab" >&2; exit 2;; esac
node tools/j210.mjs
base=$PWD
tools="$base/tools/arm64-lab"
mkdir -p build/v031/exchange/lab
cd build/v031
if [ "$1" = prepare ] && [ ! -f alpine.iso ]; then
  curl -fLSs --connect-timeout 15 --max-time 300 -o alpine.iso.part \
    https://dl-cdn.alpinelinux.org/alpine/v3.22/releases/aarch64/alpine-virt-3.22.8-aarch64.iso
  mv alpine.iso.part alpine.iso
fi
echo 'dd3cec79d32a726d40bace8fc97c2d04f58d7da9dd9084e62a817ed6228181b7  alpine.iso' | shasum -a 256 -c -
tar -xOf alpine.iso boot/vmlinuz-virt > zboot
mkdir -p boot
if [ ! -f boot/initramfs-virt ]; then tar -xOf alpine.iso boot/initramfs-virt >boot/initramfs-virt; fi
tar -xOf alpine.iso boot/initramfs-virt | cmp - boot/initramfs-virt
/usr/bin/python3 - <<'PY'
import struct, zlib
from pathlib import Path
data = Path('zboot').read_bytes()
assert data[4:8] == b'zimg' and data[24:28] == b'gzip'
offset, size = struct.unpack_from('<II',data,8)
image = zlib.decompress(data[offset:offset+size],31)
assert image[56:60] == b'ARMd'
Path('Image').write_bytes(image)
PY
printf '%s\n' '<plist version="1.0"><dict><key>com.apple.security.virtualization</key><true/></dict></plist>' > local.plist
clang -fobjc-arc -framework Foundation -framework Virtualization "$tools/launch.m" -o launcher
codesign -f -s - --entitlements local.plist launcher
if [ "$1" = candidate ]; then
  (cd "$base" && node tools/j210-recovery/audit.mjs)
  mkdir -p exchange/candidate
  /usr/bin/python3 "$base/tools/j210-recovery/public.py" "${J210_PUBLIC_KEY:-}" exchange/candidate/client.pub
  cp "$base"/tools/j210-recovery/init "$base"/tools/j210-recovery/pack.sh "$base"/tools/j210-recovery/modules.sh exchange/candidate/
  cp "$base"/upstream/j210/o/boot/initramfs/recovery/authorize-key "$base"/upstream/j210/o/boot/initramfs/recovery/start-ssh exchange/candidate/
fi
cp "$tools"/guest.sh "$tools"/init "$tools"/pack.sh exchange/lab/
# Copy only verified sources, including the resolved input alias.
node <<'NODE'
const fs=require('fs'),path=require('path'),crypto=require('crypto')
const manifest=require('../../docs/audits/v0.3.0/sources.json')
for (const f of manifest.files) {
  if(f.repo!=='k' || !(/\.dtsi?$/.test(f.path) || f.path.startsWith('include/'))) continue
  const data=fs.readFileSync('../../upstream/j210/k/'+f.path)
  if(crypto.createHash('sha256').update(data).digest('hex')!==f.sha256) throw Error(f.path)
  const dest='exchange/inputs/'+f.path.replace('uapi/linux/input-event-codes.h','dt-bindings/input/linux-event-codes.h')
  fs.mkdirSync(path.dirname(dest),{recursive:true})
  fs.writeFileSync(dest,data)
}
NODE
if [ "$1" = kernel ]; then
  pin=6f022a996b9d5a4696cd5aa183085788641af508
  repo=linux.git
  if [ -d offline.git ]; then repo=offline.git; fi
  test "$(git -C "$repo" rev-parse --verify "$pin^{tree}")" = ee2bfcb53a30d8bb356c0345be35c4ef0fd486ee
  git -C "$repo" rev-list --objects --missing=print "$pin" > objects.list
  if grep -q '^?' objects.list; then
    echo "Missing source objects: $(grep -c '^?' objects.list)" >&2
    exit 1
  fi
  git -C "$repo" archive --format=tar "$pin" > exchange/source.tar.tmp
  mv exchange/source.tar.tmp exchange/source.tar
  (cd exchange && shasum -a 256 source.tar > source.sha256)
fi
/usr/bin/python3 "$tools/run.py" "$1"
if [ "$1" != lab ]; then node "$base/tools/j210.mjs" --verify build/v031/exchange/j210.dtb; fi
if [ "$1" = kernel ]; then
  (cd exchange && shasum -a 256 -c kernel.sha256)
  /usr/bin/python3 "$tools/status.py"
fi
