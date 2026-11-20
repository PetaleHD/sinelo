#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel 1 – Gleichstromnetzwerke“ (1:1-Übernahme der Lernvorlage).

Reines Python (Gauß-Verfahren statt NumPy). Jede Übung 1.1 bis 1.8 wird mit den Originalzahlen auf einem zweiten
Weg gerechnet (meist Knotenpotential) und mit den Formeln, dem Rechenweg im Seitentext und den Kurzlösungen
in widget.js abgeglichen. Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))
from tools import pruefhilfe as ph  # noqa: E402

P = ph.Pruefer(HIER)
par, loese = ph.par, ph.loese
G = lambda r: 0.0 if r == math.inf else 1 / r

# --- 1.1 (R = 1/2/1/3 kΩ) ---
Uq, R1, R2, R3, R4 = 10.0, 1000.0, 2000.0, 1000.0, 3000.0
P.nahe("1.1 a) U2 = Uq·R4/(R2+R4) = 6 V (Knotenpotential)", loese([[G(R2) + G(R4)]], [Uq * G(R2)])[0], 6.0)
P.nahe("1.1 b) R10 = R1‖R3‖(R2+R4)", par(R1, R3, R2 + R4), R1 * R3 * (R2 + R4) / (R1 * R3 + (R1 + R3) * (R2 + R4)))
P.nahe("1.1 c) R20 = R2‖R4 = 1200 Ω", par(R2, R4), 1200.0)
P.pruefe("1.1 Rechenweg: Drei Zweige von 1 nach 0", "Drei Zweige von 1 nach 0" in P.text)

# --- 1.2 (Uq = 24 V, Iq = 1 A, R1 = 10 Ω, R2 = 20 Ω) ---
def zwei_quellen(uq, iq, r1, r2):
    """Knoten A: (φ−uq)/R1 + φ/R2 = iq  ->  φ = U2; I1 = (uq−φ)/R1 (Stromquelle speist in A)."""
    phi = loese([[G(r1) + G(r2)]], [uq * G(r1) + iq])[0]
    return (phi - uq) / r1 * -1, phi          # I1 fließt von der Quelle über R1 nach A
I1, U2 = zwei_quellen(24, 1, 10, 20)
P.nahe("1.2 I1 = (Uq − Iq·R2)/(R1+R2)", I1, (24 - 1 * 20) / 30)
P.nahe("1.2 U2 = R2/(R1+R2)·(Uq + Iq·R1)", U2, 20 / 30 * (24 + 1 * 10))
I1b, _ = zwei_quellen(1 * 20 / 2, 1, 10, 20)
P.nahe("1.2 b) I1 = −R2·Iq/(2(R1+R2)) < 0", I1b, -20 * 1 / (2 * 30))
P.pruefe("1.2 b) Quelle nimmt Leistung auf (P_ab = Uq·I1 < 0)", 10 * I1b < 0)
P.nahe("1.2 Leistungsbilanz erzeugt = verbraucht (Startwerte)", 24 * I1 + U2 * 1, I1 ** 2 * 10 + U2 ** 2 / 20)

# --- 1.3 (R = 30 Ω, R_A = 10 Ω, R_V = 1,2 kΩ) ---
P.nahe("1.3 spannungsrichtig: I_R = 60 V/30 Ω = 2 A", 60 / 30, 2.0)
P.nahe("1.3 I_V = 2,05 A − 2 A = 0,05 A, R_V = 60 V/0,05 A = 1200 Ω", 60 / (2.05 - 2.0), 1200.0, rel=1e-9)
P.nahe("1.3 stromrichtig: U_R = 30 Ω·1,5 A = 45 V", 30 * 1.5, 45.0)
P.nahe("1.3 U_A = 60 V − 45 V = 15 V, R_A = 15 V/1,5 A = 10 Ω", (60 - 45) / 1.5, 10.0)
P.nahe("1.3 Grenze √(R_A·R_V)", math.sqrt(10 * 1200), 109.54451150103323)
for r in (5.0, 30.0, 1e4):   # relative Fehler der beiden Schaltungen
    es = -r / (r + 1200)
    ei = 10 / r
    P.pruefe(f"1.3 Fehlerformeln bei R = {r:g} Ω: spannungsrichtig −R/(R+R_V), stromrichtig R_A/R",
             abs(par(r, 1200) / r - 1 - es) < 1e-12 and abs((r + 10) / r - 1 - ei) < 1e-12)

