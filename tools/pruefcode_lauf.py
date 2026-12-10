#!/usr/bin/env python3
"""Prüfcode-Lauf (Council-Stufe 2): führt die pruefung.py aller Artefakte aus und meldet je Artefakt das Ergebnis.

Artefakt = Ordner artefakte/<modul>/<thema>/ mit artefakt.json oder pruefung.py. Ergebnis je Artefakt:
ok, FEHLER (Exit-Code, Zeitlimit oder Startfehler) oder OHNE (kein Prüfcode, zählt nicht als Fehler).
Nur Standardbibliothek; geändert wird nichts (die Prüfcodes selbst importieren artefakt_daten, siehe README).
Aufruf: python3 tools/pruefcode_lauf.py [--zeitlimit SEKUNDEN] [--wurzel ORDNER]
Exit-Code: 0 = kein Fehler, 1 = mindestens ein Fehler, 2 = keine Artefakte gefunden.
"""
import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
ZEITLIMIT = 300            # Sekunden je Artefakt, wie zeit_pruefung im Editor
MAX_ZEILEN = 15            # Ausgabezeilen, die bei einem Fehler gezeigt werden


def artefakte(wurzel):
    """Alle Artefakt-Ordner, sortiert."""
    return sorted(p for p in Path(wurzel).glob("artefakte/*/*")
                  if (p / "artefakt.json").is_file() or (p / "pruefung.py").is_file())


def _auszug(ausgabe):
    """Die FEHLER-Zeilen; gibt es keine (z. B. Traceback), das Ende der Ausgabe."""
    zeilen = ausgabe.strip().splitlines()
    treffer = [z for z in zeilen if z.startswith("FEHLER")]
    return treffer[:MAX_ZEILEN] if treffer else zeilen[-MAX_ZEILEN:]


def pruefe_artefakt(ordner, zeitlimit):
    """Führt die pruefung.py eines Artefakts aus. Gibt (Status, Hinweis, Ausgabezeilen) zurück."""
    skript = Path(ordner).resolve() / "pruefung.py"
    if not skript.is_file():
        return "ohne", "kein Prüfcode", []
    # eigene Prozessgruppe, damit beim Zeitlimit auch Unterprozesse beendet werden
    try:
        p = subprocess.Popen([sys.executable, "-I", "-B", str(skript)], cwd=skript.parent, stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True,
                             encoding="utf-8", errors="replace")
    except OSError as e:
        return "fehler", f"Start fehlgeschlagen: {e}", []
    try:
        ausgabe = p.communicate(timeout=zeitlimit)[0]
    except BaseException as e:           # auch Strg+C: nichts weiterlaufen lassen
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        if not isinstance(e, subprocess.TimeoutExpired):
            raise
        try:
            ausgabe = p.communicate(timeout=5)[0]
        except subprocess.TimeoutExpired:      # Enkelprozess in eigener Sitzung hält die Ausgabe offen
            ausgabe = ""
        return "fehler", f"Zeitlimit {zeitlimit:g} s überschritten", _auszug(ausgabe)
    if p.returncode != 0:
        return "fehler", f"Exit-Code {p.returncode}", _auszug(ausgabe)
    return "ok", "", []


def lauf(wurzel=WURZEL, zeitlimit=ZEITLIMIT):
    """Prüft alle Artefakte, druckt je eines eine Zeile und gibt den Exit-Code zurück."""
    liste = artefakte(wurzel)
    if not liste:
        print(f"Keine Artefakte unter {Path(wurzel) / 'artefakte'} gefunden.")
        return 2
    anzahl = {"ok": 0, "fehler": 0, "ohne": 0}
    marke = {"ok": "ok    ", "fehler": "FEHLER", "ohne": "OHNE  "}
    for ordner in liste:
        start = time.monotonic()
        status, hinweis, zeilen = pruefe_artefakt(ordner, zeitlimit)
        anzahl[status] += 1
        dauer = "" if status == "ohne" else f" ({time.monotonic() - start:.1f} s)"
        print(f"{marke[status]} {ordner.parent.name}/{ordner.name}{dauer}" + (f": {hinweis}" if hinweis else ""))
        for z in zeilen:
            print("         " + z)
        sys.stdout.flush()
    print(f"\n{len(liste)} Artefakte: {anzahl['ok']} ok, {anzahl['fehler']} Fehler, {anzahl['ohne']} ohne Prüfcode")
    return 1 if anzahl["fehler"] else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Führt die pruefung.py aller Artefakte aus.")
    ap.add_argument("--zeitlimit", type=float, default=ZEITLIMIT, help="Sekunden je Artefakt (Standard %(default)s)")
    ap.add_argument("--wurzel", default=WURZEL, help="Projektordner (Standard: dieses Repo)")
    args = ap.parse_args(argv)
    if not args.zeitlimit > 0:
        ap.error("--zeitlimit muss größer als 0 sein")
    return lauf(args.wurzel, args.zeitlimit)


if __name__ == "__main__":
    sys.exit(main())
