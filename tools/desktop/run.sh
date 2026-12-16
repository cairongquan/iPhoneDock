#!/bin/bash
set -eu
export LC_ALL=C
mkdir -p build/v034/trial/exchange
cp tools/desktop/elf_pages.py tools/desktop/{test,session}.sh build/v034/trial/exchange/
cd build/v034/trial
clang -fobjc-arc -framework Foundation -framework Virtualization ../../../tools/arm64-lab/launch.m -o launcher
codesign -f -s - --entitlements ../../v031/local.plist launcher
cp ../exchange/vmlinuz Image
cp ../exchange/initrd initrd
# APFS clone per boot. Never reuse a previous test disk or its capture.
rm -f trial.img exchange/screen.xwd exchange/versions.tsv
cp -c ../exchange/root.img trial.img
/usr/bin/python3 - <<'PY'
import subprocess
with open('console.log','wb') as out:
    subprocess.run(['./launcher','desktop'],stdin=subprocess.DEVNULL,stdout=out,stderr=subprocess.STDOUT,timeout=150,check=True)
PY
if grep -q "Kernel panic" console.log; then exit 1; fi
for mark in LAB_ELF_16K LAB_INPUT_OK LAB_GL_FRAMES_CHANGED DESKTOP_VERIFIED; do grep -q "$mark" console.log; done
grep -E 'LAB_|^OpenGL|^DESKTOP_' console.log
node ../../../tools/desktop/screenshot.mjs exchange/screen.xwd desktop.png
