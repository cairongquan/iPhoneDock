#!/bin/sh
# Six repeats, stream copy, no quality changes.
set -eu
dir=${1:-build/perf/clips}
for codec in h264 hevc vp9; do
    case $codec in
      h264) set -- -tag:v avc1; ext=mp4 ;;
      hevc) set -- -tag:v hvc1; ext=mp4 ;;
      vp9) set --; ext=webm ;;
    esac
    for rate in 30 60; do
        base="$dir/$codec-1080p$rate"
        ffmpeg -v error -nostdin -n -stream_loop 5 -i "$base.mkv" -map 0:v:0 -c copy "$@" "$base.$ext"
        frames=$(ffprobe -v error -count_packets -select_streams v:0 -show_entries stream=nb_read_packets -of csv=p=0 "$base.$ext")
        test "$frames" = "$((rate*30))"
        echo "$codec $rate fps $frames packets"
    done
done
