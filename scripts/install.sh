#!/bin/sh
# Install V19 factory into a target OpenCode config dir.
# Usage: scripts/install.sh <config-dir> [--dry-run]
set -eu
if [ $# -lt 1 ]; then echo "Usage: scripts/install.sh <config-dir> [--dry-run]" >&2; exit 2; fi
TARGET="$1"; shift
PY="$(command -v python3 || command -v python)"
exec "$PY" "$(dirname "$0")/install.py" --target "$TARGET" "$@"
