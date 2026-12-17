#!/bin/sh
# Read only. Do not scan an I2C bus, load codecs or change mixer controls.
set -eu
root=/sys/firmware/devicetree/base
tr '\000' '\n' <"$root/compatible" |grep -qx apple,j210 || exit 2
for path in soc/i2c@235018000 soc/aop@24a400000; do
 printf '%s ' "$path"
 if [ -f "$root/$path/status" ]; then tr '\000' '\n' <"$root/$path/status"
 elif [ -d "$root/$path" ]; then echo implicit-okay
 else echo missing; fi
done
for name in snd_soc_apple_t8020_speakers snd_soc_max98721 apple_aop_accel;do
 if modinfo "$name" >/dev/null 2>&1; then echo "$name available"; else echo "$name absent"; fi
done
if grep -iq max98728 "/lib/modules/$(uname -r)/modules.alias"; then
 echo MAX98728_alias_present
else
 echo MAX98728_alias_not_found
fi
if [ -d /sys/class/sound/card0 ]; then echo sound_card_present_output_untested
else echo no_card0; fi
