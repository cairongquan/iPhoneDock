#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
set -- ./*.sh
test "$#" = 2
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
mkdir -p "$d/tools/launch" "$d/diagnostics/orchard-patched"
cp iphonedock*.sh "$d"
cp tools/launch/dispatch tools/launch/proxy "$d/tools/launch"
echo 'echo net' > "$d/tools/launch/share-usb"
mock=$d/diagnostics/orchard-patched/orchard
if "$d/iphonedock.sh" 2>/dev/null; then exit 1; fi
printf '%s\n' '#!/bin/sh' 'echo "${ORCHARD_DATA-unset}" > mock-data' 'echo "$*"' > "$mock"
chmod +x "$mock"
check() {
    entry=$1; log=$2; shift 2
    test "$("$@" | tail -1)" = "launch --entry $entry --wait 0 --log diagnostics/j210-install/launch-$log.log"
}
a=$d/iphonedock.sh
b=$d/iphonedock_test.sh
check debian-22a31a18-7.3.0-rc1-orchard-apple-16k relaunch "$a"
check j210-wifi-power wifi-power "$b"
check j210-wifi-power wifi-power "$b" wifi-power
check j210-wifi-test wifi-test "$b" wifi
check j210-touch-v2 touch-v2 "$b" touch-v2
check j210-smc-test smc-test "$b" smc
check j210-touch-test touch-test "$b" touch
mkdir -p "$d/diagnostics/orchard-data-gpu/devices/j210"
: > "$d/diagnostics/orchard-data-gpu/devices/j210/boot.json"
rm -f "$d/mock-data"
if "$b" gpu 2>"$d/refusal"; then exit 1; fi
grep -q '黑屏' "$d/refusal"
test ! -e "$d/mock-data"
if "$a" gpu-test 2>/dev/null; then exit 1; fi
cp tools/launch/gfx-data.mjs "$d/tools/launch/"
if HOME="$d" "$b" gpu-test >/dev/null 2>&1; then exit 1; fi
test ! -e "$d/mock-data"
test -z "$(find "$d/diagnostics" -name 'gfx-test.*')"
# Simulate a prepared cache without requiring firmware on a clean checkout.
echo 'import {mkdirSync} from "node:fs"; mkdirSync(process.argv[2])' > "$d/tools/launch/gfx-data.mjs"
log="$d/diagnostics/j210-install/launch-gpu-test.log"
printf '%s\n' 'ibss: Sending the GFX firmware' 'launcher: start command sent for j210-wifi-power' > "$log"
# A stale good run and a fresh ordinary run must not pass.
cat > "$mock" <<'MOCK'
#!/bin/sh
set -eu
test "$*" = 'launch --entry j210-wifi-power --wait 0 --log diagnostics/j210-install/launch-gpu-test.log'
test -d "$ORCHARD_DATA"
echo "$ORCHARD_DATA" > mock-data
echo 'Run log, test' >> "$7"
if [ "${SEND_GFX:-}" = yes ]; then echo 'ibss: Sending the GFX firmware' >> "$7"; fi
echo 'launcher: start command sent for j210-wifi-power' >> "$7"
MOCK
rc=0
"$b" gpu-test > "$d/result" 2>&1 || rc=$?
test "$rc" = 3
grep -q '未核实' "$d/result"
SEND_GFX=yes "$b" gpu-test > "$d/result"
grep -q '已记录本次 GFX' "$d/result"
mkdir -p "$d/tools/full"
echo 'import sys; print("mode",sys.argv[1])' > "$d/tools/full/run.py"
sed -e s/j210-wifi-power/j210-full/g -e s/launch-gpu-test/launch-full/g "$mock" > "$mock.new"
cat "$mock.new" > "$mock"
"$b" online > "$d/result"
grep -qx 'mode online' "$d/result"
"$b" workspace > "$d/result"
grep -qx 'mode workspace' "$d/result"
if "$a" workspace 2>/dev/null; then exit 1; fi
if "$a" online 2>/dev/null; then exit 1; fi
SEND_GFX=yes "$b" full > "$d/result"
grep -q '^mode boot$' "$d/result"
if "$b" full > "$d/result" 2>&1; then exit 1; fi
if grep -q '^mode boot$' "$d/result"; then exit 1; fi
if "$a" gpu-dma 2>/dev/null; then exit 1; fi
sed -e s/j210-full/j210-gpu-dma/g -e s/launch-full/launch-gpu-dma/g "$mock" > "$mock.new"
cat "$mock.new" > "$mock"
SEND_GFX=yes "$b" gpu-dma > "$d/result"
grep -qx 'mode boot' "$d/result"
if "$b" gpu-dma > "$d/result" 2>&1; then exit 1; fi
if grep -q '^mode boot$' "$d/result"; then exit 1; fi
stage_path=$(cat "$d/mock-data")
case "$stage_path" in */diagnostics/gfx-test.*/data) ;; *) exit 1 ;; esac
test ! -e "$stage_path"
printf '%s\n' '#!/bin/sh' 'echo "${ORCHARD_DATA-unset}" > mock-data' 'echo "$*"' > "$mock"
ORCHARD_DATA=stale check j210-wifi-power wifi-power "$b" wifi-power
test "$(cat "$d/mock-data")" = unset
for script in "$a" "$b";do
    test "$("$script" --net)" = net
    "$script" --help >/dev/null
    if "$script" --net extra 2>/dev/null || "$script" unknown 2>/dev/null; then exit 1; fi
