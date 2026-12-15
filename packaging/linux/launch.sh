#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
[ "$(id -u)" != 0 ] && [ "$(uname -m)" = x86_64 ] || { echo 'Run as an ordinary Linux x86-64 user.' >&2; exit 1; }
exec "$here/runtime/GroundSurf-Hydro" "$@"
