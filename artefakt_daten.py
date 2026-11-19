"""Deklarative Inhalte eines Artefakts: Aufgaben (aufgaben.json) und Kurzfragen (kurzfragen.json).

Aufgaben, Lösungsschritte, Antwortfelder und Kurzfragen stehen als Daten neben inhalt.de.md und werden hier
in das HTML der Bausteine <lp-schritt>, <lp-eingabe> und <lp-kurzfrage> übersetzt. Im Markdown markieren
die Platzhalter-Blöcke [[aufgaben]] und [[kurzfragen]] die Stelle. widget.js bleibt nur für Simulationen.

Genutzt von build.py (Seiten), editor/ (Prüfen, Vorschau) und den pruefung.py-Skripten (seitentext()).

aufgaben.json:
  {"aufgaben": [{"titel": "Aufgabe", "text": "Markdown",
                 "schritte": [{"titel": "…", "hinweis": "…", "offen": false,
                               "formeln": ["TeX", …], "erklaerung": "Markdown"}],
                 "antworten": [{"beschriftung": "Text mit <i>, <sub>, $…$", "richtig": 3.16,
                                "toleranz": 1, "einheit": "V", "hinweis_falsch": "…"}]}]}
kurzfragen.json:
  {"fragen": [{"frage": "…", "optionen": ["…", "…"], "richtig": 1, "erklaerung": "…"}]}
"""
import html
import json
import math
import re
from pathlib import Path

import mini_md


class Datenfehler(ValueError):
    """Daten passen nicht zum Schema."""


# Zustände je Artefakt (council.status). "freigegeben" setzt später nur der Council, nie der Editor.
STATUS = {"nicht geprueft": "Entwurf", "im council": "im Council", "freigegeben": "freigegeben"}
NAME = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,48}[a-z0-9])?$")


def _text(wert, feld, max_len, leer_ok=True):
    if not isinstance(wert, str):
        raise Datenfehler(f"{feld}: Text erwartet")
    if len(wert) > max_len:
        raise Datenfehler(f"{feld}: höchstens {max_len} Zeichen")
    if not leer_ok and not wert.strip():
        raise Datenfehler(f"{feld}: darf nicht leer sein")
    if "\x00" in wert:
        raise Datenfehler(f"{feld}: ungültiges Zeichen")
    return wert


def _zahl(wert, feld):
    if isinstance(wert, bool) or not isinstance(wert, (int, float)) or not math.isfinite(wert):
        raise Datenfehler(f"{feld}: Zahl erwartet")
    return wert


def _schluessel(d, feld, erlaubt, pflicht=()):
    if not isinstance(d, dict):
        raise Datenfehler(f"{feld}: Objekt erwartet")
    fremd = set(d) - set(erlaubt)
    if fremd:
        raise Datenfehler(f"{feld}: unbekannte Felder {', '.join(sorted(fremd))}")
    for p in pflicht:
        if p not in d:
            raise Datenfehler(f"{feld}: {p} fehlt")


def _liste(wert, feld, max_n, min_n=0):
    if not isinstance(wert, list):
        raise Datenfehler(f"{feld}: Liste erwartet")
    if not min_n <= len(wert) <= max_n:
        raise Datenfehler(f"{feld}: {min_n} bis {max_n} Einträge erwartet")
    return wert


