#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel 2 – Elektrostatisches Feld und Kapazität“ (1:1-Übernahme der Lernvorlage).

Reines Python. Feldüberlagerung komponentenweise, Kapazitäten mit Knotenpotentialverfahren (Gauß) und mit
Reihen-/Parallelregeln, Füllstand-Kondensator durch numerische Integration von D.
Der Wert „≈150 V/cm“ der Vorlage wurde auf 151,2 V/cm korrigiert (genauer Wert 151,17 V/cm).
Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))
from tools import pruefhilfe as ph  # noqa: E402

P = ph.Pruefer(HIER)
K = 9e9


def feld(q, qx, qy, x, y, er=1.0):
    dx, dy = x - qx, y - qy
    r = math.hypot(dx, dy)
    e = K * q / (er * r * r)
    return e * dx / r, e * dy / r


# --- 2.1 (a = 0,1 m, Q1 = 1,6e-16 As bei (0|0), Q2 = 12,5e-16 As bei (0|3a), P = (4a|0)) ---
a = 0.1
kc = 3.6 * 1.0 ** 2 / (2e-5) ** 2
P.nahe("2.1 a) k_C = F·r²/(Q1Q2) = 0,9e10 Nm²/C²", kc, 0.9e10)
P.nahe("2.1 a) k_C = 1/(4π·ε0) mit ε0 = 8,854e-12 F/m (auf 0,2 % genau)", 1 / (4 * math.pi * 8.854e-12), 9e9, rel=2e-3)
E1 = feld(1.6e-16, 0, 0, 4 * a, 0)
E2 = feld(12.5e-16, 0, 3 * a, 4 * a, 0)
Er = (E1[0] + E2[0], E1[1] + E2[1])
P.nahe("2.1 c) E1P = 9 µV/m·e_x", E1[0], 9e-6, rel=1e-9)
P.nahe("2.1 c) E2P_x = 36 µV/m", E2[0], 36e-6, rel=1e-9)
P.nahe("2.1 c) E2P_y = −27 µV/m", E2[1], -27e-6, rel=1e-9)
P.nahe("2.1 d) E_res_x = 45 µV/m", Er[0], 45e-6, rel=1e-9)
P.nahe("2.1 d) E_res_y = −27 µV/m", Er[1], -27e-6, rel=1e-9)
P.nahe("2.1 d) |E_res| ≈ 52,5 µV/m", math.hypot(*Er), 52.5e-6, rel=2e-3)
P.nahe("2.1 Abstand Q2–P = 5a = 0,5 m", math.hypot(4 * a, 3 * a), 0.5)
P.im_text(math.hypot(*Er) * 1e6, 1, was="µV/m (Betrag)")

# --- 2.2 (q1 = q2 = 5,04 nC bei x = ∓5 cm, P(−1 cm | 4 cm), q3 = −10 nC) ---
q = 5.04e-9
c = 0.05
Ex = lambda x: K * (q / (x + c) ** 2 - q / (x - c) ** 2)
P.nahe("2.2 b) q/(4πε0) = 45,36 Vm", K * q, 45.36)
P.nahe("2.2 b) E(2 cm) = −0,411 kV/cm", Ex(0.02) / 1e5, -0.4114, rel=2e-3)
P.nahe("2.2 E(0) = 0 (gleich große Ladungen)", Ex(0.0), 0.0, ab=1e-6)
for x, soll in ((0.03, 1.0631), (0.04, 4.48)):
    P.nahe(f"2.2 Kurzlösung E({x * 100:g} cm) = ∓{soll} kV/cm", abs(Ex(x)) / 1e5, soll, rel=2e-3)
