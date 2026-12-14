#!/bin/sh
set -eu
QH_PROJECT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec sh "$QH_PROJECT_DIR/scripts/start.sh"
