#!/bin/sh
# Build a local ORCHARD_DATA tree with J210 GFX enabled. Never touches the live cache.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
src="${ORCHARD_DATA_SRC:-$HOME/Library/Caches/orchard/data/current}"
out="${1:-diagnostics/orchard-data-gpu}"
test -f "$src/devices/j210/boot.json"
test -f tools/gpu/gfx-fragment.json
rm -rf "$out"
mkdir -p "$out"
cp -R "$src/." "$out/"
/usr/bin/python3 tools/gpu/patch_boot.py "$out/devices/j210/boot.json" -o "$out/devices/j210/boot.json"
/usr/bin/python3 tools/gpu/patch_boot.py "$out/devices/j210/boot.json" --check
if [ -f "$out/devices/j211/boot.json" ]; then
  /usr/bin/python3 tools/gpu/patch_boot.py "$out/devices/j211/boot.json" -o "$out/devices/j211/boot.json"
  /usr/bin/python3 tools/gpu/patch_boot.py "$out/devices/j211/boot.json" --check
fi
echo "ORCHARD_DATA=$PWD/$out"
echo "启动（需 DFU 与机主确认）:"
echo "  ./iphonedock_test.sh gpu"
echo "进系统后若桌面未就绪:"
echo "  sh tools/gpu/install-desktop.sh"