P.nahe("2.2 E(−x) = −E(x)", Ex(-0.03), -Ex(0.03))
e1 = feld(q, -c, 0, -0.01, 0.04)
e2 = feld(q, c, 0, -0.01, 0.04)
P.nahe("2.2 c) E1 = 141,8 V/cm", math.hypot(*e1) / 100, 141.75, rel=1e-3)
P.nahe("2.2 c) E2 = 87,2 V/cm", math.hypot(*e2) / 100, 87.23, rel=1e-3)
eres = math.hypot(e1[0] + e2[0], e1[1] + e2[1])
P.nahe("2.2 c) E_res = 151,2 V/cm (korrigiert, Vorlage: ≈150)", eres / 100, 151.17, rel=1e-4)
P.nahe("2.2 d) F = |q3|·E_res = 151,2 µN (korrigiert, Vorlage: 150 µN)", 10e-9 * eres * 1e6, 151.17, rel=1e-4)
P.im_text(eres / 100, 1, was="V/cm (korrigiert)")
P.pruefe("2.2 Text enthält nicht mehr ≈150", "150\\,\\tfrac{\\text{V}}{\\text{cm}}" not in P.text)

# --- 2.3 (U = 100 V, a = 10 cm, b = 20 cm, d = 1 cm, εr = 3, h = 40 %) ---
e0, er, U, a_, b, d = 8.854e-12, 3.0, 100.0, 0.10, 0.20, 0.01
h = 0.4 * b
C = e0 * a_ / d * ((er - 1) * h + b)
Q = ph.integral(lambda z: (er if z < h else 1.0) * e0 * (U / d) * a_, 0, b, 40000)     # Ladung = ∫ D·a dz
P.nahe("2.3 b) C = Q/U (numerische Integration von D)", Q / U, C, rel=1e-4)
P.nahe("2.3 b) C = C1 + C2 (parallel)", C, e0 * er * a_ * h / d + e0 * a_ * (b - h) / d)
P.nahe("2.3 D1/D2 = εr", er * e0 * U / d / (e0 * U / d), er)

# --- 2.4 (alle C gleich, Zweige wie im Schaltbild) ---
ser = lambda x, y: x * y / (x + y)
c1234 = ser(3.0, 1.0)
cab = ser(c1234 + 1.0, 2.0) + 1.0
P.nahe("2.4 C_AB = 29/15·C (Reihen-/Parallelregeln)", cab, 29 / 15)
# zweiter Weg: Knotenpotentiale N1, N2 mit U_AB = 1 (A = 1, B = 0); C1..C3 (A–N1), C4 (N1–N2), C5 (A–N2), C7, C8 (N2–B), C6 (A–B)
Gm = [[3 + 1, -1], [-1, 1 + 1 + 2]]
n1, n2 = ph.loese(Gm, [3.0, 1.0])
Qges = 3 * (1 - n1) + 1 * (1 - n2) + 1.0
P.nahe("2.4 C_AB aus Ladungen (Knotenpotentiale)", Qges, 29 / 15)
for name, u, soll in (("U1 = U2 = U3", 1 - n1, 2 / 15), ("U4", n1 - n2, 6 / 15), ("U5", 1 - n2, 8 / 15), ("U7 = U8", n2, 7 / 15)):
    P.nahe(f"2.4 {name} = {round(soll * 15)}/15·U_AB", u, soll)
for s in ("29", "14"):
    P.pruefe(f"2.4 Rechenweg nennt {s}/15", s in P.text)

# --- 2.5 (4 Luftzellen, 3 Dielektrikumszellen) ---
for er5 in (1.0, 4.0, 9.5):
    P.nahe(f"2.5 b) C_ges/C_L = 4 + 3·εr bei εr = {er5}", sum(1.0 if i % 2 == 0 else er5 for i in range(7)), 4 + 3 * er5)
P.nahe("2.5 c) innere Platte ±C_L(1+εr)U (εr = 4)", 1.0 + 4.0, 5.0)
P.im_widget("C_ges = ε₀al/d·(4 + 3ε_r)")
P.im_widget("151,2 V/cm")
P.pruefe("artefakt.json: originalitaet ungeprüft markiert", P.meta.get("originalitaet") == "ungeprüft")
P.ende()
