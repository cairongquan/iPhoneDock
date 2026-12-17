#!/bin/sh
# Local J210 baseline only. No downloads or device access.
set -eu
cd "$(dirname "$0")/../.."
PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
base=build/touch/installed.dtb
fw=build/touch/out/lib/firmware/apple/dfrmtfw-j210-k1f1a-2.bin
verify() {
    hash=$(openssl dgst -sha256 "$1") || exit 1
    [ "${hash##* }" = "$2" ] || { echo "Unexpected SHA-256 for $1" >&2; exit 1; }
}
verify "$base" 3aae8afe5b22f49654926766d31e3cadbf4bfc16dc80d236c12af431b85032ae
verify "$fw" f712478bba062badcd146449f6dd30b05e62433b14e46d43027129d940a40528
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dtc -@ -I dts -O dtb -o "$tmp/touch.dtbo" tools/touch/j210-touch.dtso
dtb=$tmp/test.dtb
DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt" fdtoverlay -i "$base" -o "$dtb" "$tmp/touch.dtbo"
verify "$dtb" d951b611eeba2bfbb83cb438b54c2ef0f06e95b77185fa919657501083e2fc59
node=/soc/spi@23510c000/touchscreen@0
[ "$(fdtget -t s "$dtb" /aliases touchscreen0)" = "$node" ]
[ "$(fdtget -t s "$dtb" "$node" firmware-name)" = "${fw#*/lib/firmware/}" ]
compatible=$(fdtget -t s "$dtb" "$node" compatible)
[ "$compatible" = 'apple,j210-touchscreen apple,j171a-touchscreen' ]
primary=${compatible%% *}
grep -Fxq "alias spi:${primary#*,} apple_z2" tools/touch/j210-touch.conf
grep -Fq 'apple,j171a-touchscreen' build/touch/apple_z2.c
for rail in ana core; do
    target=touch-ana
    if [ "$rail" = core ]; then target=touch-ldo; fi
    expected=$(fdtget -tx "$dtb" "/soc/smc@23e400000/regulators/$target" phandle)
    [ "$(fdtget -tx "$dtb" "$node" "$rail-supply")" = "$expected" ]
done
echo 'OK J210 DTB reproduction, firmware, SPI alias mapping and supply references'
