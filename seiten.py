"""Feste und freie Seiten als Daten: je Seite eine Markdown-Datei inhalt/seiten/<name>.md mit Kopfzeilen.

Aufbau einer Datei:
  ---
  titel: Überschrift der Seite          (Pflicht, Klartext)
  tab: Titel im Browser-Tab             (optional, sonst titel)
  beschreibung: Meta-Beschreibung       (optional)
  pfad: Beschriftung über der Überschrift (optional)
  fussmenue: ja                         (nur freie Seiten: Link im Fuß)
  ---
  Einleitung (Markdown über mini_md, gleiche Abdichtung wie Thementexte; HTML nur mit erlaubten Elementen)

  ## Abschnitt
  Text ...

Variablen: {{name}}, {{anschrift}}, {{email}}, {{telefon}}, {{ust_hinweis}}, {{aufsicht_register}},
{{verantwortlich_abweichend}}, {{verantwortlicher}}, {{kontakt}} (Werte aus inhalt/rechtliches/, siehe rechtliches.py).
Werte werden escaped eingesetzt. Ist ein Pflichtwert (name, anschrift, email, verantwortlicher, kontakt) leer, steht
dort der Platzhalter [AUSFÜLLEN]; bei allen anderen entfällt die Zeile mit der Variablen, ein Abschnitt ohne Text entfällt ganz.

Nichts ist gesperrt (Festlegung Luis): auch der Hinweis zur TU Braunschweig, die Fußlinks und die Entwurfs-Kennzeichnung der
Artefakte sind normale, vorbefüllte Inhalte. Der Editor zeigt nur einen dezenten Hinweis (warnungen()), wenn etwas
Rechtlich-Übliches fehlt.

Allgemeines: inhalt/seiten/allgemein.json {"fuss_text": Klartext, "fuss_links": [{"text", "url"}], "entwurf_hinweis": Klartext
mit {version}}; dazu kommen im Fuß freie Seiten mit "fussmenue: ja".
"""
import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote

import artefakt_daten
import mini_md
import rechtliches

Datenfehler = artefakt_daten.Datenfehler
PLATZHALTER = rechtliches.PLATZHALTER
TEXT_MAX = 30_000
ORDNER = "inhalt/seiten"
SLUG = re.compile(r"^[a-z][a-z0-9-]{1,48}[a-z0-9]$")
_VARIABLE = re.compile(r"\{\{\s*([A-Za-z_]+)\s*\}\}")
_KOPF = re.compile(r"\A---\n(.*?)\n---\n?", re.S)
# Namen, die freie Seiten nie bekommen (Pfade der Website, Dateien in inhalt/seiten/)
RESERVIERT = {"static", "artefakte", "module", "startseite", "impressum", "datenschutz", "lizenzen", "en-start",
              "fusszeile", "en", "de", "index", "sw", "manifest"}

# (Schlüssel, Beschriftung, höchstens Zeichen, Pflicht)
KOPF_FELDER = [
    ("titel", "Titel (Überschrift der Seite)", 160, True),
    ("tab", "Titel im Browser-Tab (leer = wie Titel)", 160, False),
    ("beschreibung", "Meta-Beschreibung für Suchmaschinen (optional)", 300, False),
    ("pfad", "Beschriftung über der Überschrift (optional)", 60, False),
]

_GERUEST = {
    "impressum": 'Dieses Impressum ist ein Gerüst. Alle mit <mark class="platzhalter">[AUSFÜLLEN]</mark> markierten '
                 'Stellen müssen vor der Veröffentlichung ausgefüllt und rechtlich geprüft werden. Es sind bewusst '
                 'keine Angaben erfunden.',
    "datenschutz": 'Diese Erklärung ist ein Gerüst. Stellen mit <mark class="platzhalter">[AUSFÜLLEN]</mark> sind offen. '
                   'Der Abschnitt „Was die Seite technisch tut“ beschreibt den Stand dieser Fassung und muss bei jeder '
                   'Änderung angepasst werden. Rechtliche Prüfung steht aus.',
}

