#!/bin/sh
# ABI forwarding test on Linux ARM64, without a display or GPU.
set -eu
cd "$(dirname "$0")"
test "$(uname -m)" = aarch64
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cc -Wall -Werror -O2 -shared -fPIC egl-timing.c -ldl -pthread -o "$work/egl-timing.so"
cc -Wall -Werror -O2 -shared -fPIC -Wl,-Bsymbolic -DFAKE_LIBRARY test-timing.c -o "$work/libtiming-stub.so"
cc -Wall -Werror -O2 test-timing.c -L"$work" -ltiming-stub -Wl,-rpath,"$work" -o "$work/test"
LD_PRELOAD="$work/egl-timing.so" "$work/test" 2>"$work/results"
test "$(grep -c '^EGL_TIMING_SAMPLE ' "$work/results")" = 10
echo 'PASS 10 timing calls preserve arguments, return values and procedure lookups'
