#!/usr/bin/env python3
"""Council-Stufe 2 (Grundprüfung) für eine im Editor angelegte Seite.

Prüft nur Form und Stimmigkeit der Daten (Schema, Platzhalter, je Kurzfrage genau eine richtige Antwort,
Toleranzen). Die Nachrechnung jeder Zahl auf einem zweiten Weg fehlt noch und muss für die Freigabe
ergänzt werden (Muster: artefakte/regelungstechnik/pt1-sprungantwort/pruefung.py).
Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))   # Projektwurzel: artefakt_daten.py
import artefakt_daten  # noqa: E402

fehler = []


def pruefe(name, bedingung, detail=""):
    print(("ok     " if bedingung else "FEHLER ") + name + (f"  [{detail}]" if detail else ""))
    if not bedingung:
        fehler.append(name)


try:
    text = artefakt_daten.seitentext(HIER)
    pruefe("Daten und Text passen zum Schema", True)
except ValueError as e:
    text = ""
    pruefe("Daten und Text passen zum Schema", False, str(e))
d = artefakt_daten.lade(HIER)
for i, q in enumerate(d["kurzfragen"]["fragen"], 1):
    pruefe(f"Kurzfrage {i}: eine richtige Antwort", 0 <= q["richtig"] < len(q["optionen"]))
for a in d["aufgaben"]["aufgaben"]:
    for w in a["antworten"]:
        pruefe(f"Antwortfeld {w['beschriftung'][:30]}: Toleranz 0 bis 100 %", 0 < w["toleranz"] <= 100)
pruefe("Seite als Entwurf gekennzeichnet", d["meta"]["council"]["status"] != "freigegeben")
print("HINWEIS: Die Zahlen sind noch nicht auf einem zweiten Weg nachgerechnet (für die Freigabe ergänzen).")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