# Feste Seiten: Anzeigename im Editor, Ausgabedatei, Adresse, Vorlage und Besonderheiten
FEST = {
    "startseite": dict(label="Startseite", ausgabe="de/index.html", url="/de/", vorlage="seite.html",
                       seitenleiste=True, lang="de"),
    "module": dict(label="Modulübersicht (Einleitung)", ausgabe="de/module/index.html", url="/de/module/",
                   vorlage="module.html", seitenleiste=True, lang="de", nav="module"),
    "impressum": dict(label="Impressum", ausgabe="de/impressum/index.html", url="/de/impressum/", vorlage="seite.html",
                      seitenleiste=False, lang="de", pflicht=("name", "anschrift", "email"), geruest=True,
                      felder="impressum"),
    "datenschutz": dict(label="Datenschutz", ausgabe="de/datenschutz/index.html", url="/de/datenschutz/",
                        vorlage="seite.html", seitenleiste=False, lang="de", pflicht=("verantwortlicher", "kontakt"),
                        geruest=True, felder="datenschutz"),
    "lizenzen": dict(label="Lizenzen (Einleitung)", ausgabe="de/lizenzen/index.html", url="/de/lizenzen/",
                     vorlage="seite.html", seitenleiste=False, lang="de", platzhalter=("liste",)),
    "en-start": dict(label="Englische Startseite („folgt“)", ausgabe="en/index.html", url="/en/", vorlage="seite.html",
                     seitenleiste=False, lang="en"),
}


def ist_fest(name):
    return name in FEST


# ---------- Kopfzeilen ----------

def _kopf_feld(wert, name, max_len):
    if not isinstance(wert, str):
        raise Datenfehler(f"{name}: Text erwartet")
    wert = wert.strip()
    if len(wert) > max_len:
        raise Datenfehler(f"{name}: höchstens {max_len} Zeichen")
    if "<" in wert or ">" in wert:
        raise Datenfehler(f"{name}: kein HTML erlaubt (die Zeichen < und > sind nicht möglich)")
    if re.search(r"[\x00-\x1f\x7f]", wert):
        raise Datenfehler(f"{name}: ungültiges Zeichen oder Zeilenumbruch")
    return wert