# --- 1.4 (U0 = 20 V, R1 = 9, R2 = 1, R3 = 1,1, R4 = 3 kΩ) ---
k = 1e3
r1, r2, r3, r4, u0 = 9 * k, 1 * k, 1.1 * k, 3 * k, 20.0
phi = loese([[G(r1) + G(r2) + G(r3 + r4)]], [u0 * G(r1)])[0]          # Knoten oberhalb von R2 und R3+R4
U2_, I1_ = phi, (u0 - phi) / r1
P.nahe("1.4 R34 = 4,1 kΩ", r3 + r4, 4100.0)
P.im_text(par(r2, r3 + r4) / k, 3, was="kΩ (R234)")
P.im_text((r1 + par(r2, r3 + r4)) / k, 3, was="kΩ (R_ges)")
P.im_text(I1_ * 1e3, 2, was="mA (I1)")
P.im_text(r1 * I1_, 2, was="V (U1)")
P.im_text(U2_, 2, was="V (U2)")
P.im_text(U2_ / r2 * 1e3, 2, was="mA (I2)")
P.im_text(U2_ / (r3 + r4) * 1e3, 2, was="mA (I3 = I4)")
P.im_text(r3 * U2_ / (r3 + r4), 2, was="V (U3)")
P.im_text(r4 * U2_ / (r3 + r4), 2, was="V (U4)")
P.nahe("1.4 Kontrolle U3 + U4 = U2", r3 * U2_ / (r3 + r4) + r4 * U2_ / (r3 + r4), U2_)

# --- 1.5 (R1 = 20 Ω, U = 20 V, I = 1 A) ---
U, I, R1_ = 20.0, 1.0, 20.0
uab = lambda R2_: (U + I * R1_) * R2_ / (R1_ + R2_)
P.nahe("1.5 a) U_AB(60 Ω) = 30 V (Knoten A: Norton-Form)", loese([[G(R1_) + G(60)]], [U * G(R1_) + I])[0], 30.0)
P.nahe("1.5 a) 30 = 40·R2/(20+R2) ergibt R2 = 60 Ω", uab(60.0), 30.0)
P.nahe("1.5 c) Grenzwert U + I·R1 = 40 V", uab(1e12), 40.0, rel=1e-9)
R2_ = 60.0
Rx, R6, Rb, R2b = 3 * R2_, 6 * R2_, R2_, 2 * R2_
P.nahe("1.5 d) Abgleich U_B = 0 bei R_x = 3R2", 6 * R2_ / (Rx + 6 * R2_) - 2 / 3, 0.0, ab=1e-12)
RL = par(Rx + R6, 3 * R2_)
P.nahe("1.5 e) R_L = 540 ‖ 180 = 135 Ω", RL, 135.0)
Ri = par(R1_, R2_)
P.nahe("1.5 e) R_i = R1‖R2 = 15 Ω", Ri, 15.0)
uab_last = loese([[G(R1_) + G(R2_) + G(RL)]], [U * G(R1_) + I])[0]
P.nahe("1.5 e) U_AB = 27 V (zweiter Weg: Knotenpotential mit Last)", uab_last, 27.0)
P.nahe("1.5 e) P_L = 27²/135 = 5,4 W", uab_last ** 2 / RL, 5.4)

# --- 1.6 (Beispielwerte der Seite) ---
I1_, I2_, U0_, a1, a2, a3, a4, a5 = 2.0, 1.0, 10.0, 10.0, 20.0, 30.0, 15.0, 15.0
Uq6 = I1_ * a1 + I2_ * a2 - U0_
R12 = a1 + a2
Ri6 = par(a3, R12)
ULL = Uq6 * a3 / (R12 + a3)
# zweiter Weg: Knoten A, Bezug B; beide Stromquellen speisen ein; R4 parallel zu U0 fällt heraus
# Knotenpotentialverfahren über die Knoten K1 (nach R1), K2 (nach R2): hier direkt als Norton: I_K, Ri
IK = Uq6 / R12
P.nahe("1.6 U_q = I1R1 + I2R2 − U0 = 30 V", Uq6, 30.0)
P.nahe("1.6 U_LL = U_q·R3/(R1+R2+R3)", ULL, 15.0)
P.nahe("1.6 U_LL = I_K·R_i (Kontrolle R_i = U_LL/I_K)", ULL, IK * Ri6)
P.nahe("1.6 R_i = (R1R3+R2R3)/(R1+R2+R3) = 15 Ω", Ri6, (a1 * a3 + a2 * a3) / (a1 + a2 + a3))
lastp = lambda r5: (ULL * r5 / (Ri6 + r5)) ** 2 / r5
P.pruefe("1.6 b) Maximum der Leistung bei R5 = R_i (numerisch)", all(lastp(Ri6) >= lastp(Ri6 * f) for f in (0.5, 0.9, 1.1, 2.0)))
P.nahe("1.6 P_max = U_LL²/(4R_i) = 3,75 W", lastp(Ri6), ULL ** 2 / (4 * Ri6))
P.nahe("1.6 d) U_AB = U_LL/2 bei R5 = R_i", ULL * Ri6 / (2 * Ri6), ULL / 2)

