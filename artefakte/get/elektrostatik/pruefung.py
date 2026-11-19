#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel: Elektrostatik“.

Reines Python (kein NumPy/SymPy auf dem Pi). Geprüft werden:
  1. Aufgabe (Punktladungen): Abstände, Einzelfelder, vektorielle Summe, Kraft, Potential. Das Potential wird
     zusätzlich numerisch aus dem Feld bestimmt (Linienintegral von P bis weit weg), das Feld aus dem Potential
     (negativer Gradient, Differenzenquotient).
  2. Füllstandskondensator: Längsschichtung gegen die Rechnung über Q/U aus D, Grenzfälle
  3. Kapazitiver Teiler und Reihen-/Parallelschaltung, Kurzfragen
  4. Zahlen in widget.js, inhalt.de.md, aufgaben.json und kurzfragen.json, Startwerte der Regler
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


E0 = 8.8541878128e-12
K = 1 / (4 * math.pi * E0)

daten = json.loads((HIER / "artefakt.json").read_text(encoding="utf-8"))
A = daten["aufgabe"]
Q1, Q2, Q3 = A["Q1_nC"] * 1e-9, A["Q2_nC"] * 1e-9, A["q3_nC"] * 1e-9
P = tuple(A["P"])
POS = [(0.0, 0.0), tuple(A["Q2_pos"])]
QS = [Q1, Q2]


def feld(x, y):
    """Feldvektor aller Punktladungen im Punkt (x, y)."""
    ex = ey = 0.0
    for q, (px, py) in zip(QS, POS):
        dx, dy = x - px, y - py
        r = math.hypot(dx, dy)
        ex += K * q * dx / r ** 3
        ey += K * q * dy / r ** 3
    return ex, ey


def potential(x, y):
    return sum(K * q / math.hypot(x - px, y - py) for q, (px, py) in zip(QS, POS))


# ---------- 1. Aufgabe ----------
print(f"Aufgabe: Q1={Q1:.1e} C bei {POS[0]}, Q2={Q2:.1e} C bei {POS[1]}, P={P}")
pruefe("Konstante 1/(4 pi eps0) = 8,988e9 und rund 9e9", round(K / 1e9, 3) == 8.988 and abs(K - 9e9) / 9e9 < 0.002)
r1 = math.hypot(P[0] - POS[0][0], P[1] - POS[0][1])
r2 = math.hypot(P[0] - POS[1][0], P[1] - POS[1][1])
pruefe("Schritt 1: r1 = r2 = 0,13 m (5-12-13-Dreieck)", nahe(r1, 0.13) and nahe(r2, 0.13))
E1 = K * abs(Q1) / r1 ** 2
E2 = K * abs(Q2) / r2 ** 2
pruefe("Schritt 2: E1 = 2127 V/m", round(E1) == 2127, f"{E1:.2f}")
pruefe("Schritt 2: E2 = 1064 V/m, halb so groß wie E1", round(E2) == 1064 and nahe(E2 * 2, E1))
ex1, ey1 = K * Q1 * P[0] / r1 ** 3, K * Q1 * P[1] / r1 ** 3
ex2, ey2 = K * Q2 * (P[0] - 0.10) / r2 ** 3, K * Q2 * P[1] / r2 ** 3
pruefe("Schritt 3: E1 = (818,2 | 1963,6) V/m", round(ex1, 1) == 818.2 and round(ey1, 1) == 1963.6)
pruefe("Schritt 3: E2 = (409,1 | -981,8) V/m (zeigt zu Q2 hin)", round(ex2, 1) == 409.1 and round(ey2, 1) == -981.8)
ex, ey = feld(*P)
pruefe("Schritt 3: Summe stimmt mit feld() überein", nahe(ex, ex1 + ex2) and nahe(ey, ey1 + ey2))
pruefe("Schritt 3: E = (1227,2 | 981,8) V/m", round(ex, 1) == 1227.2 and round(ey, 1) == 981.8)
E = math.hypot(ex, ey)
pruefe("Schritt 3: |E| = 1571,6 V/m", round(E, 1) == 1571.6, f"{E:.4f}")
pruefe("Schritt 3: Winkel 38,7 Grad", round(math.degrees(math.atan2(ey, ex)), 1) == 38.7)
pruefe("Schritt 3: Beträge zu addieren wäre falsch (E1 + E2 = 3191)", abs((E1 + E2) - E) > 1000)
F = abs(Q3) * E
pruefe("Schritt 4: F = 7,858 µN", round(F * 1e6, 3) == 7.858, f"{F*1e6:.5f} µN")
fx, fy = Q3 * ex, Q3 * ey
pruefe("Schritt 4: Kraft zeigt entgegen E (negative Ladung), -141 Grad", fx < 0 and fy < 0 and round(math.degrees(math.atan2(fy, fx))) == -141)
phi = potential(*P)
pruefe("Schritt 5: phi = 138,3 V", round(phi, 1) == 138.3, f"{phi:.4f}")
pruefe("Schritt 5: phi = k (Q1+Q2)/0,13 wegen r1 = r2", nahe(phi, K * (Q1 + Q2) / 0.13))
# Feld = -grad phi (Differenzenquotient)
h = 1e-6
gx = -(potential(P[0] + h, P[1]) - potential(P[0] - h, P[1])) / (2 * h)
gy = -(potential(P[0], P[1] + h) - potential(P[0], P[1] - h)) / (2 * h)
pruefe("E = -grad phi (Differenzenquotient)", nahe(gx, ex, rel=1e-5) and nahe(gy, ey, rel=1e-5), f"({gx:.2f} | {gy:.2f})")
# Potential = Linienintegral des Feldes von P radial nach außen bis weit weg (Simpson, Schritt in r mit Ursprung bei Mitte)
mx, my = 0.05, 0.0
rr0 = math.hypot(P[0] - mx, P[1] - my)
ux, uy = (P[0] - mx) / rr0, (P[1] - my) / rr0
def f(s):
    ex_, ey_ = feld(mx + ux * s, my + uy * s)
    return ex_ * ux + ey_ * uy
