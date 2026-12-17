#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
base=build/touch/candidate.dtb
out=build/touch/j210-smc-test.dtb
echo "d951b611eeba2bfbb83cb438b54c2ef0f06e95b77185fa919657501083e2fc59  $base" | sha256sum -c -
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dtc -@ -I dts -O dtb -o "$tmp/domain.dtbo" tools/touch/j210-smc-test.dtso
DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt" fdtoverlay -i "$base" -o "$tmp/new.dtb" "$tmp/domain.dtbo"
domain=$(fdtget "$base" /__symbols__ ps_smc_i2cm1)
test "$(fdtget "$base" "$domain" label)" = smc-i2cm1
ref=$(fdtget -tx "$base" "$domain" phandle)
test "$(fdtget -tx "$tmp/new.dtb" /soc/smc@23e400000 power-domains)" = "$ref"
dtc -qqq -s -I dtb -O dts "$base" >"$tmp/base"
dtc -qqq -s -I dtb -O dts "$tmp/new.dtb" >"$tmp/test"
diff -U0 "$tmp/base" "$tmp/test" >"$tmp/diff" || test "$?" = 1
tail -n +4 "$tmp/diff"
test "$(tail -n +4 "$tmp/diff" | tr -d '[:space:]')" = "+power-domains=<0x$ref>;"
cp "$tmp/new.dtb" "$out"
sha256sum "$out"
