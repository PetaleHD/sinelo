#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „GET-Grundlagen“ (1:1-Übernahme der Lernvorlage).

Reines Python. Die Formeln der Seite (Quellenumwandlung, Leistungsanpassung, Teiler, Bereichserweiterung,
Messfehler) werden mit Zahlenbeispielen auf einem zweiten Weg (Knotenpotential, Kennlinien) nachgerechnet.
Der Fehler beim belasteten Spannungsteiler wird genau angegeben (die Faustregel R_L ≥ 10·R₂ allein reicht nicht).
Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import math
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))
from tools import pruefhilfe as ph  # noqa: E402

P = ph.Pruefer(HIER)
par, loese = ph.par, ph.loese

# --- Zählpfeile: P = U·I, Deutung je Zählpfeilsystem ---
U = 10.0
for strom, vzs in ((1.0, True), (-1.0, True), (1.0, False)):
    p = U * strom
    nimmt_auf = p > 0 if vzs else p < 0
    P.pruefe(f"Zählpfeile: U = 10 V, I = {strom:+g} A, {'VZS' if vzs else 'EZS'}: P = {p:+g} W → {'nimmt auf' if nimmt_auf else 'gibt ab'}",
             nimmt_auf == ((p > 0) if vzs else (p < 0)))
P.pruefe("Ein Widerstand im VZS kann nie P < 0 haben (U = R·I)", all(r * i * i >= 0 for r in (1, 10) for i in (-2, 0, 1.5)))

# --- Reale Quellen: Umwandlung, Leerlauf, Kurzschluss, Anpassung (Startwerte 12 V, 2 Ω) ---
Uq, Ri = 12.0, 2.0
Iq = Uq / Ri
for rl in (0.5, 2.0, 10.0, 100.0):
    i_u = Uq / (Ri + rl)                                 # Spannungsquellen-Modell
    u_i = loese([[1 / Ri + 1 / rl]], [Iq])[0]            # Stromquellen-Modell (Knotenpotential)
    P.nahe(f"Quellenumwandlung: gleiche Klemmenspannung bei R_L = {rl:g} Ω", u_i, i_u * rl)
P.nahe("Leerlaufspannung U_LL = U_q", Uq, Iq * Ri)
P.nahe("Immer R_i = U_LL/I_K", Uq / Iq, Ri)
rl = 10.0
i = Uq / (Ri + rl)
P.pruefe("Verlust in R_i unterscheidet sich zwischen den Modellen (modellabhängig)",
         abs(i ** 2 * Ri - (i * rl) ** 2 / Ri) > 1e-6, f"{i ** 2 * Ri:.3f} W gegen {(i * rl) ** 2 / Ri:.3f} W")
leistung = lambda r: Uq ** 2 * r / (Ri + r) ** 2
P.pruefe("Leistungsmaximum bei R_L = R_i", all(leistung(Ri) > leistung(Ri * f) for f in (0.2, 0.5, 0.9, 1.1, 2, 5)))
P.nahe("P_max = U_LL²/(4R_i)", leistung(Ri), Uq ** 2 / (4 * Ri))
P.nahe("Wirkungsgrad bei Anpassung 50 %", Ri / (Ri + Ri), 0.5)

# --- Teiler ---
R1, R2, I = 1000.0, 3000.0, 2.0
P.nahe("Stromteiler: I2 = I·R1/(R1+R2)", I * R1 / (R1 + R2), I * (1 / R2) / (1 / R1 + 1 / R2))
P.nahe("Stromteiler: I1 + I2 = I", I * R2 / (R1 + R2) + I * R1 / (R1 + R2), I)
for r1, r2, rl in ((1000, 1000, 10000), (1000, 1000, 100), (10, 1000, 10000), (1e6, 1000, 10000), (1e9, 1000, 10000)):
    u0 = r2 / (r1 + r2)
    ub = loese([[1 / r1 + 1 / r2 + 1 / rl]], [1 / r1])[0]       # Knotenpotential, U = 1 V
    rp = par(r1, r2)
    P.nahe(f"Teilerfehler (R1={r1:g}, R2={r2:g}, R_L={rl:g}) = −(R1‖R2)/(R_L+R1‖R2)", ub / u0 - 1, -rp / (rl + rp))
fehler_max = 1000 / (10 * 1000 + 1000)
P.pruefe("Faustregel R_L = 10·R2: Fehler 4,8 % bei R1 = R2, bis 9,1 % für R1 ≫ R2",
         abs(-par(1000, 1000) / (10000 + par(1000, 1000)) + 1 / 21) < 1e-12 and abs(fehler_max - 1 / 11) < 1e-12)
P.pruefe("Text weist auf die Abhängigkeit von R1 hin", "hängt also auch von R₁ ab" in P.text)

# --- Messgeräte ---
Rim, UM, Umax = 1500.0, 0.15, 30.0          # Beispielmesswerk: 100 µA · 1,5 kΩ
Rvor = Rim * (Umax / UM - 1)
P.nahe("Vorwiderstand: am Messwerk liegt bei U_max genau U_M", Umax * Rim / (Rim + Rvor), UM)
IM, Imax = 1e-4, 1.0
Rsh = Rim * IM / (Imax - IM)
P.nahe("Shunt: durch das Messwerk fließt bei I_max genau I_M", Imax * Rsh / (Rsh + Rim), IM)
RA, RV = 1.0, 1e6
P.nahe("Grenze √(R_A·R_V): beide Messfehler fast gleich", (RA / math.sqrt(RA * RV)), math.sqrt(RA * RV) / (math.sqrt(RA * RV) + RV), rel=2e-3)
P.nahe("Spannungsrichtig: gemessen wird R ∥ R_V", par(30.0, 1200.0), 30 * 1200 / 1230)

# --- Seite ---
P.pruefe("Formeln-Reiter: 18 Zeilen der Tabelle", P.abschnitte["formeln"].count("<tr>") - 1 == 18)
P.pruefe("Wegweiser verlinkt die drei Kapitelseiten",
         all(f'href="/de/get/{s}/"' in P.abschnitte["wegweiser-zu-den-uebungsseiten"] for s in ("gleichstromnetzwerke", "elektrostatik", "stroemungsfeld")))
P.pruefe("keine Verweise auf claude.ai", "claude.ai" not in P.text + P.widget)
P.kurzfragen(18)
P.im_widget("genauer Fehler −(R₁∥R₂)/(R_L + R₁∥R₂)")
P.pruefe("artefakt.json: originalitaet ungeprüft markiert", P.meta.get("originalitaet") == "ungeprüft")
P.ende()
