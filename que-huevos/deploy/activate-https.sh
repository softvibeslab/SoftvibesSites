#!/bin/sh
# DNS must resolve to this VPS; reuse its existing ACME account.
set -eu
test -f /srv/que-huevos/current/deploy/nginx-https.conf
certbot certonly --webroot --webroot-path /var/www/que-huevos-acme --cert-name quehuevos.softvibes.art -d quehuevos.softvibes.art --non-interactive
cp -p /etc/nginx/sites-available/quehuevos.softvibes.art.conf /srv/que-huevos/nginx-before-https.conf
install -m 644 /srv/que-huevos/current/deploy/nginx-https.conf /etc/nginx/sites-available/quehuevos.softvibes.art.conf
if ! nginx -t; then
  cp -p /srv/que-huevos/nginx-before-https.conf /etc/nginx/sites-available/quehuevos.softvibes.art.conf
  exit 1
fi
install -d -m 755 /etc/letsencrypt/renewal-hooks/deploy
cat > /etc/letsencrypt/renewal-hooks/deploy/que-huevos-reload.sh <<'HOOK'
#!/bin/sh
case " ${RENEWED_DOMAINS:-} " in
  *' quehuevos.softvibes.art '*) /usr/sbin/nginx -t && /usr/bin/systemctl reload nginx ;;
esac
HOOK
chmod 755 /etc/letsencrypt/renewal-hooks/deploy/que-huevos-reload.sh
systemctl reload nginx
systemctl is-active nginx que-huevos.service