def pruefe_aufgaben(daten):
    """Prüft aufgaben.json; wirft Datenfehler oder mini_md.UnsicheresHTML. Gibt die Daten zurück."""
    _schluessel(daten, "aufgaben.json", ("aufgaben",), ("aufgaben",))
    for i, a in enumerate(_liste(daten["aufgaben"], "aufgaben", 20), 1):
        f = f"Aufgabe {i}"
        _schluessel(a, f, ("titel", "text", "schritte", "antworten"), ("titel", "text", "schritte", "antworten"))
        _text(a["titel"], f + " Titel", 120, leer_ok=False)
        _text(a["text"], f + " Text", 20000)
        mini_md.render(a["text"])
        for j, s in enumerate(_liste(a["schritte"], f + " Schritte", 40), 1):
            g = f"{f}, Schritt {j}"
            _schluessel(s, g, ("titel", "hinweis", "offen", "formeln", "erklaerung"), ("titel",))
            _text(s["titel"], g + " Titel", 200, leer_ok=False)
            _text(s.get("hinweis", ""), g + " Hinweis", 600)
            if not isinstance(s.get("offen", False), bool):
                raise Datenfehler(g + " offen: ja/nein erwartet")
            for k, tex in enumerate(_liste(s.get("formeln", []), g + " Formeln", 12), 1):
                _text(tex, f"{g} Formel {k}", 4000, leer_ok=False)
            _text(s.get("erklaerung", ""), g + " Erklärung", 20000)
            mini_md.render(s.get("erklaerung", ""))
        for j, w in enumerate(_liste(a["antworten"], f + " Antwortfelder", 20), 1):
            g = f"{f}, Antwortfeld {j}"
            _schluessel(w, g, ("beschriftung", "richtig", "toleranz", "einheit", "hinweis_falsch"),
                        ("beschriftung", "richtig", "toleranz"))
            _text(w["beschriftung"], g + " Beschriftung", 400, leer_ok=False)
            mini_md.saeubere_html(w["beschriftung"], nur_inline=True)
            _zahl(w["richtig"], g + " Sollwert")
            if not 0 < _zahl(w["toleranz"], g + " Toleranz") <= 100:
                raise Datenfehler(g + " Toleranz: größer 0 und höchstens 100 %")
            _text(w.get("einheit", ""), g + " Einheit", 30)
            _text(w.get("hinweis_falsch", ""), g + " Hinweis bei falscher Antwort", 600)
    return daten


def pruefe_kurzfragen(daten):
    _schluessel(daten, "kurzfragen.json", ("fragen",), ("fragen",))
    for i, q in enumerate(_liste(daten["fragen"], "fragen", 40), 1):
        f = f"Kurzfrage {i}"
        _schluessel(q, f, ("frage", "optionen", "richtig", "erklaerung"), ("frage", "optionen", "richtig"))
        _text(q["frage"], f + " Frage", 1000, leer_ok=False)
        for j, o in enumerate(_liste(q["optionen"], f + " Optionen", 8, 2), 1):
            _text(o, f"{f} Option {j}", 500, leer_ok=False)
        r = q["richtig"]
        if isinstance(r, bool) or not isinstance(r, int) or not 0 <= r < len(q["optionen"]):
            raise Datenfehler(f + ": richtige Option fehlt oder ungültig")
        _text(q.get("erklaerung", ""), f + " Erklärung", 2000)
    return daten


def zahl_attr(x):
    """Zahl für ein HTML-Attribut, so kurz wie möglich (3.1606, 50, -65.4545)."""
    if isinstance(x, int):
        return str(x)
    return repr(float(x))


def _a(text):
    return html.escape(text, quote=True)


def schritt_html(nr, s):
    attr = f' nr="{nr}" titel="{_a(s["titel"])}"'
    if s.get("hinweis"):
        attr += f' hinweis="{_a(s["hinweis"])}"'
    if s.get("offen"):
        attr += " offen"
    teile = [f"<lp-schritt{attr}>"]
    for tex in s.get("formeln", []):
        teile.append('<lp-formel anzeige>' + html.escape(tex.strip(), quote=False) + '</lp-formel>')
    if s.get("erklaerung", "").strip():
        teile.append(mini_md.render(s["erklaerung"]))
    teile.append("</lp-schritt>")
    return "\n".join(teile)


def aufgaben_html(daten):
    teile = []
    for a in daten["aufgaben"]:
        teile += ['<section class="aufgabe">', f"<h3>{html.escape(a['titel'], quote=False)}</h3>"]
        if a["text"].strip():
            teile.append(mini_md.render(a["text"]))
        teile.append("</section>")
        if a["schritte"]:
            teile += ['<section class="loesung">', "<h3>Lösung Schritt für Schritt</h3>"]
            teile += [schritt_html(i, s) for i, s in enumerate(a["schritte"], 1)]
            teile.append("</section>")
        if a["antworten"]:
            teile.append('<section class="antwortfeld">')
            for w in a["antworten"]:
                attr = f' richtig="{zahl_attr(w["richtig"])}" toleranz="{zahl_attr(w["toleranz"])}"'
                if w.get("einheit"):
                    attr += f' einheit="{_a(w["einheit"])}"'
                if w.get("hinweis_falsch"):
                    attr += f' hinweis-falsch="{_a(w["hinweis_falsch"])}"'
                teile.append(f"<lp-eingabe{attr}>{mini_md.saeubere_html(w['beschriftung'], nur_inline=True)}</lp-eingabe>")
            teile.append("</section>")
    return "\n".join(teile)


