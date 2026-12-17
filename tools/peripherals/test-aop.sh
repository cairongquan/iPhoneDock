#!/bin/sh
# Offline only. All generated trees are temporary.
set -eu
cd "$(dirname "$0")/../.."
export LC_ALL=C
export PATH="$PWD/build/t03/bin:$PWD/build/t03/dtc-1.7.2:$PATH"
export DYLD_LIBRARY_PATH="$PWD/build/t03/dtc-1.7.2/libfdt"
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
base=build/touch/j210-smc-test.dtb
echo "b8f7bfc611f8b6158cc092c7e8562b7d83fe068cb334b9a9d99ee70c02def27a  $base"|shasum -a 256 -c -
dtc -@ -I dts -O dtb -o "$d/aop.dtbo" tools/peripherals/j210-aop-lab.dtso
fdtoverlay -i "$base" -o "$d/test" "$d/aop.dtbo"
p=/soc/aop@24a400000
test "$(fdtget "$base" "$p" status)" = disabled
test "$(fdtget "$d/test" "$p" status)" = okay
test "$(fdtget "$d/test" /aliases aop)" = "$p"
test "$(fdtget "$d/test" "$p" firmware-name)" = apple/aop-ipad11.bin
test "$(fdtget -tu "$d/test" "$p" apple,aop-memory-alignment)" = 128
test "$(fdtget "$d/test" "$p/accel" compatible)" = apple,t8010-aop-accel
for file in "$base" "$d/test";do
 dtc -qqq -s -I dtb -O dts "$file" | sed -E '/^[[:blank:]]*(aop = "\/soc\/aop@24a400000";|apple,aop-memory-alignment = <0x80>;|firmware-name = "apple\/aop-ipad11.bin";)/d; /aop@24a400000 \{/,/^\t\t};/s/status = "okay";/status = "disabled";/' > "$d/$(basename "$file").dts"
done
cmp "$d/$(basename "$base").dts" "$d/test.dts"
echo 'PASS isolated AOP overlay and preserved base tree'
