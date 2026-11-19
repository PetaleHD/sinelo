#!/usr/bin/env python3
"""Council-Stufe 2: Nachrechnung für „Übung: Spannungsteiler mit realem Voltmeter und realer Quelle“.

Reines Python (kein NumPy/SymPy auf dem Pi). Das Netz wird mit dem Knotenpotentialverfahren
(Gauß-Verfahren, zwei Knoten) gelöst und mit den Formeln der Lösung verglichen:
  1. ideale Quelle, ideales Voltmeter; Unabhängigkeit von R1 und R3
  2. reales Voltmeter, Fehler, Ersatzquelle an den Klemmen 2-0, Faustregel 100 * R20
  3. reale Quelle (R_i), Quellenstrom, Spannungsabfall an R_i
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
UQ, R1, R2, R3, R4, RM, RI = (A[k] for k in ("Uq", "R1", "R2", "R3", "R4", "RM", "Ri"))
print(f"Aufgabe: Uq={UQ} V, R1={R1}, R2={R2}, R3={R3}, R4={R4} Ω, R_M={RM} Ω, R_i={RI} Ω")
INF = 1e15


def netz(uq, ri, r1, r2, r3, r4, rm):
    """Knotenpotentiale phi1, phi2 (Bezug Knoten 0). Quelle mit R_i in Reihe; bei ri = 0 ideal (phi1 = uq).
    Gibt (phi1, phi2, Quellenstrom) zurück."""
    if ri == 0:
        phi1 = uq
        phi2 = loese([[1 / r2 + 1 / r4 + 1 / rm]], [phi1 / r2])[0]
        iq = phi1 / r1 + phi1 / r3 + (phi1 - phi2) / r2
        return phi1, phi2, iq
    g = [[1 / ri + 1 / r1 + 1 / r3 + 1 / r2, -1 / r2], [-1 / r2, 1 / r2 + 1 / r4 + 1 / rm]]
    phi1, phi2 = loese(g, [uq / ri, 0.0])
    return phi1, phi2, (uq - phi1) / ri


# ---------- 1. ideal ----------
_, u2_ideal, iq0 = netz(UQ, 0, R1, R2, R3, R4, INF)
pruefe("Schritt 2: U2 ideal = 10,3125 V (Knotenpotential)", nahe(u2_ideal, 10.3125, rel=1e-9), f"{u2_ideal:.8f}")
pruefe("Schritt 2: U2 ideal = U_q R4/(R2+R4)", nahe(UQ * R4 / (R2 + R4), u2_ideal, rel=1e-9))
for r1, r3 in ((470.0, 680.0), (10.0, 10.0), (1e5, 5.0), (1.0, 1e6)):
    u = netz(UQ, 0, r1, R2, r3, R4, INF)[1]
    pruefe(f"R1/R3 ohne Einfluss bei idealer Quelle (R1={r1}, R3={r3})", nahe(u, u2_ideal, rel=1e-9))
iq_klein = netz(UQ, 0, 470.0, R2, 680.0, R4, INF)[2]
iq_gross = netz(UQ, 0, 47.0, R2, 68.0, R4, INF)[2]
pruefe("R1 und R3 vergrößern nur den Quellenstrom", iq_gross > iq_klein and iq_klein > UQ / (R2 + R4))

# ---------- 2. reales Voltmeter ----------
_, u2_vm, _ = netz(UQ, 0, R1, R2, R3, R4, RM)
r4m = par(R4, RM)
pruefe("Schritt 3: R4 || R_M = 3194,6 Ω", round(r4m, 1) == 3194.6, f"{r4m:.4f}")
pruefe("Schritt 3: U2 = 10,2072 V", round(u2_vm, 4) == 10.2072, f"{u2_vm:.6f}")
pruefe("Schritt 3: Formel = Knotenpotential", nahe(UQ * r4m / (R2 + r4m), u2_vm, rel=1e-9))
fehler_rel = 100 * (u2_vm / u2_ideal - 1)
pruefe("Schritt 3: Fehler -1,02 %, nicht kleiner als 1 %", round(fehler_rel, 2) == -1.02 and abs(fehler_rel) > 1)
r20 = par(R2, R4)
pruefe("Schritt 3: R20 = R2 || R4 = 1031,25 Ω", nahe(r20, 1031.25))
pruefe("Ersatzquelle: U_mess = U0 R_M/(R20+R_M) = Knotenpotential", nahe(u2_ideal * RM / (r20 + RM), u2_vm, rel=1e-9))
# R_M, ab dem der Fehler 1 % unterschreitet: numerisch (Intervallhalbierung)
lo, hi = 1e3, 1e7
for _ in range(200):
    mid = math.sqrt(lo * hi)
    fm = abs(netz(UQ, 0, R1, R2, R3, R4, mid)[1] / u2_ideal - 1) * 100
    lo, hi = (mid, hi) if fm > 1.0 else (lo, mid)
pruefe("Schritt 3: R_M für 1 % Fehler ist 99 R20 = 102,1 kΩ", round(hi / 1e3, 1) == 102.1 and nahe(hi, 99 * r20, rel=1e-6), f"{hi/1e3:.3f} kΩ")
pruefe("Schritt 3: Faustregel R_M = 100 R20 ergibt knapp 1 % (ideal-Teiler: R20/(R20+R_M))", round(100 * r20 / (r20 + 100 * r20), 2) == 0.99)
pruefe("Kurzfrage 5: R20 = 2 kΩ, R_M = 200 kΩ -> 0,99 %", round(100 * 2 / (2 + 200), 2) == 0.99)
pruefe("Kurzfrage 3: R_M gegen null -> U2 gegen null", netz(UQ, 0, R1, R2, R3, R4, 1e-3)[1] < 1e-5)
pruefe("Kurzfrage 4: reales Voltmeter zeigt weniger als ideal", u2_vm < u2_ideal)

# ---------- 3. reale Quelle ----------
phi1, u2_q, iq = netz(UQ, RI, R1, R2, R3, R4, INF)
rl = par(par(R1, R3), R2 + R4)
pruefe("Schritt 4: R1 || R3 = 277,91 Ω, R_L = 262,70 Ω", round(par(R1, R3), 2) == 277.91 and round(rl, 2) == 262.70)
pruefe("Schritt 4: U10 = 12,602 V (Knotenpotential)", round(phi1, 3) == 12.602, f"{phi1:.6f}")
pruefe("Schritt 4: U10 Formel = Knotenpotential", nahe(UQ * rl / (RI + rl), phi1, rel=1e-9))
pruefe("Schritt 4: U2 = 8,664 V", round(u2_q, 3) == 8.664, f"{u2_q:.6f}")
pruefe("Schritt 4: Quellenstrom 47,97 mA und Abfall 2,40 V an R_i", round(iq * 1e3, 2) == 47.97 and round(iq * RI, 2) == 2.40)
pruefe("Schritt 4: U_q = U10 + R_i I_q", nahe(UQ, phi1 + RI * iq, rel=1e-9))
u_klein_r3 = netz(UQ, RI, R1, R2, 100.0, R4, INF)[1]
pruefe("Beobachtung: mit R_i > 0 sinkt U2 bei kleinerem R3", u_klein_r3 < u2_q)
pruefe("Beobachtung: mit R_i = 0 hängt U2 nicht von R3 ab", nahe(netz(UQ, 0, R1, R2, 100.0, R4, INF)[1], u2_ideal, rel=1e-9))

# Potential gegen Spannung (Kurzfrage 6) – Spannung ist Differenz
pruefe("Kurzfrage 6: U10 = phi1 - phi0 mit phi0 = 0", nahe(phi1 - 0.0, phi1))
pruefe("Kurzfrage 1: drei Zweige (R1, R3, R2+R4) an der Quelle", len((R1, R3, R2 + R4)) == 3)

# ---------- Abgleich mit widget.js ----------
widget = (HIER / "widget.js").read_text(encoding="utf-8")
m = re.search(r"/\* DATEN-BEGINN \*/\s*const AUFGABE = (\{.*?\});\s*/\* DATEN-ENDE \*/", widget, re.S)
pruefe("widget.js enthält den DATEN-Block", m is not None)
if m:
    w = json.loads(m.group(1))
    pruefe("widget.js: Aufgabenwerte wie artefakt.json", all(w[x] == A[x] for x in A))
pruefe("aufgaben.json: Sollwert U2 ideal", nahe(ANTWORTEN[0], u2_ideal, rel=1e-4))
pruefe("aufgaben.json: Sollwert U2 Voltmeter", nahe(ANTWORTEN[1], u2_vm, rel=1e-4))
pruefe("aufgaben.json: Sollwert U2 Quelle", nahe(ANTWORTEN[2], u2_q, rel=1e-4))

# ---------- Abgleich mit inhalt.de.md ----------
# Text der Seite wie gebaut: inhalt.de.md mit eingesetzten Aufgaben und Kurzfragen
text = artefakt_daten.seitentext(HIER)
pruefe("aufgaben.json: 3 Antwortfelder", len(ANTWORTEN) == 3)
for wert in ("10.3125", "10.2072", "8.6636"):
    pruefe(f"inhalt.de.md: richtig-Wert {wert}", f'richtig="{wert}"' in text)
for s in ("10{,}3125", "3194{,}6", "10{,}2072", "-1{,}02", "1031{,}25", "102{,}1", "103{,}1", "277{,}91", "262{,}70", "12{,}602", "8{,}664", "47{,}97", "2{,}40"):
    pruefe(f"inhalt.de.md nennt {s}", s in text)
block = re.search(r'data-sim="teiler">(.*?)</div>\s*<p class="messwerte"', text, re.S).group(1)
pruefe("inhalt.de.md: Startwerte R_i 0 Ω, R_M 100 kΩ, R3 680 Ω", dict(re.findall(r'name="(\w+)"[^>]*wert="([\d.]+)"', block)) == {"Ri": "0", "RM": "100", "R3": "680"})
pruefe("inhalt.de.md: Werte der Schaltung im Text", all(s in text for s in ("U_q = 15\\,\\mathrm{V}", "R_1 = 470\\,\\Omega", "R_3 = 680\\,\\Omega")))
pruefe("inhalt.de.md: genau 6 Kurzfragen", text.count("<lp-kurzfrage") == 6)
for kf in re.findall(r"<lp-kurzfrage.*?</lp-kurzfrage>", text, re.S):
    pruefe("Kurzfrage: genau eine richtige Antwort", kf.count("data-richtig") == 1)
pruefe("artefakt.json: originalitaet ungeprüft markiert", daten.get("originalitaet") == "ungeprüft")

print()
if fehler:
    print(f"{len(fehler)} Prüfung(en) fehlgeschlagen: {fehler}")
    sys.exit(1)
print("Alle Prüfungen bestanden.")
