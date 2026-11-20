"""Gemeinsame Hilfen für die pruefung.py der GET-Seiten (Council-Stufe 2, reines Python).

Eine Prüfung rechnet die Zahlen der Lernvorlage (Rechenweg, Kurzlösungen, Startwerte der Simulationen) auf einem
zweiten Weg nach (Gauß-Verfahren, numerische Integration) und gleicht sie mit dem gebauten Seitentext und mit
widget.js ab. Aufruf in der Seite: from tools import pruefhilfe as ph (Projektwurzel steht in sys.path).
"""
import math
import re
import sys
from pathlib import Path

import artefakt_daten


class Pruefer:
    def __init__(self, ordner):
        self.ordner = Path(ordner)
        self.fehler = []
        self.text = artefakt_daten.seitentext(self.ordner)
        w = self.ordner / "widget.js"
        self.widget = w.read_text(encoding="utf-8") if w.is_file() else ""
        d = artefakt_daten.lade(self.ordner)
        self.meta = d["meta"]
        self.abschnitte = {a["id"]: a["html"] for a in artefakt_daten.abschnitte_html(d["inhalt"], d["aufgaben"], d["kurzfragen"])}

    def kurzfragen(self, anzahl):
        """Reiter „kurzfragen“: Markdown-Liste mit den Fragen und <ol class="ans"> mit den Antworten, gleich viele."""
        h = self.abschnitte.get("kurzfragen", "")
        a = re.search(r'<ol class="ans">(.*?)</ol>', h, re.S)
        n_a = len(re.findall(r"<li>", a.group(1))) if a else 0
        f = re.search(r"<ol>(.*?)</ol>", h, re.S)
        n_f = len(re.findall(r"<li>", f.group(1))) if f else 0
        self.pruefe(f"{anzahl} Kurzfragen und ebenso viele Antworten", n_f == anzahl == n_a, f"{n_f} Fragen, {n_a} Antworten")

    def pruefe(self, name, bedingung, detail=""):
        print(("ok     " if bedingung else "FEHLER ") + name + (f"  [{detail}]" if detail else ""))
        if not bedingung:
            self.fehler.append(name)

    def nahe(self, name, a, b, rel=1e-9, ab=1e-12):
        self.pruefe(name, abs(a - b) <= max(rel * abs(b), ab), f"{a!r} gegen {b!r}")

    def im_text(self, wert, nk, einheit_faktor=1.0, was=""):
        """Der gerundete Wert steht als TeX ('2{,}04') oder als Text ('2,04') im Seitentext."""
        s = f"{wert * einheit_faktor:.{nk}f}"
        tex, de = s.replace(".", "{,}"), s.replace(".", ",")
        self.pruefe(f"Seitentext nennt {de} {was}".strip(), tex in self.text or de in self.text)

    def im_widget(self, s, was=None):
        self.pruefe(f"widget.js enthält {was or s[:50]}", s in self.widget)

    def ende(self):
        print()
        if self.fehler:
            print(f"{len(self.fehler)} Prüfung(en) fehlgeschlagen: {self.fehler}")
            sys.exit(1)
        print("Alle Prüfungen bestanden.")


def par(*r):
    if any(x == 0 for x in r):
        return 0.0
    return 1 / sum(1 / x for x in r if x != math.inf) if any(x != math.inf for x in r) else math.inf


def loese(a, b):
    """Gauß-Verfahren mit Spaltenpivot."""
    n = len(b)
    m = [list(map(float, z)) + [float(b[i])] for i, z in enumerate(a)]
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


def integral(f, a, b, n=20000):
    """Trapezregel."""
    h = (b - a) / n
    return h * (0.5 * f(a) + sum(f(a + i * h) for i in range(1, n)) + 0.5 * f(b))
