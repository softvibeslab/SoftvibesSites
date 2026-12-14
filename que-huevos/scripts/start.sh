#!/bin/sh
set -eu
QH_PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$QH_PROJECT_DIR"
exec python3 app/backend/server.py --host 127.0.0.1 --port "${QH_PORT:-8108}" --data-dir app/.local --demo
