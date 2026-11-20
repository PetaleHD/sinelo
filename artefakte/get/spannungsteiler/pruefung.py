#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Widerstandsnetzwerk mit Spannungsteiler“ (1:1-Übernahme der Lernvorlage).

Reines Python. Das Netz wird mit dem Knotenpotentialverfahren (Gauß) gelöst und mit den Formeln der Seite verglichen:
  1. ideale Quelle, ideales Voltmeter, Unabhängigkeit von R1 und R3
  2. reales Voltmeter, Fehler −R20/(R20+R_M), Faustregel 99·R20 = genau 1 %, 100·R20 knapp darunter
  3. reale Quelle (R_i), Abhängigkeit von R3
  4. Startwerte in widget.js gegen artefakt.json, Texte und Zahl der Kurzfragen
Aufruf: python3 pruefung.py   (Exit-Code 0 = alles grün)
"""
import json
import re
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER.parents[2]))   # Projektwurzel
from tools import pruefhilfe as ph  # noqa: E402

P = ph.Pruefer(HIER)
A = P.meta["aufgabe"]
UQ, R1, R2, R3, R4, RM, RI = (A[k] for k in ("Uq", "R1", "R2", "R3", "R4", "RM", "Ri"))
print(f"Startwerte: Uq={UQ} V, R1={R1}, R2={R2}, R3={R3}, R4={R4} Ω, R_M={RM}, R_i={RI} Ω")


def netz(uq, r1, r2, r3, r4, ri, rm):
    """Knoten 1 und 2, Bezug 0; Quelle mit R_i als Norton-Quelle (Strom uq/ri), bei ri = 0 fester Knoten 1."""
    g = lambda r: 0.0 if r == float("inf") else 1 / r
    if ri == 0:
        phi1 = uq
        phi2 = ph.loese([[g(r2) + g(r4) + g(rm)]], [phi1 * g(r2)])[0]
        iq = phi1 * g(r1) + phi1 * g(r3) + (phi1 - phi2) * g(r2)
        return phi1, phi2, iq
    a = [[g(ri) + g(r1) + g(r3) + g(r2), -g(r2)], [-g(r2), g(r2) + g(r4) + g(rm)]]
    p1, p2 = ph.loese(a, [uq * g(ri), 0.0])
    return p1, p2, (uq - p1) * g(ri)


# 1. ideal
p1, p2, iq = netz(UQ, R1, R2, R3, R4, 0, float("inf"))
ph_ideal = UQ * R4 / (R2 + R4)
P.nahe("U2 ideal = Uq·R4/(R2+R4) (Knotenpotential)", p2, ph_ideal)
P.nahe("U2 ideal bei Startwerten 6 V", ph_ideal, 6.0)
for r1, r3 in ((10.0, 10.0), (1e5, 47.0), (1e9, 1.0)):
    P.nahe(f"U2 unabhängig von R1={r1}, R3={r3} (R_i = 0)", netz(UQ, r1, R2, r3, R4, 0, float("inf"))[1], ph_ideal)
r10 = ph.par(R1, R3, R2 + R4)
P.nahe("R10 = R1‖R3‖(R2+R4)", r10, R1 * R3 * (R2 + R4) / (R1 * R3 + (R1 + R3) * (R2 + R4)))
P.nahe("Quellenstrom = Uq/R10", iq, UQ / r10)
r20 = ph.par(R2, R4)
P.nahe("R20 = R2‖R4 = 1200 Ω", r20, 1200.0)
# 2. reales Voltmeter
for faktor, soll in ((99, 0.01), (100, 1 / 101), (10, 1 / 11), (1000, 1 / 1001)):
    rm = faktor * r20
    u2 = netz(UQ, R1, R2, R3, R4, 0, rm)[1]
    fehler = (ph_ideal - u2) / ph_ideal
    P.nahe(f"Fehler bei R_M = {faktor}·R20 = −R20/(R20+R_M)", fehler, soll)
P.pruefe("Faustregel: 99·R20 genau 1 %, 100·R20 knapp darunter (0,990 %)",
         abs((1 - netz(UQ, R1, R2, R3, R4, 0, 99 * r20)[1] / ph_ideal) - 0.01) < 1e-12
         and 0.0099 < 1 - netz(UQ, R1, R2, R3, R4, 0, 100 * r20)[1] / ph_ideal < 0.00991)
# 3. reale Quelle
u_a = netz(UQ, R1, R2, 1000.0, R4, 500.0, float("inf"))[1]
u_b = netz(UQ, R1, R2, 100.0, R4, 500.0, float("inf"))[1]
P.pruefe("Mit R_i > 0 sinkt U2, wenn R3 kleiner wird", u_b < u_a < ph_ideal, f"{u_a:.4f} > {u_b:.4f}")
rl = ph.par(ph.par(R1, R3), R2 + R4)
P.nahe("U10 = Uq·R_L/(R_i+R_L)", netz(UQ, R1, R2, R3, R4, 500.0, float("inf"))[0], UQ * rl / (500.0 + rl))
# 4. Seite
for s in ("U_2 = U_q", r"R_4 \parallel R_M", "R_L = (R_1 \\parallel R_3)"):
    P.pruefe(f"Formeln-Reiter enthält {s}", s in P.abschnitte["formeln"])
P.kurzfragen(12)
P.pruefe("Kurzfrage 2: drei Zweige (Fachfehler der Vorlage korrigiert)", "Drei Zweige: R₁, R₃ und die Reihenschaltung" in P.abschnitte["kurzfragen"]
         and "Zwei Zweige" not in P.abschnitte["kurzfragen"])
P.pruefe("Kurzfrage 9: Faustregel 99·R₂₀ = 1 %, 100·R₂₀ knapp darunter", "99·R₂₀" in P.abschnitte["kurzfragen"] and "0,99 %" in P.abschnitte["kurzfragen"])
daten = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", P.widget, re.S)
P.pruefe("widget.js: Startwerte wie artefakt.json", bool(daten) and json.loads(daten.group(1)) == A)
P.im_widget('{ k: "Uq", type: "number"', "Eingabefeld U_q")
P.pruefe("artefakt.json: originalitaet ungeprüft markiert", P.meta.get("originalitaet") == "ungeprüft")
P.ende()
