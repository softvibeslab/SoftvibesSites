#!/bin/sh
# Run as root on the authorized VPS with a clean extracted release and package directory.
set -eu
QH_RELEASE=${1:?Release path required}
QH_PACKAGES=${2:?Package directory required}
case "$QH_RELEASE" in /srv/que-huevos/releases/*) ;; *) echo 'Unexpected release path' >&2; exit 1;; esac
test -f "$QH_RELEASE/app/backend/server.py"
test ! -e /srv/que-huevos/current
test ! -e /etc/systemd/system/que-huevos.service
test ! -e /etc/nginx/sites-available/quehuevos.softvibes.art.conf
if nginx -T 2>/dev/null | grep -q 'server_name quehuevos.softvibes.art'; then
  echo 'Existing virtual host requires explicit update review' >&2; exit 1
fi
if ss -ltn | grep -q ':8118 '; then echo 'Application port is in use' >&2; exit 1; fi
if ! id que-huevos >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/que-huevos --shell /usr/sbin/nologin que-huevos
fi
install -d -o que-huevos -g que-huevos -m 700 /var/lib/que-huevos /var/backups/que-huevos
install -d -m 755 /var/www/que-huevos-acme/.well-known/acme-challenge
chown -R root:que-huevos "$QH_RELEASE"
find "$QH_RELEASE" -type d -exec chmod 750 {} \;
find "$QH_RELEASE" -type f -exec chmod 640 {} \;
install -d -o root -g que-huevos -m 750 "$QH_RELEASE/app/public/entrega/paquetes"
for QH_FILE in "$QH_PACKAGES"/*.zip "$QH_PACKAGES"/*.sha256; do
  install -o root -g que-huevos -m 640 "$QH_FILE" "$QH_RELEASE/app/public/entrega/paquetes/"
done
ln -s "$QH_RELEASE" /srv/que-huevos/current
install -m 644 "$QH_RELEASE/deploy/que-huevos.service" /etc/systemd/system/que-huevos.service
install -m 644 "$QH_RELEASE/deploy/que-huevos-backup.service" /etc/systemd/system/que-huevos-backup.service
install -m 644 "$QH_RELEASE/deploy/que-huevos-backup.timer" /etc/systemd/system/que-huevos-backup.timer
install -m 644 "$QH_RELEASE/deploy/nginx-http.conf" /etc/nginx/sites-available/quehuevos.softvibes.art.conf
ln -s /etc/nginx/sites-available/quehuevos.softvibes.art.conf /etc/nginx/sites-enabled/quehuevos.softvibes.art.conf
systemctl daemon-reload
systemctl enable --now que-huevos.service
systemctl enable --now que-huevos-backup.timer
nginx -t
systemctl reload nginx
systemctl is-active que-huevos.service
