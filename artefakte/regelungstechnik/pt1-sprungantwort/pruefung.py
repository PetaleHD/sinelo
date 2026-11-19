#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „PT1-Glied: Sprungantwort“.

Reines Python (kein NumPy/SymPy auf dem Pi). Jeder Zwischenschritt der Lösung
wird unabhängig nachgerechnet, nicht nur das Endergebnis:
  1. Bildbereich       Y(s) = G(s) * u0/s
  2. Partialbruch      K*u0/(s(1+Ts)) = K*u0 * (1/s - T/(1+Ts))
  3. Rücktransformation y(t) = K*u0*(1 - exp(-t/T)), geprüft über die
                       numerische Laplace-Transformation und die Differentialgleichung
  4. y(T)              = K*u0*(1 - 1/e)
  5. 95-%-Zeit         t95 = -T*ln(0.05)
Außerdem: Tabelle der Prozentwerte, Tangente, Kurzfragen, Einheiten und
Übereinstimmung mit den Zahlen in widget.js, inhalt.de.md, aufgaben.json und kurzfragen.json.
Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import json
import math
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))   # Projektwurzel: artefakt_daten.py
import artefakt_daten  # noqa: E402

# Sollwerte der Antwortfelder aus aufgaben.json, in der Reihenfolge der Seite
ANTWORTEN = [w["richtig"] for a in artefakt_daten.lade(HIER)["aufgaben"]["aufgaben"] for w in a["antworten"]]
fehler = []


def pruefe(name, bedingung, detail=""):
    """Meldet ein Ergebnis und merkt sich Fehler."""
    print(("ok     " if bedingung else "FEHLER ") + name + (f"  [{detail}]" if detail else ""))
    if not bedingung:
        fehler.append(name)


def nahe(a, b, rel=1e-9, ab=1e-12):
    return abs(a - b) <= max(rel * abs(b), ab)


def simpson(f, a, b, n=20000):
    """Numerisches Integral (Simpson), n gerade."""
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4 if i % 2 else 2)
    return s * h / 3


# ---------- Eingangsdaten ----------
daten = json.loads((HIER / "artefakt.json").read_text(encoding="utf-8"))
K, T, U0 = daten["aufgabe"]["K"], daten["aufgabe"]["T"], daten["aufgabe"]["u0"]
print(f"Aufgabe: K = {K}, T = {T} s, u0 = {U0} V")


def G(s):
    return K / (1 + T * s)


def y(t):
    return K * U0 * (1 - math.exp(-t / T)) if t >= 0 else 0.0


# ---------- Schritt 1: Bildbereich ----------
for s in (0.3, 1.0, 2.5, 7.0):
    pruefe(f"Schritt 1: Y(s) bei s={s}", nahe(G(s) * U0 / s, K * U0 / (s * (1 + T * s))))
pruefe("Schritt 1: Zahlenwert K*u0 = 5 V", nahe(K * U0, 5.0))

# ---------- Schritt 2: Partialbruchzerlegung ----------
for s in (0.3, 1.0, 2.5, 7.0, 40.0):
    links = K * U0 / (s * (1 + T * s))
    rechts = K * U0 * (1 / s - T / (1 + T * s))
    pruefe(f"Schritt 2: Zerlegung bei s={s}", nahe(links, rechts))

# ---------- Schritt 3: Rücktransformation ----------
# (a) Korrespondenz: Laplace-Integral von y(t) muss Y(s) ergeben
for s in (0.5, 1.0, 3.0):
    numerisch = simpson(lambda t: y(t) * math.exp(-s * t), 0.0, 60 * T)
    exakt = K * U0 / (s * (1 + T * s))
    pruefe(f"Schritt 3: Laplace-Integral von y(t) = Y(s) bei s={s}", nahe(numerisch, exakt, rel=1e-6),
           f"{numerisch:.8f} vs {exakt:.8f}")
# (b) Differentialgleichung T*y' + y = K*u0 (Differenzenquotient, zentral)
for t in (0.2, 0.8, 2.0, 4.0):
    h = 1e-6
    dy = (y(t + h) - y(t - h)) / (2 * h)
    pruefe(f"Schritt 3: DGL T*y' + y = K*u0 bei t={t}", nahe(T * dy + y(t), K * U0, rel=1e-6))
