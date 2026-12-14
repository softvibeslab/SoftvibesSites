#!/bin/sh
set -eu
QH_BACKUP_DEST="/var/backups/que-huevos/$(date -u +%Y%m%dT%H%M%SZ)"
exec /usr/bin/python3 /srv/que-huevos/current/scripts/backup.py --data-dir /var/lib/que-huevos --output "$QH_BACKUP_DEST"
