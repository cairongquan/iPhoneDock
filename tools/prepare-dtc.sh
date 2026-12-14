#!/bin/sh
# Local macOS build. No global installation or changes to PATH.
set -eu
export LC_ALL=C
cd "$(dirname "$0")/.."
dest=build/t03
mkdir -p "$dest"
cd "$dest"
archive=dtc-1.7.2.tar.xz
if [ ! -f "$archive" ]; then
  curl -fLsS --connect-timeout 15 --max-time 90 --retry 2 \
    "https://mirrors.edge.kernel.org/pub/software/utils/dtc/$archive" -o "$archive.part"
  mv "$archive.part" "$archive"
fi
echo "92d8ca769805ae1f176204230438fe52808f4e1c7944053c9eec0e649b237539  $archive" | shasum -a 256 --check
work=$(mktemp -d ./dtc-src.XXXXXX)
tar -xf "$archive" -C "$work"
(
  cd "$work/dtc-1.7.2"
  make -j4 NO_PYTHON=1 NO_YAML=1 CC=clang localver_scm= \
    EXTRA_CFLAGS="-Wno-error=unknown-warning-option -Wno-error=sign-compare" \
    dtc fdtget.o libfdt/libfdt.a
  clang -o fdtget fdtget.o util.o libfdt/libfdt.a
  ./dtc -v
  ./fdtget -V
)
mkdir -p bin
cp "$work/dtc-1.7.2/dtc" "$work/dtc-1.7.2/fdtget" bin/