n, s0, s1 = 200000, rr0, rr0 + 4000.0
hh = (s1 - s0) / n
integral = f(s0) + f(s1) + sum(f(s0 + i * hh) * (4 if i % 2 else 2) for i in range(1, n))
integral *= hh / 3
pruefe("phi = Linienintegral von E bis weit weg (Simpson, bis 4 km)", nahe(integral, phi, rel=2e-3), f"{integral:.4f} V vs {phi:.4f} V")

# ---------- 2. Füllstandskondensator ----------
a, b, d, U = 0.04, 0.10, 0.001, 10.0
def kap(hh_, er):
    return E0 * a / d * ((er - 1) * hh_ + b)
def kap_ueber_D(hh_, er):
    """Ladung aus D = eps*E mit E = U/d in beiden Bereichen, C = Q/U."""
    Eg = U / d
    Q = E0 * er * Eg * a * hh_ + E0 * Eg * a * (b - hh_)
    return Q / U
for hh_, er in ((0.0, 2.3), (0.04, 2.3), (0.10, 2.3), (0.05, 80.0), (0.07, 1.0)):
    pruefe(f"Füllstand: C über D gleich C aus Formel bei h={hh_}, er={er}", nahe(kap(hh_, er), kap_ueber_D(hh_, er)))
pruefe("Füllstand: Parallelschaltung C1 + C2", nahe(kap(0.04, 2.3), E0 * 2.3 * a * 0.04 / d + E0 * a * 0.06 / d))
pruefe("Füllstand: leer 35,4 pF, voll er mal so viel", round(kap(0, 2.3) * 1e12, 1) == 35.4 and nahe(kap(b, 2.3), 2.3 * kap(0, 2.3)))
pruefe("Füllstand: C(h=4 cm, er=2,3) = 53,8 pF, Q = 538 pC", round(kap(0.04, 2.3) * 1e12, 1) == 53.8 and round(kap(0.04, 2.3) * U * 1e12) == 538)
pruefe("Füllstand: E = 10 kV/m, D oben 88,5 nC/m²", nahe(U / d, 1e4) and round(E0 * (U / d) * 1e9, 1) == 88.5)
pruefe("Füllstand: C steigt linear mit h", nahe(kap(0.06, 2.3) - kap(0.04, 2.3), kap(0.08, 2.3) - kap(0.06, 2.3)))
# Kurzfrage 4: halbe Fläche er = 3
pruefe("Kurzfrage 4: halbe Fläche gefüllt, er = 3 -> Faktor 2", nahe((0.5 * 3 + 0.5 * 1), 2.0))
# Querschichtung als Gegenstück: Reihenschaltung zweier Hälften d/2 (er = 3 und 1)
cq = 1 / (1 / (E0 * 3 * a * b / (d / 2)) + 1 / (E0 * 1 * a * b / (d / 2)))
pruefe("Querschichtung (Reihe) liefert 1,5 mal C_Luft, nicht 2 (anderes Ergebnis als Längsschichtung)", nahe(cq / (E0 * a * b / d), 1.5))

