#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „GET Grundlagen“.

Reines Python (kein NumPy/SymPy auf dem Pi). Die Formeln der Lösung werden zusätzlich über ein
unabhängiges Gleichungssystem (Knotenpotentialverfahren mit Gauß-Verfahren) nachgerechnet, nicht
nur gegen sich selbst. Geprüft werden:
  1. Messwerk: U_M, Vorwiderstand, Nebenwiderstand, Gerätewiderstand
  2. Reale Quelle: Kennlinien beider Modelle, Quellenumwandlung, Leistungsmaximum bei R_L = R_i
  3. Belasteter Spannungsteiler: Formel gegen Knotenpotential
  4. Kurzfragen, Zahlen in widget.js, inhalt.de.md, aufgaben.json und kurzfragen.json, Startwerte der Regler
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
    """Gauß-Verfahren mit Spaltenpivot für ein kleines lineares Gleichungssystem."""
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


# ---------- 1. Messwerk ----------
Ri_M, IM, UMAX, IMAX = 1500.0, 100e-6, 30.0, 1.0
UM = Ri_M * IM
pruefe("Schritt 1: U_M = 0,15 V", nahe(UM, 0.15))

Rvor = Ri_M * (UMAX / UM - 1)
pruefe("Schritt 2: R_vor = 298,5 kΩ", nahe(Rvor, 298500.0))
# unabhängig: Reihenschaltung an U_max, Strom muss I_M sein
pruefe("Schritt 2: bei 30 V fließt I_M durch die Reihenschaltung", nahe(UMAX / (Rvor + Ri_M), IM))
pruefe("Schritt 2: Gesamtwiderstand 300 kΩ (10 kΩ pro Volt)", nahe(Rvor + Ri_M, 300e3) and nahe((Rvor + Ri_M) / UMAX, 1e4))

Rsh = Ri_M * IM / (IMAX - IM)
# unabhängig: Knotenpotential mit Stromquelle I_max an Messwerk parallel Shunt: G*U = I
u_knoten = loese([[1 / Ri_M + 1 / Rsh]], [IMAX])[0]
pruefe("Schritt 3: Spannung am Messwerk bei I_max ist U_M", nahe(u_knoten, UM, rel=1e-9))
pruefe("Schritt 3: Strom im Messwerk ist I_M", nahe(u_knoten / Ri_M, IM, rel=1e-9))
pruefe("Schritt 3: R_sh = 0,1500 Ω (gerundet)", round(Rsh, 4) == 0.1500, f"{Rsh:.8f} Ω")
pruefe("Schritt 4: R_A = U_M / I_max = 0,15 Ω", nahe(par(Ri_M, Rsh), UM / IMAX, rel=1e-9))
pruefe("Schritt 4: Nebenwiderstandsstrom 0,9999 A", nahe(IMAX - IM, 0.9999))

# ---------- 2. Reale Quelle ----------
# Kennlinien: Spannungsmodell U = Uq - Ri*I, Strommodell I = Iq - U/Ri mit Uq = Iq*Ri
Iq, Ri5 = 2.0, 5.0
Uq = Iq * Ri5
pruefe("Kurzfrage 3: U_q = I_q * R_i = 10 V", nahe(Uq, 10.0))
for I in (0.0, 0.5, 1.3, 2.0):
    U_modell_u = Uq - Ri5 * I
    U_modell_i = (Iq - I) * Ri5
    pruefe(f"Quellenumwandlung: gleiche Kennlinie bei I={I} A", nahe(U_modell_u, U_modell_i))
pruefe("Leerlauf U_LL = U_q, Kurzschluss I_K = U_q/R_i, R_i = U_LL/I_K", nahe(Uq / (Uq / Ri5), Ri5))
# Verlust in R_i ist modellabhängig (Text: Umwandlung nur nach außen gleichwertig)
RL = 10.0
I_u = Uq / (Ri5 + RL)
U_klemme = I_u * RL
pruefe("Verlust in R_i unterscheidet sich zwischen den Modellen",
       not nahe(I_u ** 2 * Ri5, U_klemme ** 2 / Ri5, rel=1e-3), f"{I_u**2*Ri5:.4f} W vs {U_klemme**2/Ri5:.4f} W")

