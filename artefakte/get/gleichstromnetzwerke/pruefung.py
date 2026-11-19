#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel: Gleichstromnetzwerke“.

Reines Python (kein NumPy/SymPy auf dem Pi). Die Aufgabe wird auf drei Wegen gerechnet und verglichen:
  1. Zweigstromverfahren (3 Gleichungen, Gauß-Verfahren), unabhängig von den Formeln der Lösung
  2. Knotenpotentialverfahren (Schritt 1 der Lösung)
  3. Überlagerung (Schritt 2) und Ersatzquelle mit Leistungsanpassung (Schritt 4)
Dazu: Zählung der Gleichungen, Messfehler-Formeln gegen die Schaltungen, Brückenabgleich, Kurzfragen,
Zahlen in widget.js, inhalt.de.md, aufgaben.json und kurzfragen.json, Startwerte der Regler.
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
    print(("ok     " if bedingung else "FEHLER ") + name + (f"  [{detail}]" if detail else ""))
    if not bedingung:
        fehler.append(name)


def nahe(a, b, rel=1e-9, ab=1e-12):
    return abs(a - b) <= max(rel * abs(b), ab)


def loese(a, b):
    """Gauß-Verfahren mit Spaltenpivot."""
    n = len(b)
    m = [list(z) + [b[i]] for i, z in enumerate(a)]
    for s in range(n):
        p = max(range(s, n), key=lambda i: abs(m[i][s]))
        m[s], m[p] = m[p], m[s]
        for i in range(s + 1, n):
            q = m[i][s] / m[s][s]
            for j in range(s, n + 1):
                m[i][j] -= q * m[s][j]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (m[i][n] - sum(m[i][j] * x[j] for j in range(i + 1, n))) / m[i][i]
    return x


def par(a, b):
    return a * b / (a + b)


daten = json.loads((HIER / "artefakt.json").read_text(encoding="utf-8"))
A = daten["aufgabe"]
U1, R1, U2, R2, R3 = A["U1"], A["R1"], A["U2"], A["R2"], A["R3"]
print(f"Aufgabe: U1={U1} V, R1={R1} Ω, U2={U2} V, R2={R2} Ω, R3={R3} Ω")


def zweigstrom(u1, u2, r3):
    """Unbekannte I1, I2, I3. Knoten: I1 + I2 - I3 = 0; Maschen: R1*I1 + R3*I3 = U1; R2*I2 + R3*I3 = U2."""
    return loese([[1, 1, -1], [R1, 0, r3], [0, R2, r3]], [0, u1, u2])


# ---------- Zählung der Gleichungen (Kurzfrage 1) ----------
k, z = 5, 8
pruefe("Kurzfrage 1: k-1 = 4 Knoten-, z-(k-1) = 4 Maschengleichungen, zusammen z", (k - 1) == 4 and z - (k - 1) == 4 and (k - 1) + z - (k - 1) == z)
pruefe("Kurzfrage 6: drei Knoten -> 2 Unbekannte im Knotenpotentialverfahren", 3 - 1 == 2)

# ---------- Aufgabe auf drei Wegen ----------
I1, I2, I3 = zweigstrom(U1, U2, R3)
U3_zweig = R3 * I3
pruefe("Zweigstrom: Knotenregel I1 + I2 = I3", nahe(I1 + I2, I3))
pruefe("Zweigstrom: Masche 1 stimmt", nahe(U1 - R1 * I1, R3 * I3))
pruefe("Zweigstrom: Masche 2 stimmt", nahe(U2 - R2 * I2, R3 * I3))

U3_knoten = (U1 / R1 + U2 / R2) / (1 / R1 + 1 / R2 + 1 / R3)
pruefe("Schritt 1: Leitwertsumme 0,018333 S", round(1 / R1 + 1 / R2 + 1 / R3, 6) == 0.018333)
pruefe("Schritt 1: Zähler 0,12 A + 0,03 A", nahe(U1 / R1, 0.12) and nahe(U2 / R2, 0.03))
pruefe("Schritt 1: U3 Knotenpotential = Zweigstrom", nahe(U3_knoten, U3_zweig))
pruefe("Schritt 1: U3 = 8,182 V", round(U3_knoten, 3) == 8.182, f"{U3_knoten:.6f}")

t1 = U1 * par(R2, R3) / (R1 + par(R2, R3))
t2 = U2 * par(R1, R3) / (R2 + par(R1, R3))
pruefe("Schritt 2: R2 || R3 = 120 Ω, R1 || R3 = 75 Ω", nahe(par(R2, R3), 120.0) and nahe(par(R1, R3), 75.0))
pruefe("Schritt 2: Anteil U3' = 6,545 V", round(t1, 3) == 6.545)
pruefe("Schritt 2: Anteil U3'' = 1,636 V", round(t2, 3) == 1.636)
pruefe("Schritt 2: Summe der Anteile = U3", nahe(t1 + t2, U3_zweig))
# Überlagerung getrennt über das Gleichungssystem (jeweils eine Quelle null)
a1 = R3 * zweigstrom(U1, 0, R3)[2]
a2 = R3 * zweigstrom(0, U2, R3)[2]
pruefe("Schritt 2: Anteile stimmen mit dem Gleichungssystem überein", nahe(a1, t1) and nahe(a2, t2))

P2 = U2 * I2
pruefe("Schritt 3: I2 = -10,91 mA", round(I2 * 1e3, 2) == -10.91, f"{I2*1e3:.4f} mA")
pruefe("Schritt 3: P2 = -65,45 mW (Aufnahme im EZS)", round(P2 * 1e3, 2) == -65.45 and P2 < 0)
pruefe("Schritt 3: Quelle 1 gibt ab, I1 > 0", I1 > 0)
pruefe("Leistungsbilanz: Quellen = Verluste", nahe(U1 * I1 + U2 * I2, R1 * I1 ** 2 + R2 * I2 ** 2 + R3 * I3 ** 2))

