#!/bin/sh
# Inside Debian. Read-only. No event contents, calibration data or raw logs.
set -eu
sys=/sys
fw=/lib/firmware/apple/dfrmtfw-j210-k1f1a-2.bin
tree=$sys/firmware/devicetree/base
tr '\000' '\n' < "$tree/compatible" | grep -qx apple,j210 || { echo WRONG_BOARD; exit 2; }
node=/soc/spi@23510c000/touchscreen@0
if [ ! -r "$tree/aliases/touchscreen0" ] || [ "$(tr -d '\000' < "$tree/aliases/touchscreen0")" != "$node" ]; then
    echo TOUCH_TREE_MISSING
    exit 3
fi
echo TOUCH_TREE_PRESENT
for pair in sio:dma-controller@236400000 spi:spi@23510c000; do
    state=missing
    for device in "$sys"/bus/platform/devices/*; do
        [ -L "$device/of_node" ] || continue
        [ "$(readlink -f "$device/of_node")" = "$tree/soc/${pair#*:}" ] || continue
        state=unbound
        if [ -d "$device/driver" ]; then state=bound; fi
        break
    done
    echo "platform ${pair%%:*} $state"
done
for prop in apple,z2-cal-blob apple,z2-display-offset-cal-blob apple,z2-firefly-cal-blob apple,z2-firefly-p100-cal-blob; do
    if [ -s "$tree$node/$prop" ]; then echo "$prop present"; else echo "$prop absent"; fi
done
if [ ! -r "$fw" ]; then
    echo ROOT_FW_UNAVAILABLE
elif ! command -v sha256sum >/dev/null; then
    echo ROOT_FW_UNCHECKED
elif printf '%s  %s\n' f712478bba062badcd146449f6dd30b05e62433b14e46d43027129d940a40528 "$fw" | sha256sum -c - >/dev/null 2>&1; then
    echo ROOT_FW_VERIFIED
else
    echo ROOT_FW_CHECK_FAILED
fi
if [ -d "$sys/module/apple_z2" ]; then echo Z2_LOADED; else echo Z2_NOT_LOADED; fi
for dev in "$sys"/bus/spi/devices/*; do
    [ "$(readlink -f "$dev/of_node")" = "$tree$node" ] || continue
    if [ ! -r "$dev/modalias" ] || [ "$(cat "$dev/modalias")" != spi:j210-touchscreen ]; then
        echo SPI_ALIAS_UNEXPECTED
    elif ! command -v modprobe >/dev/null; then
        echo SPI_ALIAS_UNCHECKED
    elif modprobe -R spi:j210-touchscreen 2>/dev/null | grep -qx 'apple[_-]z2'; then
        echo SPI_ALIAS_RESOLVED
    else
        echo SPI_ALIAS_UNRESOLVED
    fi
    [ -L "$dev/driver" ] || { echo TOUCH_UNBOUND; exit 4; }
    [ "$(basename "$(readlink "$dev/driver")")" = apple-z2 ] || { echo WRONG_DRIVER; exit 7; }
    echo Z2_BOUND
    found=0
    for event in "$dev"/input/input*/event*; do
        [ -d "$event" ] || continue
        found=1
        echo "input node $(basename "$event")"
    done
    [ "$found" = 1 ] && exit 0
    echo TOUCH_NO_EVENT
    exit 5
done
echo TOUCH_SPI_MISSING
exit 6
