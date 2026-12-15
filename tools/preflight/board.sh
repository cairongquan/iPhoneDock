#!/bin/sh
set -eu
sdk=${PICO_SDK_PATH:-build/pre/pico-sdk-2.2.0}
mkdir -p build/pre
arm-none-eabi-gcc -mcpu=cortex-m33 -mthumb -std=c11 -Wall -Werror -ffreestanding \
  -I"$sdk/src/boards/include" -I"$sdk/src/rp2350/hardware_regs/include" \
  -I"$sdk/lib/tinyusb/src" -c tools/preflight/board.c -o build/pre/board.o
arm-none-eabi-readelf -A build/pre/board.o |grep -E 'CPU|Thumb'
picotool version
ninja --version
lib="$PWD/build/pre/usr/arm-none-eabi"
flags="-mcpu=cortex-m33 -mthumb -march=armv8-m.main+fp+dsp -mfloat-abi=softfp -mcmse -isystem$lib/include -B$lib/lib/thumb/v8-m.main+fp/softfp/"
cmake -S tools/preflight/pico -B build/pre/examples -G Ninja \
  -DPICO_SDK_PATH="$(cd "$sdk" && pwd)" -Dpicotool_DIR="$(brew --prefix picotool)/lib/cmake/picotool" \
  -DCMAKE_C_FLAGS="$flags" -DCMAKE_CXX_FLAGS="$flags" -DCMAKE_ASM_FLAGS="$flags"
cmake --build build/pre/examples -j4
for target in led serial; do
  picotool info -a "build/pre/examples/$target.uf2" | grep -E 'target chip: +RP2350'
done
picotool info -a build/pre/examples/serial.uf2 |grep 'USB stdin / stdout'
