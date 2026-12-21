#!/bin/sh
# Run on J210 as the desktop user. Argument: unpacked Debian arm64 patchelf 0.18.0-1.4.
# Writes candidates only. Keep the original driver and ICD for rollback.
set -eu
umask 077
tool=$(realpath "$1")
cd "$HOME/.local/share/j210-gpu"
test "$(getconf PAGESIZE)" = 16384
test ! -e local229
test ! -e candidate.json
sha256sum -c --status <<'PINS'
8644ad46d2c658678dfe75131837ec09d09fc00f02ed96cd7f8b7dd6da82c2e4  icd.json
dd76333965ad14f348cdbefc9e91dabea03c05d8c225480e8f604c9c796465c7  libvulkan_asahi.so
PINS
mkdir local229
"$tool" --page-size 16384 --set-rpath '$ORIGIN/..' \
    --replace-needed libwayland-client.so.0 '$ORIGIN/../libwayland-client.so.0' \
    --output local229/libvulkan_asahi.so libvulkan_asahi.so
sed 's|libvulkan_asahi.so|local229/libvulkan_asahi.so|' icd.json > candidate.json
sha256sum -c <<'PINS'
fff29fea0875e4c321dcace030b4016c893f9cca942f2ab5015300472267aa0b  local229/libvulkan_asahi.so
9ef597442cd24f56281aab8a5af2af019ccd1c8ae8075e9a516137b4a0d708e3  candidate.json
PINS