def zerlege(text):
    """Dateitext -> (Kopf {schluessel: wert}, Markdown-Text)."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    m = _KOPF.match(text)
    if not m:
        raise Datenfehler("Seitendatei: Kopf mit '---' fehlt")
    kopf = {}
    for z in m.group(1).split("\n"):
        if not z.strip():
            continue
        k, sep, v = z.partition(":")
        if not sep or not re.fullmatch(r"[a-z]+", k.strip()):
            raise Datenfehler(f"Seitendatei: Kopfzeile nicht lesbar: {z[:40]}")
        if k.strip() in kopf:
            raise Datenfehler(f"Seitendatei: Kopfzeile {k.strip()} doppelt")
        kopf[k.strip()] = v.strip()
    return kopf, text[m.end():]


def zusammen(kopf, text):
    zeilen = [f"{k}: {v}" for k, v in kopf.items() if v != ""]
    return "---\n" + "\n".join(zeilen) + "\n---\n" + text.replace("\r\n", "\n").replace("\r", "\n").strip("\n") + "\n"


def pruefe_kopf(kopf, fest):
    erlaubt = {k for k, *_ in KOPF_FELDER} | (set() if fest else {"fussmenue"})
    if not isinstance(kopf, dict):
        raise Datenfehler("Kopf: Objekt erwartet")
    fremd = set(kopf) - erlaubt
    if fremd:
        raise Datenfehler(f"Kopf: unbekannte Felder {', '.join(sorted(map(str, fremd)))}")
    aus = {}
    for k, beschriftung, max_len, pflicht in KOPF_FELDER:
        v = _kopf_feld(kopf.get(k, ""), beschriftung.split(" (")[0], max_len)
        if pflicht and not v:
            raise Datenfehler("Titel: darf nicht leer sein")
        aus[k] = v
    if not fest:
        f = kopf.get("fussmenue", "")
        if f not in ("", "ja", "nein"):
            raise Datenfehler("Fußmenü: 'ja' oder 'nein'")
        aus["fussmenue"] = "ja" if f == "ja" else ""
    return aus


# ---------- Text ----------

def _variablen_in(text):
    namen = []
    for m in _VARIABLE.finditer(text):
        if m.group(1) not in rechtliches.VARIABLEN:
            raise Datenfehler(f"Unbekannte Variable {{{{{m.group(1)}}}}} (erlaubt: "
                              + ", ".join("{{" + v + "}}" for v in rechtliches.VARIABLEN) + ")")
        namen.append(m.group(1))
    return namen


def teile(text):
    """Markdown -> (Einleitung, [(Titel, Text)]); Abschnitte beginnen mit '## Titel'."""
    t = re.split(r"(?m)^## +(.+)$", text)
    abschnitte = []
    for i in range(1, len(t) - 1, 2):
        titel = t[i].strip()
        if len(titel) > 200:
            raise Datenfehler("Überschriften höchstens 200 Zeichen")
        if "{{" in titel:
            raise Datenfehler("Variablen sind in Überschriften nicht möglich")
        abschnitte.append((titel, t[i + 1]))
    return t[0], abschnitte


def _ohne_leere_zeilen(text, werte):
    """Zeilen mit einer leeren, nicht verpflichtenden Variablen entfallen."""
    aus = []
    for z in text.split("\n"):
        if any(m.group(1) not in rechtliches.PFLICHT_VARIABLEN and not werte.get(m.group(1))
               for m in _VARIABLE.finditer(z)):
            continue
        aus.append(z)
    return "\n".join(aus)


def _einsetzen(text, werte):
    """Variablen im fertigen HTML ersetzen: im Text escaped (Zeilen mit <br>), in Attributen als URL-Teil."""
    def wert(name):
        return werte.get(name) or PLATZHALTER

    def im_text(m):
        return "<br>".join(html.escape(z, quote=False) for z in wert(m.group(1)).split("\n"))

    def im_attribut(m):
        return html.escape(quote(wert(m.group(1)).replace("\n", " "), safe="@+"), quote=True)

    teile_ = re.split(r"(<[^>]*>)", text)       # in Attributen sind < und > maskiert, Tags also zuverlässig erkennbar
    return "".join(_VARIABLE.sub(im_attribut, t) if t.startswith("<") else _VARIABLE.sub(im_text, t) for t in teile_)


def _platzhalter_markieren(text):
    """[AUSFÜLLEN] im Text (nicht in Tags und Attributen) als <mark> auszeichnen."""
    marke = f'<mark class="platzhalter">{PLATZHALTER}</mark>'
    teile_ = re.split(r"(<[^>]*>)", text)
    return "".join(t if t.startswith("<") else t.replace(PLATZHALTER, marke) for t in teile_)


def _rendern(text, werte, platzhalter=None):
    text = _ohne_leere_zeilen(text, werte)
    if not text.strip():
        return ""
    return _platzhalter_markieren(_einsetzen(mini_md.render(text, platzhalter, umbrueche=True), werte))


def _ids(titel_liste):
    gesehen, aus = {}, []
    for t in titel_liste:
        basis = re.sub(r"[^a-z0-9-]", "", artefakt_daten.abschnitt_id(t)) or "abschnitt"
        n = gesehen.get(basis, 0)
        gesehen[basis] = n + 1
        aus.append(basis if n == 0 else f"{basis}-{n + 1}")
    return aus


def pruefe_neuer_name(name, reserviert=()):
    """Name (und Adresse /de/<name>/) einer neuen freien Seite."""
    if not isinstance(name, str) or not SLUG.match(name) or name in RESERVIERT or name in reserviert:
        raise Datenfehler("Seitenname: 3 bis 50 Zeichen a–z, 0–9, Bindestrich, mit Buchstaben beginnend (nicht reserviert)")
    return name


def pruefe_seite(name, daten, reserviert=()):
    """daten: {kopf: {...}, text: str} -> geprüfte Kopie. Wirft Datenfehler / mini_md.UnsicheresHTML."""
    fest = ist_fest(name)
    if not fest:
        pruefe_neuer_name(name, reserviert)
    if not isinstance(daten, dict) or set(daten) - {"kopf", "text"}:
        raise Datenfehler("Seite: Felder kopf und text erwartet")
    kopf = pruefe_kopf(daten.get("kopf", {}), fest)
    text = artefakt_daten._text(daten.get("text", ""), "Text", TEXT_MAX)
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n") + "\n"
    if not text.strip():
        raise Datenfehler("Text: darf nicht leer sein")
    _variablen_in(text)
    info = FEST.get(name, {})
    erlaubt = list(info.get("platzhalter", ()))
    gefunden = mini_md.platzhalter_in(text)
    if len(set(gefunden)) != len(gefunden) or set(gefunden) - set(erlaubt):
        raise Datenfehler("Platzhalter [[…]] nur " + (", ".join(f"[[{p}]]" for p in erlaubt) + " (je einmal)"
                                                      if erlaubt else "auf der Lizenzseite möglich"))
    # Probelauf: wirft bei unerlaubtem HTML oder Links
    probe = {v: "x" for v in rechtliches.VARIABLEN}
    einleitung, abschnitte = teile(text)
    ph = {p: "" for p in erlaubt}
    _rendern(einleitung, probe, ph)
    for _, t in abschnitte:
        _rendern(t, probe, ph)
    aus = {"kopf": kopf, "text": text}
    return aus


def kontext(name, seite, recht, platzhalter_html=None):
    """Geprüfte Seite + Angaben aus rechtliches.lade() -> Kontext für die Vorlage (Variable seite).
    platzhalter_html: {name: HTML} für [[name]]-Bausteine."""
    info = FEST.get(name, {})
    werte = rechtliches.variablen(recht)
    einleitung, abschnitte = teile(seite["text"])
    ph = platzhalter_html or {}
    ids = _ids([t for t, _ in abschnitte])
    fertig = []
    for (titel, t), i in zip(abschnitte, ids):
        h = _rendern(t, werte, ph)
        if h:
            fertig.append({"id": i, "titel": titel, "html": h})
    kopf = seite["kopf"]
    geruest = ""
    if info.get("geruest"):
        leer = [v for v in info["pflicht"] if not werte.get(v)]
        if info["felder"] == "impressum":
            leer = [v for v in ("name", "anschrift", "email") if not werte.get(v)]
        if leer or PLATZHALTER in seite["text"]:
            geruest = _GERUEST[name]
    return {"titel": kopf["titel"], "tab": kopf.get("tab") or kopf["titel"], "beschreibung": kopf.get("beschreibung", ""),
            "pfad": kopf.get("pfad", ""), "einleitung": _rendern(einleitung, werte, ph), "abschnitte": fertig,
            "geruest": geruest}


# ---------- Dateien ----------

def ordner(wurzel):
    return Path(wurzel) / ORDNER


def datei(wurzel, name):
    return ordner(wurzel) / f"{name}.md"


def freie_namen(wurzel):
    """Namen der freien Seiten (Dateien inhalt/seiten/<slug>.md, keine Symlinks), sortiert."""
    o = ordner(wurzel)
    if not o.is_dir():
        return []
    return sorted(p.stem for p in o.glob("*.md")
                  if p.is_file() and not p.is_symlink() and SLUG.match(p.stem) and p.stem not in RESERVIERT)


def reservierte(wurzel):
    """Adressen, die schon von Modulen belegt sind (de/<modul>/)."""
    try:
        module = json.loads((Path(wurzel) / "inhalt/module.json").read_text(encoding="utf-8"))["module"]
        return {m["id"] for m in module}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def lade_seite(wurzel, name, reserviert=None):
    p = datei(wurzel, name)
    if not p.is_file() or p.is_symlink():
        raise Datenfehler(f"Seite {name}: Datei fehlt")
    kopf, text = zerlege(p.read_text(encoding="utf-8"))
    return pruefe_seite(name, {"kopf": kopf, "text": text}, reservierte(wurzel) if reserviert is None else reserviert)


def lade_alle(wurzel):
    """{name: geprüfte Seite} für feste und freie Seiten; Reihenfolge: feste, dann freie."""
    res = reservierte(wurzel)
    return {n: lade_seite(wurzel, n, res) for n in list(FEST) + freie_namen(wurzel)}


def dateitext(seite):
    return zusammen(seite["kopf"], seite["text"])


# ---------- Allgemeines: Fuß und Entwurfs-Hinweis ----------

FUSS_TEXT_MAX = 500
FUSS_LINKS_MAX = 10
STANDARD_ALLGEMEIN = {
    "fuss_text": "Sinelo ist kein Angebot der TU Braunschweig und steht in keiner Verbindung zu ihr. Modulbezüge dienen "
                 "nur der Orientierung. Alle Inhalte sind selbst erstellt.",
    "fuss_links": [{"text": "Impressum", "url": "/de/impressum/"}, {"text": "Datenschutz", "url": "/de/datenschutz/"},
                   {"text": "Lizenzen", "url": "/de/lizenzen/"}],
    "entwurf_hinweis": "Version {version}, noch nicht im Council geprüft. Die Nachrechnung der Zahlen ist lokal bestanden, "
                       "Gutachter und Freigabe stehen aus.",
}


def pruefe_allgemein(daten):
    if not isinstance(daten, dict) or set(daten) - set(STANDARD_ALLGEMEIN):
        raise Datenfehler("Allgemeines: Felder fuss_text, fuss_links und entwurf_hinweis erwartet")
    text = _kopf_feld(daten.get("fuss_text", ""), "Fußtext", FUSS_TEXT_MAX)
    hinweis = _kopf_feld(daten.get("entwurf_hinweis", ""), "Entwurfs-Hinweis", FUSS_TEXT_MAX)
    if re.sub(r"\{version\}", "", hinweis).count("{") or "}" in re.sub(r"\{version\}", "", hinweis):
        raise Datenfehler("Entwurfs-Hinweis: nur die Variable {version} ist möglich")
    links = daten.get("fuss_links", [])
    if not isinstance(links, list) or len(links) > FUSS_LINKS_MAX:
        raise Datenfehler(f"Fußlinks: höchstens {FUSS_LINKS_MAX}")
    aus = []
    for l in links:
        if not isinstance(l, dict) or set(l) - {"text", "url"}:
            raise Datenfehler("Fußlink: text und url erwartet")
        t = _kopf_feld(l.get("text", ""), "Link-Text", 40)
        url = _kopf_feld(l.get("url", ""), "Link-Adresse", 200)
        if not t or not url:
            raise Datenfehler("Fußlink braucht Text und Adresse")
        if not mini_md.link_erlaubt(url) or "{" in url:
            raise Datenfehler("Link-Adresse nicht erlaubt (nur http(s), mailto, relativ oder Anker)")
        aus.append({"text": t, "url": url})
    return {"fuss_text": text, "fuss_links": aus, "entwurf_hinweis": hinweis}


def lade_allgemein(wurzel):
    p = ordner(wurzel) / "allgemein.json"
    if not p.is_file() or p.is_symlink():
        return pruefe_allgemein(STANDARD_ALLGEMEIN)
    return pruefe_allgemein(json.loads(p.read_text(encoding="utf-8")))


def allgemein_text(daten):
    return json.dumps(daten, ensure_ascii=False, indent=2) + "\n"


def lade_fuss(wurzel, alle=None, allgemein=None):
    """Fuß für die Vorlage: {text, links}; links = eigene Links plus freie Seiten mit fussmenue."""
    a = allgemein if allgemein is not None else lade_allgemein(wurzel)
    if alle is None:
        alle = {n: lade_seite(wurzel, n) for n in freie_namen(wurzel)}
    links = list(a["fuss_links"])
    for n, s in alle.items():
        if not ist_fest(n) and s["kopf"].get("fussmenue") == "ja":
            links.append({"text": s["kopf"]["titel"], "url": f"/de/{n}/"})
    return {"text": a["fuss_text"], "links": links}


def warnungen(allgemein, alle):
    """Dezente Hinweise für den Editor (blockieren nie): rechtlich Übliches, das fehlt."""
    w = []
    urls = [l["url"].rstrip("/") for l in lade_fuss("", alle, allgemein)["links"]]
    if "/de/impressum" not in urls:
        w.append("Impressum-Link im Fuß entfernt – rechtlich nötig?")
    if "/de/datenschutz" not in urls:
        w.append("Datenschutz-Link im Fuß entfernt – rechtlich nötig?")
    if "TU Braunschweig" not in allgemein["fuss_text"]:
        w.append("Hinweis zur TU Braunschweig im Fuß entfernt – rechtlich nötig?")
    if not allgemein["entwurf_hinweis"]:
        w.append("Entwurfs-Kennzeichnung der Artefakte entfernt – Inhalte sind noch nicht freigegeben")
    for n, label, vs in (("impressum", "Impressum", ("name", "anschrift", "email")),
                         ("datenschutz", "Datenschutz", ("verantwortlicher", "kontakt"))):
        s = alle.get(n)
        if s:
            fehlt = [v for v in vs if "{{" + v + "}}" not in re.sub(r"\{\{\s*(\w+)\s*\}\}", r"{{\1}}", s["text"])]
            if fehlt:
                w.append(f"{label}: " + ", ".join("{{" + v + "}}" for v in fehlt) + " fehlt im Text – rechtlich nötig?")
    return w
