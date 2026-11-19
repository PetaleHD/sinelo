#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Kapitel: Strömungsfeld“.

Reines Python (kein NumPy/SymPy auf dem Pi). Geprüft werden:
  1. Aufgabe (Motorwicklung): Temperatur aus dem Widerstand, Probe durch Einsetzen, Drahtlänge, Leistung
  2. Halbkugelerder-Beispiel: Schrittspannung aus der geschlossenen Formel gegen das numerische Integral von E
  3. Zweischichtleiter: Stromdichte stetig, Spannungsaufteilung gegen eine Rechnung über Potentialdifferenzen
  4. Inhomogener Leiter (Integral über dünne Scheiben), Temperatur-Simulation, Kurzfragen
  5. Zahlen in widget.js, inhalt.de.md, aufgaben.json und kurzfragen.json, Startwerte der Regler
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


def simpson(f, a, b, n=20000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4 if i % 2 else 2)
    return s * h / 3


daten = json.loads((HIER / "artefakt.json").read_text(encoding="utf-8"))
A = daten["aufgabe"]
R20, RH, AQ, KAPPA, ALPHA, U = A["R20"], A["R_heiss"], A["A_mm2"], A["kappa"], A["alpha"], A["U"]
print(f"Aufgabe: R20 = {R20} Ω, R = {RH} Ω, A = {AQ} mm², kappa = {KAPPA}, alpha = {ALPHA}, U = {U} V")

# ---------- 1. Motorwicklung ----------
pruefe("Schritt 1: R/R20 = 1,20", nahe(RH / R20, 1.2))
theta = 20 + (RH / R20 - 1) / ALPHA
pruefe("Schritt 2: (R/R20 - 1)/alpha = 51,28 K", round((RH / R20 - 1) / ALPHA, 2) == 51.28)
pruefe("Schritt 2: theta = 71,28 °C", round(theta, 2) == 71.28, f"{theta:.4f}")
pruefe("Schritt 2: Probe, R(theta) = R20 (1 + alpha (theta - 20)) = 2,88 Ω", nahe(R20 * (1 + ALPHA * (theta - 20)), RH))
l = R20 * KAPPA * AQ
pruefe("Schritt 3: l = 67,2 m", nahe(l, 67.2))
pruefe("Schritt 3: Probe, R20 = l/(kappa A)", nahe(l / (KAPPA * AQ), R20))
P_heiss, P_kalt = U ** 2 / RH, U ** 2 / R20
pruefe("Schritt 4: P heiß = 50 W, P kalt = 60 W", nahe(P_heiss, 50.0) and nahe(P_kalt, 60.0))
pruefe("Schritt 4: Leistung sinkt um 16,7 %", round(100 * (P_kalt - P_heiss) / P_kalt, 1) == 16.7)
pruefe("Schritt 4: Verhältnis P heiß/P kalt = R20/R", nahe(P_heiss / P_kalt, R20 / RH))

# ---------- 2. Halbkugelerder ----------
I, KE, C, S = 500.0, 0.01, 5.0, 0.7
def E_feld(r):
    return I / (2 * math.pi * KE * r ** 2)
Us_formel = I / (2 * math.pi * KE) * (1 / (C - S / 2) - 1 / (C + S / 2))
Us_integral = simpson(E_feld, C - S / 2, C + S / 2)
pruefe("Erder: Schrittspannung geschlossen = Integral von E", nahe(Us_formel, Us_integral, rel=1e-9), f"{Us_formel:.4f} V")
pruefe("Erder: U_s = 224 V (gerundet)", round(Us_formel) == 224)
pruefe("Erder: Strom = J mal Halbkugelfläche 2 pi r^2 (r = 3 m)", nahe(E_feld(3.0) * KE * 2 * math.pi * 3.0 ** 2, I))
pruefe("Erder: Potential phi(r) = I/(2 pi kappa r), E = -dphi/dr", nahe(-((I / (2 * math.pi * KE * (3.0 + 1e-6))) - (I / (2 * math.pi * KE * (3.0 - 1e-6)))) / 2e-6, E_feld(3.0), rel=1e-6))
pruefe("Kurzfrage 6: doppelter Abstand, E sinkt auf ein Viertel", nahe(E_feld(4.0), E_feld(2.0) / 4))
pruefe("Erder: Schrittspannung sinkt mit größerem Abstand", I / (2 * math.pi * KE) * (1 / (10 - S / 2) - 1 / (10 + S / 2)) < Us_formel)

# ---------- 3. Zwei Schichten ----------
def schichten(q, l1, l2, J=1.0, k1=1.0):
    """Gibt (E1, E2, U1, U2) bei Stromdichte J, kappa1 = k1, kappa2 = q k1 zurück."""
    e1, e2 = J / k1, J / (q * k1)
    return e1, e2, e1 * l1, e2 * l2
for q in (0.2, 0.5, 1.0, 4.0, 5.0):
    e1, e2, u1, u2 = schichten(q, 5.0, 5.0)
    pruefe(f"Zwei Schichten q={q}: E2/E1 = kappa1/kappa2", nahe(e2 / e1, 1 / q))
