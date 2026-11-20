"""Einstellungen des Editors.

Datei: ~/.config/sinelo-editor/konfig.json (optional, alle Schlüssel optional; Pfad per SINELO_EDITOR_KONFIG).
Die Kennung (AUD) der Cloudflare-Access-Anwendung steht allein in ~/.config/sinelo-editor/access.aud.
"""
import json
import os
from pathlib import Path

HEIM = Path.home()
STANDARD = {
    # Cloudflare Access: Team-Domain (Aussteller der Tokens) und Datei mit der AUD-Kennung
    "team": "https://damp-math-808d.cloudflareaccess.com",
    "aud_datei": str(HEIM / ".config/sinelo-editor/access.aud"),
    # Nur diese E-Mail-Adressen dürfen bearbeiten (leer = jede, die Access durchlässt; besser eintragen)
    "erlaubte_emails": [],
    # Öffentliche Adresse: Origin für Schreibzugriffe und erlaubter Host-Header
    "herkunft": "https://sinelo-editor.board-doctor.dev",
    "hosts": ["sinelo-editor.board-doctor.dev"],
    "port": 8096,
    # Repo und Zweig, auf dem gespeichert wird (Speichern verweigert, wenn ein anderer Zweig ausgecheckt ist)
    "repo": str(HEIM / "sinelo"),
    "zweig": "main",
    # Ziel von Veröffentlichen (wie deploy/veroeffentlichen.sh)
    "ziel": "/var/www/sinelo",
    # Entwürfe dürfen veröffentlicht werden, solange die ganze Seite hinter Cloudflare Access liegt.
    # Vor dem öffentlichen Start auf false stellen: dann nur, wenn alle Artefakte "freigegeben" sind.
    "entwuerfe_veroeffentlichen": True,
    # Autor der Commits, wenn das Access-Token keine E-Mail trägt
    "autor_name": "Luis",
    "autor_email": "luis@sinelo.invalid",
    "max_bild_bytes": 5 * 1024 * 1024,
    # Tests beim Veröffentlichen: nur die Seiten- und Inhalts-Tests, nicht tests/test_editor.py
    # (schlanke Prüfung, spart Arbeitsspeicher auf dem Pi; der Editor wird beim Entwickeln getestet)
    "pytest_dateien": ["tests/test_build.py", "tests/test_inhalte.py", "tests/test_seiten.py",
                       "tests/test_tokens.py", "tests/test_rechtliches.py"],
    # Zeitlimits (Sekunden) der Schritte beim Veröffentlichen
    "zeit_build": 300, "zeit_pytest": 900, "zeit_pruefung": 300, "zeit_rsync": 300,
}


def lade(pfad=None):
    pfad = Path(pfad or os.environ.get("SINELO_EDITOR_KONFIG") or HEIM / ".config/sinelo-editor/konfig.json")
    k = dict(STANDARD)
    if pfad.is_file():
        daten = json.loads(pfad.read_text(encoding="utf-8"))
        if not isinstance(daten, dict):
            raise ValueError("konfig.json: Objekt erwartet")
        fremd = set(daten) - set(STANDARD)
        if fremd:
            raise ValueError(f"konfig.json: unbekannte Schlüssel {sorted(fremd)}")
        k.update(daten)
    k["erlaubte_emails"] = [e.strip().lower() for e in k["erlaubte_emails"]]
    k["repo"] = str(Path(k["repo"]).expanduser().resolve())
    return k
