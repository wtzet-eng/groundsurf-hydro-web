#!/bin/sh
set -eu
[ "$(id -u)" != 0 ] || { echo 'Run as a normal user, without sudo.' >&2; exit 1; }
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec python3 "$here/install.py" "$@"
