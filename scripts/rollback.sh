#!/bin/sh
# Roll back a V19 install in a target OpenCode config dir.
# Usage: scripts/rollback.sh <config-dir> [--backup <stamp>] [--dry-run]
set -eu
if [ $# -lt 1 ]; then echo "Usage: scripts/rollback.sh <config-dir> [--backup <stamp>] [--dry-run]" >&2; exit 2; fi
TARGET="$1"; shift
PY="$(command -v python3 || command -v python)"
exec "$PY" "$(dirname "$0")/rollback.py" --target "$TARGET" "$@"