done
if "$a" smc 2>/dev/null; then exit 1; fi
if "$a" usb-host-dtb 2>/dev/null; then exit 1; fi
if "$a" usb-client 2>/dev/null; then exit 1; fi
echo 'PASS two entry points, defaults, fallbacks and isolated network action'
(
    unset HTTPS_PROXY https_proxy ALL_PROXY all_proxy NO_PROXY no_proxy
    . ./tools/launch/proxy
    sample(){ printf 'HTTPSEnable : %s\nHTTPSProxy : %s\nHTTPSPort : 7890\n' "$1" "$2"; }
    sample 0 127.0.0.1 > "$d/sample"
    use_local_https_proxy < "$d/sample"
    test -z "${HTTPS_PROXY:-}"
    sample 1 192.0.2.1 > "$d/sample"
    use_local_https_proxy < "$d/sample"
    test -z "${HTTPS_PROXY:-}"
    sample 1 127.0.0.1 > "$d/sample"
    use_local_https_proxy < "$d/sample"
    test "$HTTPS_PROXY" = http://127.0.0.1:7890
    test "$NO_PROXY" = localhost,127.0.0.1,::1,172.16.42.1
    HTTPS_PROXY=override
    use_local_https_proxy < "$d/sample"
    test "$HTTPS_PROXY" = override
)
echo 'PASS proxy scope and override'
# Desktop reconnect must never fall through to a second launch.
mkdir -p "$d/bin"
cat > "$d/bin/ioreg" <<'MOCK'
#!/bin/sh
echo "${USB_DEVICE:-DFU Mode}"
MOCK
chmod +x "$d/bin/ioreg"
cat > "$d/tools/full/desktop.py" <<'PY'
import sys,os
print('desktop',sys.argv[1])
if sys.argv[1]=='online':
    sys.exit(int(os.getenv('ONLINE_RC','0')))
if sys.argv[1]=='reachable':
    sys.exit(0 if os.getenv('WIFI_OK')=='1' else 1)
PY
rm -f "$d/mock-data"
USB_DEVICE='Debian GNU/Linux@1' PATH="$d/bin:$PATH" "$a" desktop > "$d/result"
grep -qx 'desktop online' "$d/result"
if ONLINE_RC=3 USB_DEVICE='Debian GNU/Linux@1' PATH="$d/bin:$PATH" "$a" desktop > "$d/result"; then exit 1; fi
test ! -e "$d/mock-data"
rm -f "$d/mock-data"
WIFI_OK=1 PATH="$d/bin:$PATH" "$a" desktop > "$d/result"
grep -qx 'desktop online' "$d/result"
test ! -e "$d/mock-data"
if "$b" desktop >/dev/null 2>&1; then exit 1; fi
cat > "$mock" <<'MOCK'
#!/bin/sh
set -eu
test "$*" = 'launch --entry j210-usb-client --wait 0 --log diagnostics/j210-install/launch-desktop.log'
test -d "$ORCHARD_DATA"
echo 'Run log, test' >> "$7"
if [ "${SEND_GFX:-}" = yes ]; then echo 'ibss: Sending the GFX firmware' >> "$7"; fi
echo 'launcher: start command sent for j210-usb-client' >> "$7"
MOCK
SEND_GFX=yes PATH="$d/bin:$PATH" "$a" desktop > "$d/result"
tail -n 1 "$d/result" | grep -qx 'desktop boot'
grep -q 'client 选择内核' "$d/result"
if grep -q '^mode ' "$d/result"; then exit 1; fi
if PATH="$d/bin:$PATH" "$a" desktop > "$d/result" 2>&1; then exit 1; fi
if grep -q '^desktop boot' "$d/result"; then exit 1; fi
echo 'PASS desktop reconnect, no relaunch, GFX evidence and no full suite'
mkdir -p "$d/tools/peripherals"
echo 'print("observe boot")' > "$d/tools/peripherals/usb-host-dtb-boot.py"
sed -e s/j210-usb-client/j210-usb-host-dtb/g -e s/launch-desktop/launch-usb-host-dtb/g "$mock" > "$mock.new"
cat "$mock.new" > "$mock"
rm -f "$d/mock-data"
SEND_GFX=yes "$b" usb-host-dtb > "$d/result"
grep -qx 'observe boot' "$d/result"
if "$b" usb-host-dtb > "$d/result" 2>&1; then exit 1; fi
if grep -q '^observe boot' "$d/result"; then exit 1; fi
echo 'PASS usb-host-dtb launch waits for GFX evidence then observes over Wi-Fi'
echo 'print("observe client")' > "$d/tools/peripherals/usb-client-boot.py"
sed -e s/j210-usb-host-dtb/j210-usb-client/g -e s/launch-usb-host-dtb/launch-usb-client/g "$mock" > "$mock.new"
cat "$mock.new" > "$mock"
rm -f "$d/mock-data"
SEND_GFX=yes "$b" usb-client > "$d/result"
grep -qx 'observe client' "$d/result"
if "$b" usb-client > "$d/result" 2>&1; then exit 1; fi
if grep -q '^observe client' "$d/result"; then exit 1; fi
echo 'PASS usb-client launch waits for GFX evidence then observes over Wi-Fi'
