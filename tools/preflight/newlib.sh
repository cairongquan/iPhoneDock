#!/bin/sh
# Extract only headers and the selected multilib into an ignored local directory.
set -eu
export LC_ALL=C
cd build/pre
echo '7507140895ee4e1e53118096c12ac315e29ea24c4f6debb02d134148296d2723  newlib.apk' | shasum -a 256 -c -
gzip -dc newlib.apk | tar -xf - usr/arm-none-eabi/include usr/arm-none-eabi/lib/thumb/v8-m.main+fp/softfp
