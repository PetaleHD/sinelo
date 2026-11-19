#!/usr/bin/env python3
"""Einmalige Umstellung: Aufgaben, Lösungsschritte, Antwortfelder und Kurzfragen aus inhalt.de.md
in aufgaben.json und kurzfragen.json verschieben (Platzhalter [[aufgaben]] / [[kurzfragen]] im Text).

Aufruf: python3 tools/aufgaben_migrieren.py artefakte/<modul>/<thema> [...]
Bricht ab, wenn die erwartete Struktur nicht gefunden wird; überschreibt nichts, was schon migriert ist.
"""
import html
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path


class _Attrs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.attrs = None

    def handle_starttag(self, tag, attrs):
        if self.attrs is None:
            self.attrs = dict(attrs)


def attribute(starttag):
    p = _Attrs()
    p.feed(starttag)
    return p.attrs


def zahl(text):
    return int(text) if re.fullmatch(r"-?\d+", text) else float(text)


def bloecke(text):
    return [b.strip("\n") for b in re.split(r"\n\s*\n", text.strip("\n")) if b.strip()]


def schritt(start, rumpf):
    a = attribute(start)
    formeln, rest = [], []
    for b in bloecke(rumpf):
        m = re.fullmatch(r"\$\$(.+?)\$\$", b.strip(), re.S)
        if m and "$$" not in m.group(1) and not rest:
            formeln.append(m.group(1).strip())
        else:
            rest.append(b)
    s = {"titel": a["titel"]}
    if a.get("hinweis"):
        s["hinweis"] = a["hinweis"]
    s["offen"] = "offen" in a
    s["formeln"] = formeln
    s["erklaerung"] = "\n\n".join(rest)
    return s


def migriere(ordner):
    ordner = Path(ordner)
    md = ordner / "inhalt.de.md"
    if (ordner / "aufgaben.json").exists() or (ordner / "kurzfragen.json").exists():
        raise SystemExit(f"{ordner}: schon migriert")
    text = md.read_text(encoding="utf-8")

    # --- Aufgabe, Lösung, Antwortfeld ---
    m = re.search(r'<section class="aufgabe">\n(.*?)\n</section>\s*'
                  r'<section class="loesung">\n(.*?)\n</section>\s*'
                  r'<section class="antwortfeld">\n(.*?)\n</section>\n', text, re.S)
    if not m:
        raise SystemExit(f"{ordner}: Aufgabenblock nicht gefunden")
    aufg, loes, antw = m.groups()
    t = re.match(r"\s*### +([^\n]+)\n(.*)", aufg, re.S)
    titel, aufgabentext = t.group(1).strip(), t.group(2).strip("\n")
    if not re.match(r"\s*### Lösung Schritt für Schritt\n", loes):
        raise SystemExit(f"{ordner}: Lösungsüberschrift unerwartet")
    schritte = [schritt(s, r) for s, r in re.findall(r"(<lp-schritt\b[^>]*>)(.*?)</lp-schritt>", loes, re.S)]
    nrs = [attribute(s)["nr"] for s in re.findall(r"<lp-schritt\b[^>]*>", loes)]
    assert nrs == [str(i) for i in range(1, len(nrs) + 1)], nrs
    antworten = []
    for start, innen in re.findall(r"(<lp-eingabe\b[^>]*>)(.*?)</lp-eingabe>", antw, re.S):
        a = attribute(start)
        w = {"beschriftung": innen, "richtig": zahl(a["richtig"]), "toleranz": zahl(a["toleranz"])}
        if a.get("einheit"):
            w["einheit"] = a["einheit"]
        if a.get("hinweis-falsch"):
            w["hinweis_falsch"] = a["hinweis-falsch"]
        antworten.append(w)
    aufgaben = {"aufgaben": [{"titel": titel, "text": aufgabentext, "schritte": schritte, "antworten": antworten}]}
    text = text[:m.start()] + "[[aufgaben]]\n" + text[m.end():]

    # --- Kurzfragen ---
    k = re.search(r'<div class="kurzfragen" data-kurzfragen>\n(.*?)'
                  r'<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>\n\n</div>', text, re.S)
    if not k:
        raise SystemExit(f"{ordner}: Kurzfragenblock nicht gefunden")
    fragen = []
    for start, innen in re.findall(r"(<lp-kurzfrage\b[^>]*>)(.*?)</lp-kurzfrage>", k.group(1), re.S):
        frage = re.search(r"^<p>(.*?)</p>$", innen, re.M).group(1)
        optionen, richtig = [], None
        for i, (attr, o) in enumerate(re.findall(r"<li( data-richtig)?>(.*?)</li>", innen)):
            optionen.append(html.unescape(o))
            if attr:
                assert richtig is None
                richtig = i
        erkl = re.search(r"<p data-erklaerung>(.*?)</p>", innen, re.S)
        for teil in [frage] + optionen + ([erkl.group(1)] if erkl else []):
            assert "<" not in teil, teil
        q = {"frage": html.unescape(frage), "optionen": optionen, "richtig": richtig}
        if erkl:
            q["erklaerung"] = html.unescape(erkl.group(1))
        fragen.append(q)
    kurzfragen = {"fragen": fragen}
    text = text[:k.start()] + "[[kurzfragen]]" + text[k.end():]

    (ordner / "aufgaben.json").write_text(json.dumps(aufgaben, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ordner / "kurzfragen.json").write_text(json.dumps(kurzfragen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md.write_text(text, encoding="utf-8")

    # --- widget.js: Kurzfragen-Auswertung (jetzt static/js/kurzfragen.js) und Antwortwerte entfernen ---
    w = ordner / "widget.js"
    js = w.read_text(encoding="utf-8")
    js2 = re.sub(r"\n  /\* Auswertung der Kurzfragen:.*?\n  function kurzfragenZaehlen\(\) \{.*?\n  \}\n", "\n", js, flags=re.S)
    js2 = js2.replace("    kurzfragenZaehlen();\n", "")
    js2 = re.sub(r',\n    "antwort_[A-Za-z0-9_]+": [-0-9.e]+', "", js2)
    if "kurzfragenZaehlen" in js2 or "antwort_" in js2:
        raise SystemExit(f"{ordner}: widget.js nicht vollständig umgestellt")
    w.write_text(js2, encoding="utf-8")
    print(f"{ordner}: {len(schritte)} Schritte, {len(antworten)} Antwortfelder, {len(fragen)} Kurzfragen")


if __name__ == "__main__":
    for o in sys.argv[1:]:
        migriere(o)