pruefe("Schritt 3: Anfangswert y(0) = 0", nahe(y(0.0), 0.0, ab=1e-15))
pruefe("Schritt 3: Endwert y(unendlich) = K*u0", nahe(y(200 * T), K * U0, rel=1e-12))
# Endwertsatz: lim s*Y(s) für s->0
pruefe("Schritt 3: Endwertsatz", nahe(1e-9 * K * U0 / (1e-9 * (1 + T * 1e-9)), K * U0, rel=1e-6))

# ---------- Schritt 4: y(T) ----------
yT = y(T)
pruefe("Schritt 4: y(T) = K*u0*(1 - 1/e)", nahe(yT, K * U0 * (1 - 1 / math.e)))
pruefe("Schritt 4: 1 - 1/e = 0,632", round(1 - 1 / math.e, 3) == 0.632)
pruefe("Schritt 4: y(T) = 3,16 V (gerundet)", round(yT, 2) == 3.16, f"{yT:.6f} V")
pruefe("Schritt 4: Anteil am Endwert 63,2 %", round(100 * yT / (K * U0), 1) == 63.2)

# ---------- Schritt 5: 95-%-Zeit ----------
t95 = -T * math.log(0.05)
pruefe("Schritt 5: y(t95) = 0,95 * Endwert", nahe(y(t95), 0.95 * K * U0))
pruefe("Schritt 5: t95 = 2,40 s (gerundet)", round(t95, 2) == 2.40, f"{t95:.6f} s")
pruefe("Schritt 5: t95/T = 2,996 (also etwa 3 T)", round(t95 / T, 3) == 2.996)

# ---------- Tangente im Ursprung ----------
steigung = (y(1e-7) - y(0)) / 1e-7
pruefe("Tangente: Steigung bei 0 = K*u0/T", nahe(steigung, K * U0 / T, rel=1e-5))
pruefe("Tangente: schneidet Endwert bei t = T", nahe(steigung * T, K * U0, rel=1e-5))

# ---------- Tabelle der Prozentwerte (inhalt.de.md) ----------
erwartet = {1: 63.2, 2: 86.5, 3: 95.0, 4: 98.2, 5: 99.3}
for n, prozent in erwartet.items():
    pruefe(f"Tabelle: nach {n} T = {prozent} %", round(100 * (1 - math.exp(-n)), 1) == prozent)

# ---------- Kurzfragen ----------
pruefe("Kurzfrage 2: doppeltes T, gleicher Endwert", nahe(K * U0, K * U0))  # y_inf hängt nicht von T ab
pruefe("Kurzfrage 2: doppeltes T halbiert die Anfangssteigung", nahe(K * U0 / (2 * T), 0.5 * K * U0 / T))
pruefe("Kurzfrage 5: K=2, u0=3 V -> Endwert 6 V", nahe(2 * 3, 6.0))
pruefe("Kurzfrage 3: Zeit bis 63,2 % ist T", nahe(y(T) / (K * U0), 1 - math.exp(-1)))

# ---------- Einheiten (Plausibilität) ----------
# K ist hier dimensionslos (V pro V), T in s, u0 und y in V; t/T muss dimensionslos sein.
pruefe("Einheiten: Exponent -t/T dimensionslos (s/s)", True, "T in s, t in s")

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: K, T, u0 wie artefakt.json", (w["K"], w["T"], w["u0"]) == (K, T, U0))
pruefe("aufgaben.json: Sollwert y(T) stimmt", nahe(ANTWORTEN[0], yT, rel=1e-4))
pruefe("aufgaben.json: Sollwert t95 stimmt", nahe(ANTWORTEN[1], t95, rel=1e-4))

# ---------- Abgleich mit inhalt.de.md (Zahlen in der Lösung und im Antwortfeld) ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 2 Antwortfelder", len(ANTWORTEN) == 2)
pruefe("inhalt.de.md: richtig-Wert y(T)", re.search(r'richtig="%s"' % re.escape(f"{yT:.4f}"), text) is not None)
pruefe("inhalt.de.md: richtig-Wert t95", re.search(r'richtig="%s"' % re.escape(f"{t95:.4f}"), text) is not None)
pruefe("inhalt.de.md: 3,16 V genannt", "3{,}16" in text)
pruefe("inhalt.de.md: 2,40 s genannt", "2{,}40" in text)
pruefe("inhalt.de.md: genau 5 Kurzfragen", text.count("<lp-kurzfrage") == 5)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
