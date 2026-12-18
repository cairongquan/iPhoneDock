#!/bin/sh
# Synthetic sources only. Fail if a requested encoder is unavailable.
set -eu
out=${1:-build/perf/clips}
mkdir -p "$out"
for pair in h264:libx264 hevc:libx265 vp9:libvpx-vp9; do
    codec=${pair%:*}
    for rate in 30 60; do
        case "$codec" in
            h264) set -- -preset veryfast ;;
            hevc) set -- -preset ultrafast -x265-params pools=2:log-level=error ;;
            vp9) set -- -deadline realtime -cpu-used 6 -row-mt 1 ;;
        esac
        ffmpeg -nostdin -loglevel error -n -f lavfi -i "testsrc2=size=1920x1080:rate=$rate" \
          -frames:v "$((rate*5))" -an -pix_fmt yuv420p -c:v "${pair#*:}" -threads 4 "$@" \
          -g "$rate" -b:v 6M "$out/$codec-1080p$rate.mkv"
    done
done
