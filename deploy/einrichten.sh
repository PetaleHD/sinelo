#!/bin/bash
# einrichten.sh - einmalig als verwalter: sudo bash /home/admin/sinelo/deploy/einrichten.sh
# Legt /var/www/sinelo (gehört admin, damit veroeffentlichen.sh ohne sudo läuft) und den Apache-vhost an.
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten."; exit 1; }
install -d -o admin -g admin -m 755 /var/www/sinelo
install -o root -g root -m 644 /home/admin/sinelo/deploy/sinelo.conf /etc/apache2/sites-available/sinelo.conf
a2enmod -q headers
a2ensite -q sinelo
apachectl configtest
systemctl reload apache2
echo "Fertig. Jetzt als admin: ~/sinelo/deploy/veroeffentlichen.sh"
