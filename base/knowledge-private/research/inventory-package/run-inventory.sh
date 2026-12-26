#!/usr/bin/env bash
# One-command repo inventory (task 4979). Read-only: only reads git metadata, never fetches, never writes into a repo.
# Usage:  ./run-inventory.sh <machine-name> [--root PATH] [--root PATH2]
#   e.g.  ./run-inventory.sh developer-mac --root ~/work
# Result: <machine-name>-<date>.json in this folder. Send that one file back (see README.md).
set -eu
[ $# -ge 1 ] || { echo "Usage: $0 <machine-name> [--root PATH ...]"; exit 1; }
MACHINE="$1"; shift
HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPT="$HERE/../repo-inventory.py"
[ -f "$SCRIPT" ] || SCRIPT="$HERE/repo-inventory.py"
[ -f "$SCRIPT" ] || { echo "repo-inventory.py not found next to or above this file."; exit 1; }
command -v git >/dev/null || { echo "git is not installed."; exit 1; }
PY="$(command -v python3 || command -v python || true)"
[ -n "$PY" ] || { echo "Python 3.8 or newer is required."; exit 1; }
exec "$PY" "$SCRIPT" --machine "$MACHINE" --worktree-state --json "$HERE/" "$@"
