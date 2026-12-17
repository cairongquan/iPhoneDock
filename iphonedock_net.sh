#!/bin/sh
# Foreground only. Reverse SOCKS for the single Orchard USB host.
set -eu
d="$HOME/Library/Caches/orchard/private/ssh"
test "$(wc -l <"$d/known_hosts" | tr -d ' ')" = 1 || exit 1
alias_name=$(awk '{print $1}' "$d/known_hosts")
account=$(cat "$d/user")
case "$account" in ''|*[!a-zA-Z0-9_-]*|-*) exit 1;; esac
echo '保持此窗口打开，按 Ctrl+C 停止共享。连接后请完全退出并重新打开 iPad 左侧的 Firefox。'
exec /usr/bin/ssh -F /dev/null -NT -o BatchMode=yes -o IdentitiesOnly=yes \
    -o StrictHostKeyChecking=yes -o HostKeyAlias="$alias_name" \
    -o UserKnownHostsFile="$d/known_hosts" -o ConnectTimeout=5 \
    -o ServerAliveInterval=10 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes \
    -i "$d/id_ed25519" -R 127.0.0.1:18481 -l "$account" 172.16.42.1