# Ersatzquelle an den Klemmen der Last
Ull = zweigstrom(U1, U2, 1e12)[2] * 1e12
Ik = zweigstrom(U1, U2, 0.0)[2]
Ri = Ull / Ik
pruefe("Schritt 4: U_LL = 10 V (Leerlauf, aus dem Gleichungssystem)", nahe(Ull, 10.0, rel=1e-6))
pruefe("Schritt 4: Formel U_LL = (U1 R2 + U2 R1)/(R1+R2)", nahe((U1 * R2 + U2 * R1) / (R1 + R2), Ull, rel=1e-6))
pruefe("Schritt 4: R_i = U_LL/I_K = R1 || R2 = 66,67 Ω", nahe(Ri, par(R1, R2), rel=1e-6) and round(Ri, 2) == 66.67)
pruefe("Schritt 4: Probe U3 mit Ersatzquelle", nahe(Ull * R3 / (Ri + R3), U3_zweig, rel=1e-6))
beste = max((zweigstrom(U1, U2, r)[2] ** 2 * r, r) for r in [x / 100 for x in range(100, 40001)])
pruefe("Schritt 4: Leistungsmaximum der Last bei R3 = R_i (Abtastung)", abs(beste[1] - Ri) < 0.02, f"R3 = {beste[1]}")
pruefe("Schritt 4: P_max = 0,375 W", nahe(beste[0], 0.375, rel=1e-5) and nahe(Ull ** 2 / (4 * Ri), 0.375, rel=1e-6))
pruefe("Kurzfrage 3: 20 V, 5 Ω -> 20 W", nahe(20.0 ** 2 / (4 * 5.0), 20.0))

# ---------- Strom-/spannungsrichtig ----------
RA, RV = 2.0, 5000.0
for r in (5.0, 100.0, 400.0, 2000.0):
    u_richtig = 1 / (1 / r + 1 / RV)          # Rmess = U/I mit I = U(1/R + 1/RV)
    i_richtig = r + RA                        # Rmess = (I*(R+RA))/I
    pruefe(f"Messfehler R={r}: spannungsrichtig -R/(R+RV)", nahe((u_richtig - r) / r, -r / (r + RV)))
    pruefe(f"Messfehler R={r}: stromrichtig +RA/R", nahe((i_richtig - r) / r, RA / r))
pruefe("Grenze sqrt(RA RV) = 100 Ω: beide Fehler fast gleich", abs(100 * 100 / 5100 - 100 * RA / 100) < 0.05)
pruefe("Kurzfrage 4: 2 kΩ: stromrichtig 0,1 %, spannungsrichtig 28,6 %",
       round(100 * RA / 2000, 1) == 0.1 and round(100 * 2000 / 7000, 1) == 28.6)

# ---------- Brücke ----------
pruefe("Kurzfrage 5: abgeglichene Brücke R4 = 300 Ω", nahe(150 * 200 / 100, 300.0))
for u in (1.0, 12.0, 100.0):
    ub = u * 200 / (100 + 200) - u * 300 / (150 + 300)
    pruefe(f"Brücke 100/200 und 150/300 ist bei U={u} V abgeglichen", abs(ub) < 1e-12)

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: Werte wie artefakt.json", all(w[x] == A[x] for x in ("U1", "R1", "U2", "R2", "R3")))
pruefe("aufgaben.json: Sollwert U3", nahe(ANTWORTEN[0], U3_zweig, rel=1e-4))
pruefe("aufgaben.json: Sollwert P2", nahe(ANTWORTEN[1], P2 * 1e3, rel=1e-4))
pruefe("aufgaben.json: Sollwert R_max", nahe(ANTWORTEN[2], Ri, rel=1e-4))

# ---------- Abgleich mit inhalt.de.md ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 3 Antwortfelder", len(ANTWORTEN) == 3)
for wert in ("8.1818", "-65.4545", "66.6667"):
    pruefe(f"inhalt.de.md: richtig-Wert {wert}", f'richtig="{wert}"' in text)
for s in ("8{,}182", "6{,}545", "1{,}636", "-10{,}91", "-65{,}45", "66{,}67", "0{,}375", "0{,}018333"):
    pruefe(f"inhalt.de.md nennt {s}", s in text)


def startwerte(sim):
    block = re.search(r'data-sim="%s">(.*?)</div>\s*<p class="messwerte"' % sim, text, re.S).group(1)
    return dict(re.findall(r'name="(\w+)"[^>]*wert="([\d.]+)"', block))


pruefe("inhalt.de.md: Startwerte Überlagerung 12 V / 6 V / 300 Ω", startwerte("ueberlagerung") == {"U1": "12", "U2": "6", "R3": "300"})
pruefe("inhalt.de.md: Startwerte Messung 100 Ω / 2 Ω / 5000 Ω", startwerte("messung") == {"R": "100", "RA": "2", "RV": "5000"})
pruefe("inhalt.de.md: Vorwiderstände R1 = 100 Ω, R2 = 200 Ω im Text", "R_1 = 100\\,\\Omega" in text and "R_2 = 200\\,\\Omega" in text)
pruefe("inhalt.de.md: genau 6 Kurzfragen", text.count("<lp-kurzfrage") == 6)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)
pruefe("artefakt.json: originalitaet ungeprüft markiert", daten.get("originalitaet") == "ungeprüft")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
