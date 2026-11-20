"""Impressum und Datenschutz als Daten: Schema, Prüfung, Aufbereitung für die Vorlagen.

Dateien in inhalt/rechtliches/:
  impressum.json    feste Felder (FELDER_IMPRESSUM), alles Klartext ohne HTML
  datenschutz.json  Verantwortlicher und Kontakt (FELDER_DATENSCHUTZ), leer = Angaben aus dem Impressum
  datenschutz.md    übrige Abschnitte, Markdown über mini_md (gleiche Abdichtung wie Thementexte);
                    jede Zeile "## Titel" beginnt einen Abschnitt, "[AUSFÜLLEN]" wird als Platzhalter markiert

Pflichtfelder zeigen bei leerem Wert den Platzhalter, optionale Felder werden dann weggelassen.
Der "Gerüst"-Hinweis erscheint nur, solange ein Pflichtfeld leer ist (oder im Datenschutztext noch [AUSFÜLLEN] steht).
Die Vorlagen escapen alle Werte (Jinja-Autoescape); die Prüfung lehnt zusätzlich < und > in Feldern ab.
"""
import json
import re
from pathlib import Path

import artefakt_daten
import mini_md

PLATZHALTER = "[AUSFÜLLEN]"
TEXT_MAX = 30_000
Datenfehler = artefakt_daten.Datenfehler

# (Schlüssel, Beschriftung, höchstens Zeichen, mehrzeilig, Pflicht)
FELDER_IMPRESSUM = [
    ("name", "Name", 200, False, True),
    ("anschrift", "Anschrift (ladungsfähig, je Zeile eine)", 500, True, True),
    ("email", "E-Mail", 200, False, True),
    ("telefon", "Telefon (optional)", 60, False, False),
    ("ust_hinweis", "Umsatzsteuer-ID oder Hinweis zur Kleinunternehmerregelung (optional)", 300, False, False),
    ("aufsicht_register", "Aufsichtsbehörde oder Registereintrag (optional)", 500, True, False),
    ("verantwortlich_abweichend", "Verantwortliche Person für den Inhalt, falls abweichend: Name und Anschrift (optional)", 500, True, False),
]
FELDER_DATENSCHUTZ = [
    ("verantwortlicher", "Verantwortlicher: Name und Anschrift (leer = wie im Impressum)", 500, True, False),
    ("kontakt", "Kontakt für Datenschutzfragen (leer = E-Mail des Impressums)", 200, False, False),
]
EMAIL = re.compile(r"^[^@\s<>\"'&]{1,64}@[^@\s<>\"'&]{1,190}\.[^@\s<>\"'&.]{2,}$")
_STEUER = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")


def _feld(wert, schluessel, beschriftung, max_len, mehrzeilig):
    name = beschriftung.split(" (")[0].split(":")[0]
    if not isinstance(wert, str):
        raise Datenfehler(f"{name}: Text erwartet")
    wert = wert.replace("\r\n", "\n").replace("\r", "\n").strip()
    if len(wert) > max_len:
        raise Datenfehler(f"{name}: höchstens {max_len} Zeichen")
    if "<" in wert or ">" in wert:
        raise Datenfehler(f"{name}: kein HTML erlaubt (die Zeichen < und > sind nicht möglich)")
    if _STEUER.search(wert) or (not mehrzeilig and "\n" in wert):
        raise Datenfehler(f"{name}: ungültiges Zeichen oder Zeilenumbruch")
    if mehrzeilig:
        wert = "\n".join(z.strip() for z in wert.split("\n"))
    if schluessel == "email" and wert and not EMAIL.match(wert):
        raise Datenfehler("E-Mail: ungültige Adresse")
    return wert


def _pruefe_felder(daten, felder, was):
    if not isinstance(daten, dict):
        raise Datenfehler(f"{was}: Objekt erwartet")
    fremd = set(daten) - {f[0] for f in felder}
    if fremd:
        raise Datenfehler(f"{was}: unbekannte Felder {', '.join(sorted(map(str, fremd)))}")
    return {k: _feld(daten.get(k, ""), k, b, m, ml) for k, b, m, ml, _ in felder}


def pruefe_impressum(daten):
    return _pruefe_felder(daten, FELDER_IMPRESSUM, "Impressum")


def abschnitte_datenschutz(text):
    """Teilt den Datenschutztext an '## Titel'-Zeilen und rendert jeden Abschnitt: [{titel, html}]."""
    teile = re.split(r"(?m)^## +(.+)$", text)
    if teile[0].strip():
        raise Datenfehler("Datenschutztext: muss mit einer Zeile '## Überschrift' beginnen")
    if len(teile) < 3:
        raise Datenfehler("Datenschutztext: mindestens ein Abschnitt (Zeile '## Überschrift') nötig")
    aus = []
    for i in range(1, len(teile) - 1, 2):
        titel = teile[i].strip()
        if len(titel) > 200:
            raise Datenfehler("Datenschutztext: Überschriften höchstens 200 Zeichen")
        aus.append({"titel": titel, "html": _platzhalter_markieren(mini_md.render(teile[i + 1]))})
    return aus


