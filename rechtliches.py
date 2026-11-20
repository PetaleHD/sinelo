"""Angaben für Impressum und Datenschutz als Daten: Felder, Prüfung, Variablen für die Seitentexte.

Dateien in inhalt/rechtliches/:
  impressum.json    feste Felder (FELDER_IMPRESSUM), alles Klartext ohne HTML
  datenschutz.json  Verantwortlicher und Kontakt (FELDER_DATENSCHUTZ), leer = Angaben aus dem Impressum
Die Seitentexte selbst (Markdown, mit den Feldern als Variablen {{name}} usw.) liegen in inhalt/seiten/, siehe seiten.py.

Pflichtfelder zeigen bei leerem Wert den Platzhalter, optionale Felder lassen ihre Zeile weg.
Die Prüfung lehnt < und > in Feldern ab; seiten.py escaped die Werte beim Einsetzen zusätzlich.
"""
import json
import re
from pathlib import Path

import artefakt_daten

PLATZHALTER = "[AUSFÜLLEN]"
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


def pruefe_datenschutz(daten):
    """Gibt {verantwortlicher, kontakt} zurück; der Text der Seite liegt in inhalt/seiten/datenschutz.md."""
    return _pruefe_felder(daten, FELDER_DATENSCHUTZ, "Datenschutz")


def pruefe(daten):
    """daten: {impressum: {...}, datenschutz: {...}} -> geprüfte Kopie."""
    if not isinstance(daten, dict):
        raise Datenfehler("Objekt erwartet")
    return {"impressum": pruefe_impressum(daten.get("impressum", {})),
            "datenschutz": pruefe_datenschutz(daten.get("datenschutz", {}))}


# ---------- Dateien ----------

def pfade(wurzel):
    o = Path(wurzel) / "inhalt/rechtliches"
    return {"ordner": o, "impressum": o / "impressum.json", "datenschutz": o / "datenschutz.json"}


def lade(wurzel):
    """Liest und prüft die Dateien; fehlende Dateien zählen als leer. Gibt das Format von pruefe() zurück."""
    p = pfade(wurzel)

    def json_lesen(pfad):
        return json.loads(pfad.read_text(encoding="utf-8")) if pfad.is_file() else {}

    return pruefe({"impressum": json_lesen(p["impressum"]), "datenschutz": json_lesen(p["datenschutz"])})


def dateitexte(daten):
    """Geprüfte Daten -> {Dateiname: Text} für das Speichern."""
    def js(d):
        return json.dumps(d, ensure_ascii=False, indent=2) + "\n"
    return {"impressum.json": js(daten["impressum"]), "datenschutz.json": js(daten["datenschutz"])}


def zeilen(text):
    return [z for z in text.split("\n") if z] if text else []


def variablen(daten):
    """Geprüfte Daten -> {Name: Text} für die Variablen {{name}} in den Seitentexten (Zeilen mit \\n getrennt).
    verantwortlicher: Angabe aus datenschutz.json, sonst Name und Anschrift des Impressums; kontakt: sonst E-Mail."""
    i, d = daten["impressum"], daten["datenschutz"]
    v = dict(i)
    verantwortlicher = "\n".join(zeilen(d["verantwortlicher"]))
    if not verantwortlicher and i["name"] and i["anschrift"]:
        verantwortlicher = i["name"] + "\n" + "\n".join(zeilen(i["anschrift"]))
    v["verantwortlicher"] = verantwortlicher
    v["kontakt"] = d["kontakt"] or i["email"]
    return v


# Pflicht: leer -> Platzhalter [AUSFÜLLEN]; alle anderen Variablen: leer -> die Zeile mit der Variablen entfällt
PFLICHT_VARIABLEN = ("name", "anschrift", "email", "verantwortlicher", "kontakt")
VARIABLEN = tuple(f[0] for f in FELDER_IMPRESSUM) + ("verantwortlicher", "kontakt")
