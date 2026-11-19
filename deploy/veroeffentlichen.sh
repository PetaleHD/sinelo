#!/bin/bash
# veroeffentlichen.sh - baut die Seite und spiegelt dist/ nach /var/www/sinelo (als admin, ohne sudo).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 build.py
python3 -m pytest -q
for p in artefakte/*/*/pruefung.py; do python3 -I "$p" > /dev/null || { echo "Nachrechnung rot: $p"; exit 1; }; done
rsync -a --delete --exclude _headers dist/ /var/www/sinelo/
echo "Veröffentlicht: $(find /var/www/sinelo -type f | wc -l) Dateien"