def _platzhalter_markieren(text):
    """[AUSFÜLLEN] im Text (nicht in Tags und Attributen) als <mark> auszeichnen."""
    marke = f'<mark class="platzhalter">{PLATZHALTER}</mark>'
    teile = re.split(r"(<[^>]*>)", text)       # in Attributen sind < und > maskiert, Tags also zuverlässig erkennbar
    return "".join(t if t.startswith("<") else t.replace(PLATZHALTER, marke) for t in teile)


def pruefe_datenschutz(daten):
    """Gibt {verantwortlicher, kontakt, text} zurück; wirft Datenfehler / mini_md.UnsicheresHTML."""
    if not isinstance(daten, dict):
        raise Datenfehler("Datenschutz: Objekt erwartet")
    text = daten.get("text", "")
    d = _pruefe_felder({k: v for k, v in daten.items() if k != "text"}, FELDER_DATENSCHUTZ, "Datenschutz")
    text = artefakt_daten._text(text, "Datenschutztext", TEXT_MAX)
    d["text"] = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n") + "\n"
    abschnitte_datenschutz(d["text"])         # wirft bei unerlaubtem HTML oder fehlenden Überschriften
    return d


def pruefe(daten):
    """daten: {impressum: {...}, datenschutz: {...}} -> geprüfte Kopie."""
    if not isinstance(daten, dict):
        raise Datenfehler("Objekt erwartet")
    return {"impressum": pruefe_impressum(daten.get("impressum", {})),
            "datenschutz": pruefe_datenschutz(daten.get("datenschutz", {}))}


# ---------- Dateien ----------

def pfade(wurzel):
    o = Path(wurzel) / "inhalt/rechtliches"
    return {"ordner": o, "impressum": o / "impressum.json", "datenschutz_json": o / "datenschutz.json",
            "datenschutz_md": o / "datenschutz.md"}


def lade(wurzel):
    """Liest und prüft die Dateien; fehlende Dateien zählen als leer. Gibt das Format von pruefe() zurück."""
    p = pfade(wurzel)

    def json_lesen(pfad):
        return json.loads(pfad.read_text(encoding="utf-8")) if pfad.is_file() else {}

    ds = json_lesen(p["datenschutz_json"])
    if not isinstance(ds, dict):
        raise Datenfehler("datenschutz.json: Objekt erwartet")
    ds["text"] = p["datenschutz_md"].read_text(encoding="utf-8") if p["datenschutz_md"].is_file() else ""
    if not ds["text"].strip():
        raise Datenfehler("datenschutz.md fehlt oder ist leer")
    return pruefe({"impressum": json_lesen(p["impressum"]), "datenschutz": ds})


def dateitexte(daten):
    """Geprüfte Daten -> {Dateiname: Text} für das Speichern."""
    def js(d):
        return json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    ds = dict(daten["datenschutz"])
    text = ds.pop("text")
    return {"impressum.json": js(daten["impressum"]), "datenschutz.json": js(ds), "datenschutz.md": text}


# ---------- Aufbereitung für die Vorlagen ----------

def _zeilen(text):
    return [z for z in text.split("\n") if z] if text else []


def kontexte(daten):
    """Geprüfte Daten -> {"impressum": Kontext, "datenschutz": Kontext} (Variable recht in den Vorlagen)."""
    i, d = daten["impressum"], daten["datenschutz"]
    imp = {
        "name": i["name"], "anschrift": _zeilen(i["anschrift"]), "email": i["email"], "telefon": i["telefon"],
        "ust_hinweis": i["ust_hinweis"], "aufsicht_register": _zeilen(i["aufsicht_register"]),
        "verantwortlich_abweichend": _zeilen(i["verantwortlich_abweichend"]),
    }
    imp["geruest"] = not (imp["name"] and imp["anschrift"] and imp["email"])
    verantwortlicher = _zeilen(d["verantwortlicher"])
    if not verantwortlicher and imp["name"] and imp["anschrift"]:
        verantwortlicher = [imp["name"]] + imp["anschrift"]
    kontakt = d["kontakt"] or imp["email"]
    abschnitte = abschnitte_datenschutz(d["text"])
    ds = {"verantwortlicher": verantwortlicher, "kontakt": kontakt, "abschnitte": abschnitte,
          "geruest": not (verantwortlicher and kontakt) or PLATZHALTER in d["text"]}
    return {"impressum": imp, "datenschutz": ds}
