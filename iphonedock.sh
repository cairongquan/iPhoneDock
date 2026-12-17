#!/bin/sh
set -eu
cd -P "$(dirname "$0")"
exec sh tools/launch/dispatch stable "$@"
