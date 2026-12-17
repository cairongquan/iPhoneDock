#!/bin/sh
set -eu
cd -P "$(dirname "$0")"
launcher=diagnostics/orchard-patched/orchard
entry=j210-touch-v2
log=diagnostics/j210-install/launch-touch-v2.log
if [ "$#" -ne 0 ]; then echo "用法：./iphonedock_touch_v2.sh" >&2; exit 2; fi
if [ ! -x "$launcher" ]; then echo "找不到可执行的本地启动器 $launcher" >&2; exit 1; fi
umask 077
mkdir -p diagnostics/j210-install
printf '横屏触摸验证版 · %s\n日志 %s\n' "$entry" "$log"
exec "$launcher" launch --entry "$entry" --wait 0 --log "$log"