def kurzfragen_html(daten):
    t = mini_md.text_mit_formeln
    teile = ['<div class="kurzfragen" data-kurzfragen>']
    for i, q in enumerate(daten["fragen"], 1):
        teile += [f'<lp-kurzfrage nr="{i}">', f"<p>{t(q['frage'])}</p>", "<ol>"]
        teile += [f"<li data-richtig>{t(o)}</li>" if j == q["richtig"] else f"<li>{t(o)}</li>"
                  for j, o in enumerate(q["optionen"])]
        teile.append("</ol>")
        if q.get("erklaerung"):
            teile.append(f"<p data-erklaerung>{t(q['erklaerung'])}</p>")
        teile.append("</lp-kurzfrage>")
    teile += ['<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>', "</div>"]
    return "\n".join(teile)


LEER_AUFGABEN = {"aufgaben": []}
LEER_KURZFRAGEN = {"fragen": []}


def lade_json(pfad, leer):
    if not pfad.is_file():
        return json.loads(json.dumps(leer))
    return json.loads(pfad.read_text(encoding="utf-8"))


def lade(ordner):
    """Alle Teile eines Artefakts: meta, inhalt (Markdown), aufgaben, kurzfragen."""
    ordner = Path(ordner)
    return {
        "meta": json.loads((ordner / "artefakt.json").read_text(encoding="utf-8")),
        "inhalt": (ordner / "inhalt.de.md").read_text(encoding="utf-8"),
        "aufgaben": lade_json(ordner / "aufgaben.json", LEER_AUFGABEN),
        "kurzfragen": lade_json(ordner / "kurzfragen.json", LEER_KURZFRAGEN),
    }


def abschnitt_id(titel):
    return (titel.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
            .replace(" ", "-"))


def abschnitte_html(inhalt, aufgaben, kurzfragen):
    """Markdown mit eingesetzten Aufgaben/Kurzfragen -> [{id, titel, html}]. Prüft die Platzhalter."""
    pruefe_aufgaben(aufgaben)
    pruefe_kurzfragen(kurzfragen)
    namen = mini_md.platzhalter_in(inhalt)
    for name in set(namen):
        if namen.count(name) > 1:
            raise Datenfehler(f"Platzhalter [[{name}]] steht mehrfach im Text")
    if aufgaben["aufgaben"] and "aufgaben" not in namen:
        raise Datenfehler("Es gibt Aufgaben, aber der Platzhalter [[aufgaben]] fehlt im Text")
    if kurzfragen["fragen"] and "kurzfragen" not in namen:
        raise Datenfehler("Es gibt Kurzfragen, aber der Platzhalter [[kurzfragen]] fehlt im Text")
    platz = {"aufgaben": aufgaben_html(aufgaben) if aufgaben["aufgaben"] else "",
             "kurzfragen": kurzfragen_html(kurzfragen) if kurzfragen["fragen"] else ""}
    teile = mini_md.abschnitte(inhalt)
    if not teile:
        raise Datenfehler("Der Text braucht mindestens einen Reiter (Zeile '## Titel')")
    ids = [abschnitt_id(t) for t, _ in teile]
    if len(set(ids)) != len(ids):
        raise Datenfehler("Zwei Reiter haben denselben Titel")
    return [{"id": abschnitt_id(t), "titel": t, "html": mini_md.render(md, platz)} for t, md in teile]


def seitentext(ordner):
    """Gerendertes HTML aller Reiter eines Artefakts (für die Abgleiche in pruefung.py)."""
    d = lade(ordner)
    return "\n".join(a["html"] for a in abschnitte_html(d["inhalt"], d["aufgaben"], d["kurzfragen"]))