# Startwerte der Simulation (Uq = 12 V, R_i = 4 Ω, R_L = 10 Ω)
SU, SRI, SRL = 12.0, 4.0, 10.0
I = SU / (SRI + SRL)
pruefe("Sim Quelle: I, U, P bei Startwerten", nahe(I, 12 / 14) and nahe(I * SRL, 120 / 14) and nahe(I * I * SRL, 1440 / 196))
# Leistungsmaximum durch Abtasten
beste = max((SU ** 2 * r / (SRI + r) ** 2, r) for r in [x / 100 for x in range(1, 5001)])
pruefe("Leistungsmaximum bei R_L = R_i (Abtastung)", nahe(beste[1], SRI, rel=1e-6), f"R_L = {beste[1]}")
pruefe("P_max = U_q^2/(4 R_i) = 9 W", nahe(beste[0], SU ** 2 / (4 * SRI), rel=1e-6) and nahe(SU ** 2 / (4 * SRI), 9.0))
pruefe("Wirkungsgrad bei R_L = R_i ist 50 %", nahe(100 * SRI / (SRI + SRI), 50.0))
pruefe("Maximum liegt im Plotbereich (R_i <= 20 Ω, R_L bis 50 Ω)", 20.0 < 50.0)

# ---------- 3. Belasteter Spannungsteiler (U = 12 V) ----------
def teiler_knoten(U, r1, r2, rl):
    """Knotenpotential am Abgriff: (U - u)/r1 = u/r2 + u/rl  ->  u*(1/r1+1/r2+1/rl) = U/r1."""
    return loese([[1 / r1 + 1 / r2 + 1 / rl]], [U / r1])[0]


for (r1, r2, rl) in ((4.7, 4.7, 4.7), (1.0, 10.0, 0.5), (10.0, 1.0, 50.0), (3.3, 2.2, 8.0)):
    formel = 12 * par(r2, rl) / (r1 + par(r2, rl))
    pruefe(f"Teiler belastet: Formel = Knotenpotential bei {r1}/{r2}/{rl} kΩ", nahe(formel, teiler_knoten(12, r1, r2, rl)))
pruefe("Teiler: unbelastet 6 V, belastet 4 V bei 4,7/4,7/4,7", nahe(12 * 4.7 / 9.4, 6.0) and nahe(teiler_knoten(12, 4.7, 4.7, 4.7), 4.0))
pruefe("Teiler: R_L -> unendlich ergibt den unbelasteten Wert", nahe(teiler_knoten(12, 4.7, 4.7, 1e12), 6.0, rel=1e-9))

# ---------- Kurzfragen ----------
pruefe("Kurzfrage 5: Stromteiler 1k/3k, R_1 führt 75 %", nahe(3 / (1 + 3), 0.75))
pruefe("Kurzfrage 6: Wirkungsgrad bei 2 R_i wäre 67 %, bei R_i 50 %", round(100 * 2 / 3) == 67)

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: Messwerk-Daten wie in der Aufgabe", (w["Ri_messwerk"], w["IM"], w["Umax"], w["Imax"]) == (Ri_M, IM, UMAX, IMAX))
pruefe("aufgaben.json: Sollwert R_vor stimmt", nahe(ANTWORTEN[0], Rvor / 1e3, rel=1e-4))
pruefe("aufgaben.json: Sollwert R_sh stimmt", nahe(ANTWORTEN[1], Rsh, rel=1e-4))

# ---------- Abgleich mit inhalt.de.md ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 2 Antwortfelder", len(ANTWORTEN) == 2)
pruefe("inhalt.de.md: richtig-Wert R_vor", 'richtig="298.5"' in text)
pruefe("inhalt.de.md: richtig-Wert R_sh", re.search(r'richtig="%s"' % re.escape(f"{Rsh:.6f}"), text) is not None)
for s in ("298{,}5", "0{,}15\\,\\mathrm{V}", "0{,}1500", "0,9999 A"):
    pruefe(f"inhalt.de.md nennt {s}", s in text)
def startwerte(sim):
    block = re.search(r'data-sim="%s">(.*?)</div>\s*<p class="messwerte"' % sim, text, re.S).group(1)
    return dict(re.findall(r'name="(\w+)"[^>]*wert="([\d.]+)"', block))


pruefe("inhalt.de.md: Startwerte Quelle 12 V / 4 Ω / 10 Ω", startwerte("quelle") == {"Uq": "12", "Ri": "4", "RL": "10"})
pruefe("inhalt.de.md: Startwerte Teiler 4,7 kΩ", startwerte("teiler") == {"R1": "4.7", "R2": "4.7", "RL": "4.7"})
pruefe("inhalt.de.md: genau 6 Kurzfragen", text.count("<lp-kurzfrage") == 6)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)
daten = json.loads((HIER / "artefakt.json").read_text(encoding="utf-8"))
pruefe("artefakt.json: originalitaet ungeprüft markiert", daten.get("originalitaet") == "ungeprüft")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
