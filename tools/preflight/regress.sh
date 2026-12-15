#!/bin/sh
# Rebuild from the verified offline cache. Ends with SSH disabled.
set -eu
t=$(mktemp -d)
trap 'rm -f "$t"/client "$t"/client.pub; rmdir "$t"' EXIT
ssh-keygen -q -t ed25519 -N '' -f "$t/client"
export J210_PUBLIC_KEY="$t/client.pub"
for mode in keyed default; do
 if [ "$mode" = default ];then unset J210_PUBLIC_KEY; fi
 sh tools/arm64-lab/build.sh candidate
 /usr/bin/python3 tools/j210-recovery/verify.py
done