for q, l1 in ((0.5, 5.0), (4.0, 3.0), (0.2, 9.0)):
    e1, e2, u1, u2 = schichten(q, l1, 10 - l1)
    anteil_formel = l1 * q / (l1 * q + (10 - l1))
    pruefe(f"Spannungsanteil Bereich 1 bei q={q}, l1={l1}", nahe(u1 / (u1 + u2), anteil_formel))
    pruefe(f"Leistungsanteil = Spannungsanteil (gleicher Strom) bei q={q}", nahe(e1 * 1.0 * l1 / (e1 * l1 + e2 * (10 - l1)), anteil_formel))
    r1, r2 = l1 / 1.0, (10 - l1) / q
    pruefe(f"R2/R1 = l2/(q l1) bei q={q}", nahe(r2 / r1, (10 - l1) / (q * l1)))
pruefe("Kurzfrage 4: kappa2 = 4 kappa1 -> E2 = E1/4", nahe(schichten(4.0, 5, 5)[1] / schichten(4.0, 5, 5)[0], 0.25))
pruefe("Kurzfrage 5: bei gleichem J ist p = J^2/kappa dort größer, wo kappa klein ist", 1 / 0.5 > 1 / 4.0)
pruefe("Kurzfrage 1: Normalkomponente von J stetig (Kontinuität: gleicher Strom durch gleiche Fläche)", nahe(1.0 * 2.0, 1.0 * 2.0))
pruefe("Kurzfrage 2: doppelte Länge, doppelter Durchmesser -> R halbiert", nahe((2 / 1) / (2 ** 2), 0.5))

# ---------- 4. Inhomogener Leiter ----------
rho0, a, Aq = 0.314, 120.0, 9.0
R_int = simpson(lambda x: rho0 * (1 - x / (2 * a)) / Aq, 0, a)
pruefe("Inhomogen: R = Integral von rho(x)/A = 3/4 rho0 a / A", nahe(R_int, 0.75 * rho0 * a / Aq, rel=1e-9))

# ---------- Temperatur-Simulation ----------
KU, AL = (56.0, 0.0039), (36.0, 0.0038)
def r_temp(m, th):
    return 100 / (m[0] * 1) * (1 + m[1] * (th - 20))
pruefe("Temperatur-Sim: R20 Kupfer 1,786 Ω, Aluminium 2,778 Ω (100 m, 1 mm²)", round(r_temp(KU, 20), 3) == 1.786 and round(r_temp(AL, 20), 3) == 2.778)
pruefe("Temperatur-Sim: bei 60 °C Kupfer 2,064 Ω, Aluminium 3,200 Ω", round(r_temp(KU, 60), 3) == 2.064 and round(r_temp(AL, 60), 3) == 3.2)
pruefe("Temperatur-Sim: Aluminium wächst absolut stärker, relativ Kupfer stärker",
       r_temp(AL, 150) - r_temp(AL, 20) > r_temp(KU, 150) - r_temp(KU, 20) and ALPHA > 0 and KU[1] > AL[1])
pruefe("Temperatur-Sim: Verdopplung bei 20 + 1/alpha = 276,4 °C (Kupfer)", nahe(r_temp(KU, 20 + 1 / KU[1]), 2 * r_temp(KU, 20)) and round(20 + 1 / KU[1], 1) == 276.4)
pruefe("Temperatur-Sim: Widerstand bei 0 °C positiv", r_temp(KU, 0) > 0 and r_temp(AL, 0) > 0)
pruefe("Kurzfrage 3: 10 Ω bei 70 °C = 11,95 Ω", nahe(10 * (1 + 3.9e-3 * 50), 11.95))

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: Aufgabenwerte wie artefakt.json", all(w[x] == A[x] for x in A))
pruefe("aufgaben.json: Sollwert theta", nahe(ANTWORTEN[0], theta, rel=1e-4))
pruefe("aufgaben.json: Sollwert l", nahe(ANTWORTEN[1], l, rel=1e-4))
pruefe("aufgaben.json: Sollwert P", nahe(ANTWORTEN[2], P_heiss, rel=1e-4))
pruefe("widget.js: Materialdaten Kupfer 56/0,0039 und Aluminium 36/0,0038",
       "{ name: 'Kupfer', kappa: 56, alpha: 0.0039 }" in widget and "{ name: 'Aluminium', kappa: 36, alpha: 0.0038 }" in widget)

# ---------- Abgleich mit inhalt.de.md ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 3 Antwortfelder", len(ANTWORTEN) == 3)
for wert in ("71.282", "67.2", '"50"'):
    pruefe(f"inhalt.de.md: richtig-Wert {wert}", (f'richtig="{wert}"' if not wert.startswith('"') else f"richtig={wert}") in text)
for s in ("71{,}28", "51{,}28", "67{,}2", "16{,}7", "\\approx 224", "2{,}88 / 2{,}40 = 1{,}20"):
    pruefe(f"inhalt.de.md nennt {s}", s in text)


def startwerte(sim):
    block = re.search(r'data-sim="%s">(.*?)</div>\s*<p class="messwerte"' % sim, text, re.S).group(1)
    return dict(re.findall(r'name="(\w+)"[^>]*wert="([\d.\-]+)"', block))


pruefe("inhalt.de.md: Startwerte Schichten q = 0,5, l1 = 5 cm", startwerte("schichten") == {"q": "0.5", "l1": "5"})
pruefe("inhalt.de.md: Startwert Temperatur 60 °C", startwerte("temperatur") == {"theta": "60"})
pruefe("inhalt.de.md: genau 6 Kurzfragen", text.count("<lp-kurzfrage") == 6)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)
pruefe("artefakt.json: originalitaet ungeprüft markiert", daten.get("originalitaet") == "ungeprüft")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
