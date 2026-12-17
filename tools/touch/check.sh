#!/bin/sh
# Run inside Debian. Emit only touch indicators, no raw input or calibration.
set -eu
tree=/sys/firmware/devicetree/base
tr '\000' '\n' < "$tree/compatible" | grep -qx apple,j210 || { echo WRONG_BOARD; exit 2; }
node=/soc/spi@23510c000/touchscreen@0
if [ ! -r "$tree/aliases/touchscreen0" ] || [ "$(tr -d '\000' < "$tree/aliases/touchscreen0")" != "$node" ]; then
    echo TOUCH_TREE_MISSING
    exit 3
fi
echo TOUCH_TREE_PRESENT
for prop in apple,z2-cal-blob apple,z2-display-offset-cal-blob apple,z2-firefly-cal-blob apple,z2-firefly-p100-cal-blob; do
    if [ -s "$tree$node/$prop" ]; then echo "$prop present"; else echo "$prop absent"; fi
done
if [ -d /sys/module/apple_z2 ]; then echo Z2_LOADED; else echo Z2_NOT_LOADED; fi
if [ "$(id -u)" = 0 ]; then
    dmesg | awk '/macsmc .*Command timed out/ && !seen++ {print substr($0,1,15),"SMC first timeout"} /apple-z2|J210 touch early module|input: .*Touchscreen/ {print}' |head -30
fi
for dev in /sys/bus/spi/devices/*; do
    [ "$(readlink -f "$dev/of_node")" = "$tree$node" ] || continue
    [ -L "$dev/driver" ] || { echo TOUCH_UNBOUND; exit 4; }
    echo "bound $(basename "$(readlink "$dev/driver")")"
    for event in "$dev"/input/input*/event*; do
        [ -d "$event" ] || continue
        echo "touch device $(basename "$event")"
        exit 0
    done
    echo TOUCH_NO_EVENT
    exit 5
done
echo TOUCH_SPI_MISSING
exit 6