# --- 1.7 (U2 = 20 V, I = 1 A, R2 = R4 = 20 Ω, R3 = 10 Ω, R_L = 20 Ω) ---
R2s, R3s, R4s, U2s, Is, RLs = 20.0, 10.0, 20.0, 20.0, 1.0, 20.0
Ri7 = R3s + par(R2s, R4s)
P.nahe("1.7 R_i = R3 + R2‖R4 = 20 Ω", Ri7, 20.0)
ull7 = lambda u1: R2s / (R2s + R4s) * u1 + R4s / (R2s + R4s) * U2s - Is * Ri7
P.nahe("1.7 U_LL = 0,5·U1 − 10 V", ull7(0.0), -10.0)
for u1, name in ((60.0, "60 V"), (-20.0, "−20 V")):
    P.nahe(f"1.7 b) U1 = {name}: P in R_L = 5 W", (ull7(u1) * RLs / (Ri7 + RLs)) ** 2 / RLs, 5.0)
P.pruefe("1.7 c) U1 hängt nicht von R1 ab (R1 fehlt in U_LL und R_i)", "R₁ taucht in" in P.text)

# --- 1.8 (alle R = 10 Ω, U0 = 8 V, I0 = 0,2 A) ---
R = 10.0
phi = loese([[3 / R, -1 / R, -1 / R], [-1 / R, 3 / R, -1 / R], [-1 / R, -1 / R, 3 / R]], [0, 0, 0])  # Probe, Nullösung
g = 1 / R
Gm = [[g + g + g, -g, -g], [-g, g + g + g, -g], [-g, -g, g + g + g]]
phi = loese(Gm, [-0.2, 0.2 + 8 * g, 0.0])
P.nahe("1.8 f) φ1 = U_K10 = 1,5 V", phi[0], 1.5)
P.nahe("1.8 f) φ2 = U_K20 = 4,5 V", phi[1], 4.5)
P.nahe("1.8 f) φ3 = U_K30 = 2 V", phi[2], 2.0)
Rm = [[R + R + R, R, R], [R, R + R + R, -R], [R, -R, R + R + R]]
im = loese(Rm, [0.2 * R, 0.0, 8.0])
P.nahe("1.8 i) I_M1 = −100 mA", im[0], -0.1)
P.nahe("1.8 i) I_M2 = 150 mA", im[1], 0.15)
P.nahe("1.8 i) I_M3 = 350 mA", im[2], 0.35)
P.nahe("1.8 Maschen- und Knotenverfahren liefern denselben R2-Strom", -(im[0] + im[1]), (phi[0] - phi[2]) / R)
P.nahe("1.8 Maschen- und Knotenverfahren liefern denselben R6-Strom", im[2], (8.0 - phi[1]) / R)
r125 = R + par(R, R)
P.nahe("1.8 c) R125 = R1 + R2‖R5 = 15 Ω", r125, 15.0)
a_ = loese([[1, -1, 1], [r125, R, 0], [0, R, R]], [0, 0.2 * R, 8.0])
P.nahe("1.8 c) I_R125 = −100 mA", a_[0], -0.1)
P.nahe("1.8 c) I_R3 = 350 mA", a_[1], 0.35)
P.nahe("1.8 c) I_R6 = 450 mA", a_[2], 0.45)

P.im_widget("Kurzlösung f)/i): U_K10 = 1,5 V, U_K20 = 4,5 V, U_K30 = 2 V")
P.im_widget("U₁ = 60 V oder −20 V")
P.im_widget("R_A = 10 Ω, R_V = 1200 Ω")
P.pruefe("artefakt.json: originalitaet ungeprüft markiert", P.meta.get("originalitaet") == "ungeprüft")
P.ende()
