#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(awk -f smc.awk <<'LOG'
[    2.337000] macsmc controller: Command timed out (724c443500041011)
[    2.850000] macsmc controller: Failed to send command
[    3.362000] macsmc controller: Failed to send command
[    3.363000] power_supply macsmc-ac: driver failed to report 'online' property: -110
[    4.000000] apple-z2 spi0.0: analog supply enable failed
LOG
)
for expected in 'reply_timeout write rLD5' 'count send_failure 2' 'count ac_timeout 1' 'count analog_failure 1'; do
    echo "$out" | grep -Fq "$expected"
done
test "$(echo 'macsmc controller: Command timed out (deadbeef00000010)' | awk -f smc.awk | head -1)" = "unknown reply_timeout unclassified"
if awk -f smc.awk </dev/null; then exit 1; else test "$?" = 2; fi
echo 'OK smc fixtures'
sh observe.sh | sh -n
sample() {
    echo "sample $1"
    echo ' CPU0 CPU1'
    echo " 52: 12 $2 AIC 256 Level 23e408000.mbox-recv"
    echo ' 51: 0 0 AIC 253 Level 23e408000.mbox-send'
    echo ' 54: 78 90 AIC 258 Level 277408000.mbox-recv'
}
irqs=$({ sample 1 3; sample 2 8; } | awk -f irq.awk)
test "$irqs" = "recv IRQ_DELTA 5
send IRQ_DELTA 0"
sample 1 4 | awk -f irq.awk | grep -q 'recv IRQ_UNAVAILABLE'
out=$(awk -v start=10 -v stop=20 -f smc.awk <<'LOG'
[    2.100] macsmc controller: Command timed out (4348495300041010)
[   11.120] macsmc controller: Command timed out (724c443500041011)
[   15.120] macsmc controller: Failed to send command
[   21.120] macsmc controller: Failed to send command
LOG
)
for expected in 'reply_timeout read CHIS' 'rail_reply_timeout write rLD5' 'window_count send_failure 1' 'count send_failure 2'; do
    echo "$out" | grep -Fq "$expected"
done
echo 'OK IRQ and window fixtures'
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp"/fake/firmware/devicetree/base
ln -s "$tmp/compatible" "$tmp"/fake/firmware/devicetree/base/compatible
printf 'apple,j210\000apple,t8020\000' >"$tmp/compatible"
sample 1 3 | tail -n +2 >"$tmp/interrupts"
echo '10.00 0' >"$tmp/uptime"
{
    echo 'journalctl() { echo "[    2.337000] host kernel: macsmc 23e400000.smc: Command timed out (4348495300041010)"
echo "[   13.300000] host kernel: macsmc 23e400000.smc: Failed to send command"
echo "[   14.000000] secret-sentinel"; }'
    sh observe.sh | sed 's|/sys/firmware/devicetree/base/compatible|compatible|g; s|/proc/interrupts|interrupts|g; s|/proc/uptime|uptime|g; s|/sys/class/power_supply|supply|g; s|^sys=/sys$|sys=fake|; s|sleep 10|echo "20.00 0" >uptime|'
} >"$tmp/probe"
out=$(cd "$tmp" && sh probe)
echo "$out" | grep -q 'window_count send_failure 1'
echo "$out" | grep -q 'recv IRQ_DELTA 0'
echo "$out" | grep -q 'touch_check_exit=3'
case "$out" in *secret-sentinel*) exit 1;; esac
printf 'apple,other\000' >"$tmp/compatible"
if (cd "$tmp" && sh probe); then exit 1; else test "$?" = 2; fi
echo "OK simulated probe and board guard"
cpu_case=$(printf 'sample 1\n CPU2 CPU3\n 15: 1 2 AIC 256 Level 23e408000.mbox-recv\nsample 2\n CPU2   CPU3\n 15: 4 5 AIC 256 Level 23e408000.mbox-recv\n')
echo "$cpu_case" | awk -f irq.awk | grep -q 'recv IRQ_DELTA 6'
echo "$cpu_case" | sed '5s/CPU3/CPU4/' | awk -f irq.awk | grep -q 'recv IRQ_UNAVAILABLE'
echo 'OK nonzero CPU index and topology changes'
out=$(awk -f smc.awk <<'LOG'
[  1.300] apple-z2 spi0.0: unable to get analog supply
[  1.400] macsmc controller: Failed to send command phase=send rc=-110 op=11 key=rLD5 id=4
[  1.500] macsmc controller: Command timed out phase=reply rc=-110 op=10 key=CHCE id=7
[  1.600] macsmc controller: Command timed out phase=reply rc=-110 op=10 key=hidden id=9
LOG
)
for expected in 'rail_send_failure write rLD5 rc=-110' 'reply_timeout read CHCE rc=-110' 'count reply_timeout 2' 'count analog_lookup_failure 1'; do
    echo "$out" | grep -Fq "$expected"
done
case "$out" in *hidden*) exit 1;; esac
echo 'OK candidate SMC format and regulator lookup'
echo '[    1.024533] macsmc controller: Command timed out (4230415400025010)' | awk -f smc.awk | grep -q 'reply_timeout read B0AT'
echo 'OK J210 battery temperature read'
