#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel 3 – Stationäres elektrisches Strömungsfeld“ (1:1-Übernahme der Lernvorlage).

Reines Python. Jeder Rechenweg wird mit den Originalzahlen nachgerechnet; Integrale (Potential, Schrittspannung,
ρ(x)) zusätzlich numerisch mit der Trapezregel. Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))
from tools import pruefhilfe as ph  # noqa: E402

P = ph.Pruefer(HIER)

# --- 3.1 (Kern a = 0,6 mm Cu, Mantel b = 0,2 mm Ag, l = 1 m) ---
a, b, l = 0.6, 0.2, 1.0
kc, ka, ac, aa = 56.0, 62.5, 3.9e-3, 3.8e-3
Ac, Aa = math.pi * a ** 2, math.pi * ((a + b) ** 2 - a ** 2)
P.nahe("3.1 A_Cu = 1,131 mm²", Ac, 1.131, rel=1e-3)
P.nahe("3.1 A_Ag = 0,880 mm²", Aa, 0.880, rel=1e-3)
Rc, Ra = l / (kc * Ac), l / (ka * Aa)
P.nahe("3.1 a) R_Cu = 15,79 mΩ", Rc * 1e3, 15.79, rel=1e-3)
P.nahe("3.1 a) R_Ag = 18,19 mΩ", Ra * 1e3, 18.19, rel=1e-3)
R100c, R100a = Rc * (1 + ac * 80), Ra * (1 + aa * 80)
P.nahe("3.1 b) R_Cu(100 °C) = 20,72 mΩ (Vorlage: 20,71, Rundungsfehler)", R100c * 1e3, 20.72, rel=1e-3)
P.nahe("3.1 b) R_Ag(100 °C) = 23,72 mΩ", R100a * 1e3, 23.72, rel=1e-3)
P.nahe("3.1 c) R_ges(20 °C) = 8,45 mΩ", ph.par(Rc, Ra) * 1e3, 8.45, rel=2e-3)
P.nahe("3.1 c) R_ges(100 °C) = 11,06 mΩ", ph.par(R100c, R100a) * 1e3, 11.06, rel=2e-3)
# zweiter Weg: Leitwerte addieren
P.nahe("3.1 G_ges = G_Cu + G_Ag", 1 / ph.par(Rc, Ra), 1 / Rc + 1 / Ra)
for v, nk, was in ((Rc * 1e3, 2, "mΩ"), (Ra * 1e3, 2, "mΩ"), (R100c * 1e3, 2, "mΩ"), (R100a * 1e3, 2, "mΩ"), (ph.par(Rc, Ra) * 1e3, 2, "mΩ"), (ph.par(R100c, R100a) * 1e3, 2, "mΩ")):
    P.im_text(v, nk, was=was)

# --- 3.2 (Beispielwerte der Seite: I = 10 A, κ1 = 5,6e7, κ2 = 1e6 S/m, l1 = 50 cm, l2 = 30 cm, b = 2 mm, h = 1 mm) ---
I, k1, k2, l1, l2, bb, hh = 10.0, 5.6e7, 1e6, 0.5, 0.3, 2e-3, 1e-3
A = bb * hh
J = I / A
E1, E2 = J / k1, J / k2
U12 = E1 * l1 + E2 * l2
P.nahe("3.2 J = I/(bh)", J, 5e6)
P.nahe("3.2 c) U12 = I/(bh)(l1/κ1 + l2/κ2)", U12, J * (l1 / k1 + l2 / k2))
P.nahe("3.2 d) R12 = l1/(κ1bh) + l2/(κ2bh) = U12/I", l1 / (k1 * A) + l2 / (k2 * A), U12 / I)
P.nahe("3.2 e) P1 + P2 = U12·I", l1 / (k1 * A) * I ** 2 + l2 / (k2 * A) * I ** 2, U12 * I)
P.nahe("3.2 E springt im Verhältnis κ2/κ1", E1 / E2, k2 / k1)
U_num = ph.integral(lambda x: (E1 if x < l1 else E2), 0, l1 + l2, 60000)
P.nahe("3.2 U12 = ∫E dx (numerisch)", U_num, U12, rel=1e-4)

# --- 3.3 (I = 1 kA, κ_E = 1e-4 S/m, c = 10 m, s = 0,75 m) ---
I3, kE, c, s = 1000.0, 1e-4, 10.0, 0.75
Uf = I3 / (2 * math.pi * kE) * s / (c ** 2 - s ** 2 / 4)
Ue = ph.integral(lambda r: I3 / (2 * math.pi * kE * r * r), c - s / 2, c + s / 2)
P.nahe("3.3 c) U = ∫E dr (numerisch) = I/(2πκ)·s/(c²−s²/4)", Ue, Uf, rel=1e-8)
P.nahe("3.3 d) U ≈ 12 kV", Uf, 11953.0, rel=2e-3)
P.nahe("3.3 d) Faktor I/(2πκ) = 1,59e6 V", I3 / (2 * math.pi * kE), 1.59e6, rel=2e-3)
P.nahe("3.3 d) s/(c² − s²/4) = 7,51e-3 1/m", s / (c ** 2 - s ** 2 / 4), 7.51e-3, rel=2e-3)
P.nahe("3.3 d) Zähler/Nenner 0,75/(100 − 0,14)", s / (100 - 0.14), 0.75 / 99.86)
P.nahe("3.3 J(c) = I/(2πc²), Halbkugelfläche 2πr²", I3 / (2 * math.pi * c ** 2), I3 / (0.5 * 4 * math.pi * c ** 2))

# --- 3.4 (ρ0 = 0,314 Ωmm²/m, r0 = 3 mm, ρ(x) = ρ0(1 − x/2a)) ---
rho0, r0 = 0.314, 3.0
A4 = math.pi * r0 ** 2
a_len = 4 * A4 * 1.0 / (3 * rho0)
P.nahe("3.4 e) a = 4πr0²R/(3ρ0) = 120 m", a_len, 120.0, rel=1e-3)
R_num = ph.integral(lambda x: rho0 * (1 - x / (2 * a_len)) / A4, 0, a_len)
P.nahe("3.4 d) R = ∫ρ(x)dx/A = ¾·aρ0/A (numerisch)", R_num, 0.75 * a_len * rho0 / A4, rel=1e-8)
P.nahe("3.4 e) R(a = 120,06 m) = 1 Ω", R_num, 1.0, rel=1e-8)
P.nahe("3.4 mittlerer spezifischer Widerstand 3/4·ρ0", ph.integral(lambda x: 1 - x / 2, 0, 1) , 0.75)

P.im_widget("U ≈ 12 kV")
P.im_widget("a = 120 m")
P.pruefe("artefakt.json: originalitaet ungeprüft markiert", P.meta.get("originalitaet") == "ungeprüft")
P.ende()
