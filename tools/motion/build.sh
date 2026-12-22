#!/bin/sh
set -eu
prefix=${1:-/usr}
gen() {
    xml=$prefix/share/wayland-protocols/stable/$1/$1.xml
    "$prefix/bin/wayland-scanner" client-header "$xml" "$2.h"
    "$prefix/bin/wayland-scanner" private-code "$xml" "$2.c"
}
gen xdg-shell xdg
gen presentation-time feedback
cc -Wall -Werror -O2 -I"$prefix/include" slide.c xdg.c feedback.c -lm -l:libwayland-client.so.0 -o slide
cc -Wall -Werror -O2 -shared -fPIC egl-timing.c -ldl -pthread -o egl-timing.so
cc -Wall -Werror -O2 -shared -fPIC xfwm-damage-upload.c -l:libGL.so.1 -l:libX11.so.6 -l:libXdamage.so.1 -l:libXfixes.so.3 -o xfwm-damage-upload.so
