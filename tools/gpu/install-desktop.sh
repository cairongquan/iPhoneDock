#!/bin/sh
# Restore the familiar XFCE desktop on a running J210 (Wi-Fi SSH).
# GPU firmware boot remains: ./iphonedock_test.sh gpu
set -eu
cd "$(dirname "$0")/../.."
host="${J210_SSH_HOST:-192.168.2.56}"
user="${J210_SSH_USER:-tablet}"
key="${J210_SSH_KEY:-$HOME/Library/Caches/orchard/private/ssh/id_ed25519}"
pass_file="${J210_PASS_FILE:-diagnostics/j210-install/password}"
test -f "$key"
test -f "$pass_file"
test -f tools/gpu/restore-xfce-desktop.sh
ssh_opts='-F /dev/null -o ConnectTimeout=20 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o IdentitiesOnly=yes'
# shellcheck disable=SC2086
scp $ssh_opts -i "$key" tools/gpu/restore-xfce-desktop.sh "$user@$host:/tmp/restore-xfce-desktop.sh"
pass=$(head -n1 "$pass_file")
# shellcheck disable=SC2086
ssh $ssh_opts -i "$key" "$user@$host" "printf '%s\n' '$pass' | sudo -S -p '' bash /tmp/restore-xfce-desktop.sh"
echo "XFCE desktop restore finished on $host"
