#!/bin/sh
set -eu
root=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export XDG_CONFIG_HOME="$tmp" PATH="$tmp:$PATH"
cat > "$tmp/xrandr" <<'END'
#!/bin/sh
if [ "$1" = --current ]; then
 echo "None-1 connected 2048x1536+0+0 ${ROT:-normal} (normal left inverted right x axis y axis)"
else
 echo "$4" >> "$XDG_CONFIG_HOME/outputs"
fi
END
cat > "$tmp/xinput" <<'END'
#!/bin/sh
if [ "$1" = set-prop ]; then
 shift 3
 echo "$*" > "$XDG_CONFIG_HOME/matrix"
 if [ "${FAIL:-0}" = 1 ] && [ "$1" = 0 ]; then exit 1; fi
fi
END
chmod +x "$tmp/xinput" "$tmp/xrandr"
run_screen() { sh "$root/j210-screen.sh" cycle; }
run_screen
test "$(cat "$tmp/matrix")" = '0 1 0 -1 0 1 0 0 1'
ROT=right run_screen
test "$(cat "$tmp/matrix")" = '0 -1 1 1 0 0 0 0 1'
ROT=left run_screen
test "$(cat "$tmp/matrix")" = '1 0 0 0 1 0 0 0 1'
sh "$root/j210-screen.sh" inverted
test "$(cat "$tmp/matrix")" = '-1 0 1 0 -1 1 0 0 1'
sh "$root/j210-screen.sh" normal
export FAIL=1 ROT=normal
if run_screen; then exit 1; fi
test "$(tail -1 "$tmp/outputs")" = normal
test "$(cat "$tmp/iphonedock/orientation")" = normal
echo 'OK J210 rotation cycle and mapping rollback'
