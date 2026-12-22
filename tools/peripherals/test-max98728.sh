#!/bin/sh
# Offline only. Confirms the MAX98728 audit and that the speaker overlay stays disabled.
set -eu
cd "$(dirname "$0")/../.."
/usr/bin/python3 -B tools/peripherals/j210-max98728-audit.py
/usr/bin/python3 -B tools/peripherals/j210-media-lab.py
echo 'PASS MAX98728 audit and disabled speaker topology'
