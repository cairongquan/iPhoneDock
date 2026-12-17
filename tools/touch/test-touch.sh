#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
tmp=$(cd "$tmp" && pwd -P)
sed 's|^sys=/sys$|sys=$PWD/sys|; s|^fw=.*|fw=$PWD/fw|' check.sh >"$tmp/check"
cd "$tmp"
tree=$tmp/sys/firmware/devicetree/base
node=/soc/spi@23510c000/touchscreen@0
dev=$tmp/sys/bus/spi/devices/spi0.0
mkdir -p "$tree/aliases" "$tree$node" "$tmp/sys/module/apple_z2"
expect() {
    code=0
    out=$(sh check) || code=$?
    [ "$code" = "$1" ] && echo "$out" | grep -qx "$2" || { echo "expected $1 $2, got $code $out"; exit 1; }
}
printf 'apple,other\000' >"$tree/compatible"
expect 2 WRONG_BOARD
printf 'apple,j210\000' >"$tree/compatible"
expect 3 TOUCH_TREE_MISSING
printf '%s\000' "$node" >"$tree/aliases/touchscreen0"
expect 6 TOUCH_SPI_MISSING
expect 6 'platform sio missing'
platform=$tmp/sys/bus/platform/devices/test
mkdir -p "$platform" "$tree/soc/dma-controller@236400000"
ln -s "$tree/soc/dma-controller@236400000" "$platform/of_node"
expect 6 'platform sio unbound'
mkdir "$platform/driver"
expect 6 'platform sio bound'
expect 6 'platform spi missing'
mkdir -p "$dev"
ln -s "$tree$node" "$dev/of_node"
echo spi:j210-touchscreen >"$dev/modalias"
cat >modprobe <<'MOCK'
#!/bin/sh
test "$*" = "-R spi:j210-touchscreen" && test -f resolved && echo apple_z2
MOCK
chmod +x modprobe
export PATH="$tmp:$PATH"
expect 4 SPI_ALIAS_UNRESOLVED
touch resolved
expect 4 SPI_ALIAS_RESOLVED
expect 4 TOUCH_UNBOUND
ln -s other "$dev/driver"
expect 7 WRONG_DRIVER
unlink "$dev/driver"
ln -s apple-z2 "$dev/driver"
expect 5 TOUCH_NO_EVENT
mkdir -p "$dev/input/input2/event4" "$dev/input/input3/event5"
expect 0 "input node event4"
expect 0 "input node event5"
echo 'OK board, alias lookup, binding, missing and multiple input nodes'

expect 0 SMC_I2CM1_LINK_NOT_CONFIRMED
pm="$tree/soc/power-management@23d200000/power-controller@88048"
smc="$tree/soc/smc@23e400000"
zone="$tmp/sys/class/thermal/thermal_zone3"
mkdir -p "$pm" "$smc" "$zone"
printf 'macsmc-battery' >"$zone/type"
echo disabled >"$zone/mode"
echo reference >"$pm/phandle"
cp "$pm/phandle" "$smc/power-domains"
expect 0 SMC_I2CM1_LINK_PRESENT
expect 0 BATTERY_THERMAL_DISABLED
echo 'OK domain link and thermal status'
