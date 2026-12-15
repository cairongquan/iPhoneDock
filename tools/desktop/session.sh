#!/bin/bash
set -eu
export XDG_CURRENT_DESKTOP=XFCE
xfce4-session > /run/lab/session.log 2>&1 &
session=$!
trap 'kill "$session" 2>/dev/null || true' EXIT
for i in $(seq 1 30); do
  if pgrep -x xfwm4 && pgrep -x xfce4-panel && pgrep -x xfdesktop; then break; fi
  sleep 1
done
for part in xfce4-session xfwm4 xfce4-panel xfdesktop; do
  pgrep -x "$part" >/dev/null
  echo LAB_RUNNING "$part"
done
sleep 2
xprop -root _NET_SUPPORTING_WM_CHECK |grep -q 'window id'
xdpyinfo |grep 'dimensions:'
output=$(xrandr --query |awk '/ connected/{print $1;exit}')
wall=/backdrop/screen0/monitor$output/workspace0
xfconf-query -c xfce4-desktop -p "$wall/last-image" -n -t string -s /usr/share/backgrounds/xfce/xfce-blue.jpg
xfconf-query -c xfce4-desktop -p "$wall/image-style" -n -t int -s 5
xfdesktop --reload
xfce4-terminal --disable-server --title=DockCheck --geometry=71x19+98+174 -x bash -c '
  echo; echo "  iPhoneDock   /   ARM64 desktop lab"; echo
  echo "  Debian $(cat /etc/debian_version)     XFCE $(dpkg-query -W xfce4 | cut -f2)"
  echo "  $(uname -smr)     $(getconf PAGESIZE) byte pages"
  echo; echo "  X11   /   Virtual display   /   1280 x 800"
  glxinfo -B |grep "OpenGL renderer" | sed "s/^/  /"
  echo; echo "  Software rendering   /   No physical GPU attached"; echo
  exec bash --noprofile --norc -i' &
sleep 3
win=$(xdotool search --onlyvisible --class xfce4-terminal |head -1)
test -n "$win"
xdotool windowactivate --sync "$win"
xdotool type --delay 10 'echo XFCE_INPUT_OK > /run/lab/input'
xdotool key Return
sleep 1
grep -qx XFCE_INPUT_OK /run/lab/input
echo LAB_INPUT_OK
glxinfo -B |grep -E '^OpenGL (renderer|version|vendor)'
glxgears -geometry 356x356+803+214 >/run/lab/gears.log 2>&1 &
pid=$!
sleep 2
kill -0 "$pid"
gear=$(xdotool search --onlyvisible --name glxgears |head -1)
test -n "$gear"
for frame in 1 2; do
  xwd -id "$gear" -silent -out "/run/lab/$frame.xwd"
  sleep 0.35
done
test -s /run/lab/1.xwd && test -s /run/lab/2.xwd
if cmp -s /run/lab/1.xwd /run/lab/2.xwd; then exit 1; else test "$?" -eq 1; fi
echo LAB_GL_FRAMES_CHANGED
xwd -root -silent -out /run/lab/screen.xwd
kill "$pid"
