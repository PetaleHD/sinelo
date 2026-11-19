#!/bin/bash
# editor-einrichten.sh - als verwalter: sudo bash /home/admin/sinelo/deploy/editor-einrichten.sh
# Installiert (oder aktualisiert) und startet den Dienst sinelo-editor (läuft als admin auf 127.0.0.1:8096).
# Voraussetzung: deploy/einrichten.sh ist gelaufen (/var/www/sinelo gehört admin).
# Hinweis: Das Skript liegt im Repo von admin. Vor dem Start kurz ansehen (less), es zeigt außerdem die
# Änderungen an der Unit und fragt nach, bevor es etwas installiert.
set -euo pipefail
[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten."; exit 1; }
QUELLE=/home/admin/sinelo/deploy/sinelo-editor.service
ZIEL=/etc/systemd/system/sinelo-editor.service
[ -d /var/www/sinelo ] || { echo "/var/www/sinelo fehlt: zuerst deploy/einrichten.sh ausführen."; exit 1; }
[ "$(stat -c %U /var/www/sinelo)" = admin ] || { echo "/var/www/sinelo gehört nicht admin."; exit 1; }
if ss -ltnH 'sport = :8096' | grep -q . && ! systemctl is-active --quiet sinelo-editor; then
    echo "Port 8096 ist schon belegt (anderer Dienst). Abbruch."; exit 1
fi

# Unit erst als Kopie prüfen, dann zeigen, dann übernehmen
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
install -m 644 "$QUELLE" "$TMP/sinelo-editor.service"
systemd-analyze verify "$TMP/sinelo-editor.service"
if [ -f "$ZIEL" ]; then
    if cmp -s "$ZIEL" "$TMP/sinelo-editor.service"; then echo "Unit unverändert."; else diff -u "$ZIEL" "$TMP/sinelo-editor.service" || true; fi
else
    cat "$TMP/sinelo-editor.service"
fi
read -r -p "Diese Unit installieren und den Dienst (neu) starten? [ja/nein] " ANTWORT
[ "$ANTWORT" = ja ] || { echo "Abgebrochen, nichts geändert."; exit 1; }

install -d -o admin -g admin -m 700 /home/admin/.config/sinelo-editor
SICHERUNG=""
if [ -f "$ZIEL" ]; then SICHERUNG="$TMP/alt.service"; cp -p "$ZIEL" "$SICHERUNG"; fi
# Kopie statt Verweis: die Unit unter /etc gehört root und ändert sich nicht unbemerkt mit dem Repo
install -o root -g root -m 644 "$TMP/sinelo-editor.service" "$ZIEL"
systemctl daemon-reload
systemctl enable sinelo-editor.service
systemctl restart sinelo-editor.service
sleep 3
if ! systemctl is-active --quiet sinelo-editor.service; then
    echo "Dienst startet nicht. Letzte Meldungen:"
    journalctl -u sinelo-editor.service -n 30 --no-pager || true
    if [ -n "$SICHERUNG" ]; then
        install -o root -g root -m 644 "$SICHERUNG" "$ZIEL"
        systemctl daemon-reload
        systemctl restart sinelo-editor.service || true
        echo "Vorherige Unit wiederhergestellt."
    fi
    exit 1
fi
systemctl --no-pager --lines=5 status sinelo-editor.service || true
if [ ! -s /home/admin/.config/sinelo-editor/access.aud ]; then
    echo "Noch offen: AUD der Access-Anwendung als admin in /home/admin/.config/sinelo-editor/access.aud eintragen."
    echo "Bis dahin antwortet der Editor auf alles mit 503 (kein Neustart nötig, die Datei wird je Anfrage gelesen)."
fi
echo "Fertig."
