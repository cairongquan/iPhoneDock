#!/bin/sh
# Compile on the pinned J210 Debian image using headers/tools unpacked in RAM.
set -eu
cd "$(dirname "$0")/../.."
export COPYFILE_DISABLE=1 LC_ALL=C
umask 077
base=$PWD/build/full
dev=libvulkan-dev_1.4.309.0-1_arm64.deb
glsl=glslang-tools_15.1.0+1.4.309.0-1_arm64.deb
spirv=spirv-tools_2025.1~rc1-1_arm64.deb
(cd "$base" && shasum -a 256 -c - <<SUM
3244f0422d3c5cf14f5d13bc48a0cae7786d94ea0ceff22414c094388666e70d  $dev
211d229e8c28f79b6d3949193299fe28dab63d37237b6fff13425466ace5adf6  $glsl
43a80e52a5b07920fd567cf97bddd0a68c50dab5296a7531385f5ec880c16345  $spirv
SUM
)
work=$(mktemp -d "$base/build.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
host=$(sh tools/full/usb)
tar -cf "$work/in.tar" -C "$PWD/tools/full" frame.c frame.vert frame.frag -C "$base" "$dev" "$glsl" "$spirv"
ssh -F /dev/null -o BatchMode=yes -o ConnectTimeout=5 -o StrictHostKeyChecking=yes \
    -o UserKnownHostsFile=diagnostics/j210-ssh/known_hosts -o IdentitiesOnly=yes \
    -i "$HOME/Library/Caches/orchard/private/ssh/id_ed25519" -o HostKeyAlias=172.16.42.1 "tablet@$host" '
    set -eu
    grep -aq apple,j210 /proc/device-tree/compatible
    dir=$(mktemp -d /dev/shm/full.XXXXXXXX)
    trap "rm -rf $dir" EXIT
    cd "$dir"
    tar xf -
    for f in *.deb; do dpkg-deb -x "$f" .; done
    for s in vert frag; do
        ./usr/bin/glslangValidator -V frame.$s >&2
        ./usr/bin/spirv-val $s.spv >&2
    done
    gcc -Wall -Werror -Iusr/include frame.c -l:libvulkan.so.1 -o frame
    tar cf - frame vert.spv frag.spv' < "$work/in.tar" > "$work/out.tar"
tar -xf "$work/out.tar" -C "$work" frame vert.spv frag.spv
/usr/bin/python3 -B - "$work" <<'PY'
from pathlib import Path
import sys, hashlib
sys.path.insert(0,'tools/full')
from run import pins,cache
files = [Path(sys.argv[1])/f for f in ('frame','vert.spv','frag.spv')]
for p in files:
    if hashlib.sha256(p.read_bytes()).hexdigest()!=pins[p.name]:
        raise SystemExit('unexpected build: '+p.name)
for p in files:
    p.replace(cache/p.name)
PY
