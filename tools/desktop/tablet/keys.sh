#!/bin/sh
# Bind desktop keysyms only. Do not change logind or firmware power behavior.
set -eu
bind_key() {
    xfconf-query -c xfce4-keyboard-shortcuts -n -p "/commands/custom/$1" -t string -s "$HOME/.local/bin/j210-keys $2"
}
bind_key XF86AudioRaiseVolume up
bind_key XF86AudioLowerVolume down
bind_key XF86AudioMute mute
# No KEY_HOME on this kernel. Keep ordinary keyboard Home for text editing.
# J210 short buttons uses F14/F15, which the tested XKB map resolves as below.
bind_key XF86Launch5 home
bind_key XF86Launch6 lock
