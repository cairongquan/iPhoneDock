#!/bin/sh
# J210 only, in a fresh private directory containing the probes and compiled slide.
# Optional PATH prefix for the unpacked, checksum-verified Xvfb.
set -eu
umask 077
ulimit -c 0
grep -aq apple,j210 /proc/device-tree/compatible
: "${XDG_RUNTIME_DIR:?missing runtime directory}"
export J210_VIRTUAL=1
gpu="$HOME/.local/share/j210-gpu/gpu-session.py"
for mode in --full --shared --eager --shared --full --eager --clip --shared --clip; do
    xvfb-run -a -s '-screen 0 1536x2048x24 -nolisten tcp -noreset' \
        timeout 25 python3 -B "$gpu" run python3 -B layers.py "$mode"
done
xvfb-run -a -s '-screen 0 2048x1536x24 -nolisten tcp -noreset' python3 -B measure.py
