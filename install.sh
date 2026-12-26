#!/bin/sh
# Jengo installer wrapper: finds Python 3.10+ and runs jengo.py install with your arguments.
# Example: ./install.sh --tenant acme --name "Acme" --agent both
HERE=$(cd "$(dirname "$0")" && pwd)
for PY in python3 python; do
  if command -v "$PY" >/dev/null 2>&1 && "$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'; then
    exec "$PY" "$HERE/jengo.py" install "$@"
  fi
done
echo "Python 3.10 or newer is required (https://www.python.org/downloads/)" >&2
exit 1