# ---------- 3. Kapazitive Teiler, Reihe und Parallel ----------
def reihe(c1, c2):
    return c1 * c2 / (c1 + c2)
pruefe("Kurzfrage 5: 3 µF in Reihe mit 6 µF = 2 µF", nahe(reihe(3.0, 6.0), 2.0))
Q = reihe(3.0, 6.0) * 18.0
pruefe("Kurzfrage 6: Ladung 36 µC, U1 = 12 V, U2 = 6 V", nahe(Q, 36.0) and nahe(Q / 3.0, 12.0) and nahe(Q / 6.0, 6.0))
pruefe("Teiler: U1 + U2 = U und C1 U1 = C2 U2", nahe(12 * 40 / 50 + 12 * 10 / 50, 12.0) and nahe(10 * (12 * 40 / 50), 40 * (12 * 10 / 50)))
pruefe("Teiler Startwerte: U1 = 9,6 V, U2 = 2,4 V, C_ges = 8 nF, Q = 96 nC",
       nahe(12 * 40 / 50, 9.6) and nahe(12 * 10 / 50, 2.4) and nahe(reihe(10.0, 40.0), 8.0) and nahe(reihe(10.0, 40.0) * 12, 96.0))
pruefe("Teiler: C1 = C2 ergibt C/2", nahe(reihe(7.0, 7.0), 3.5))
pruefe("Kurzfrage 1: doppelter Abstand, Viertel der Kraft", nahe(K * Q1 * Q2 / (2 * 0.1) ** 2, K * Q1 * Q2 / 0.1 ** 2 / 4))
pruefe("Kurzfrage 3: sqrt(3^2 + 4^2) = 5", nahe(math.hypot(3, 4), 5.0))

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: Aufgabenwerte wie artefakt.json", all(w[x] == A[x] for x in A))
pruefe("aufgaben.json: Sollwert E", nahe(ANTWORTEN[0], E, rel=1e-4))
pruefe("aufgaben.json: Sollwert F", nahe(ANTWORTEN[1], F * 1e6, rel=1e-4))
pruefe("aufgaben.json: Sollwert phi", nahe(ANTWORTEN[2], phi, rel=1e-4))
pruefe("widget.js: Feldkonstante wie hier", f"{E0:.10e}".startswith("8.8541878128e-12") and "8.8541878128e-12" in widget)
pruefe("widget.js: Füllstandsgeometrie 4 cm, 10 cm, 1 mm, 10 V", "A_BREITE = 0.04, B_HOEHE = 0.10, D_ABSTAND = 0.001, U_FUELL = 10" in widget)

# ---------- Abgleich mit inhalt.de.md ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 3 Antwortfelder", len(ANTWORTEN) == 3)
for wert in ("1571.645", "7.8582", "138.27"):
    pruefe(f"inhalt.de.md: richtig-Wert {wert}", f'richtig="{wert}"' in text)
for s in ("1571{,}6", "7{,}858", "138{,}3", "2127", "1064", "818{,}2", "1963{,}6", "409{,}1", "-981{,}8", "1227{,}2", "981{,}8", "38{,}7"):
    pruefe(f"inhalt.de.md nennt {s}", s in text)


def startwerte(sim):
    block = re.search(r'data-sim="%s">(.*?)</div>\s*<p class="messwerte"' % sim, text, re.S).group(1)
    return dict(re.findall(r'name="(\w+)"[^>]*wert="([\d.]+)"', block))


pruefe("inhalt.de.md: Startwerte Füllstand 4 cm / 2,3", startwerte("fuellstand") == {"h": "4", "er": "2.3"})
pruefe("inhalt.de.md: Startwerte Teiler 12 V / 10 nF / 40 nF", startwerte("teiler") == {"U": "12", "C1": "10", "C2": "40"})
pruefe("inhalt.de.md: genau 6 Kurzfragen", text.count("<lp-kurzfrage") == 6)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)
pruefe("artefakt.json: originalitaet ungeprüft markiert", daten.get("originalitaet") == "ungeprüft")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
