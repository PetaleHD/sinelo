#!/bin/bash
# editor-einrichten.sh - einmalig als verwalter: sudo bash /home/admin/sinelo/deploy/editor-einrichten.sh
# Installiert und startet den Dienst sinelo-editor (läuft als admin auf 127.0.0.1:8096).
# Voraussetzung: deploy/einrichten.sh ist gelaufen (/var/www/sinelo gehört admin).
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten."; exit 1; }
QUELLE=/home/admin/sinelo/deploy/sinelo-editor.service
ZIEL=/etc/systemd/system/sinelo-editor.service
[ -d /var/www/sinelo ] || { echo "/var/www/sinelo fehlt: zuerst deploy/einrichten.sh ausführen."; exit 1; }
[ "$(stat -c %U /var/www/sinelo)" = admin ] || { echo "/var/www/sinelo gehört nicht admin."; exit 1; }
if ss -ltn 'sport = :8096' | grep -q LISTEN && ! systemctl is-active --quiet sinelo-editor; then
    echo "Port 8096 ist schon belegt (anderer Dienst). Abbruch."; exit 1
fi
install -d -o admin -g admin -m 700 /home/admin/.config/sinelo-editor
# Kopie statt Verweis: die Unit unter /etc gehört root und ändert sich nicht unbemerkt mit dem Repo
install -o root -g root -m 644 "$QUELLE" "$ZIEL"
systemd-analyze verify "$ZIEL"
systemctl daemon-reload
systemctl enable --now sinelo-editor.service
sleep 2
systemctl --no-pager --lines=5 status sinelo-editor.service || true
if [ ! -s /home/admin/.config/sinelo-editor/access.aud ]; then
    echo "Noch offen: AUD der Access-Anwendung als admin in /home/admin/.config/sinelo-editor/access.aud eintragen."
    echo "Bis dahin antwortet der Editor auf alles mit 503 (kein Neustart nötig, die Datei wird je Anfrage gelesen)."
fi
echo "Fertig."
