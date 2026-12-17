#!/bin/sh
# On the Mac: emit a self-contained read-only probe for Debian over stdin.
set -eu
cd "$(dirname "$0")"
cat <<'PROBE'
set -eu
export LC_ALL=C
tr '\000' '\n' </sys/firmware/devicetree/base/compatible | grep -qx apple,j210 || exit 2
echo "kernel $(uname -r)"
for name in macsmc-battery macsmc-ac; do
    if [ -d "/sys/class/power_supply/$name" ]; then echo "$name registered"; fi
done
read -r start rest </proc/uptime
{
    echo 'sample 1'
    cat /proc/interrupts
    sleep 10
    echo 'sample 2'
    cat /proc/interrupts
} | awk '
PROBE
cat irq.awk
cat <<'PROBE'
'
read -r stop rest </proc/uptime
echo "window_uptime $start $stop"
# Timestamp comparison is approximate. Keep the tablet awake during collection.
kernel_log() {
    if command -v journalctl >/dev/null && journalctl -b -k -n 1 -q --no-pager -o short-monotonic | grep -q '^\['; then
        journalctl -b -k -q --no-pager -o short-monotonic
    else
        dmesg
    fi
}
kernel_log | awk -v start="$start" -v stop="$stop" '
PROBE
cat smc.awk
echo "'"
# Keep SMC results even when the default tree has no touch node.
echo '('
cat check.sh
echo ') || echo "touch_check_exit=$?"'
