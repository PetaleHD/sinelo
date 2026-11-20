#!/usr/bin/env python3
"""Baut die statische Seite Sinelo nach dist/.

Aufruf: python3 build.py [--ziel dist]
Eingaben: templates/, static/, inhalt/, artefakte/, tokens.json, vendor/ (lokal gehostete Schriften und KaTeX).
Alles wird von der eigenen Domain ausgeliefert, es gibt keine Fremdserver zur Laufzeit.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

import artefakt_daten
import rechtliches
import seiten
from tools import tokens_css

WURZEL = Path(__file__).resolve().parent
VERSIONEN = {"katex": "0.16.11", "nunito": "5.3.0", "scp": "5.3.1"}

# Content-Security-Policy: keine Inline-Skripte, kein eval, keine Fremdserver.
# frame-ancestors lässt sich nicht per <meta> setzen, steht deshalb in dist/_headers.
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
       "connect-src 'self'; manifest-src 'self'; worker-src 'self'; object-src 'none'; base-uri 'none'; "
       "form-action 'none'")

# Unicode-Bereiche der Schriftteilmengen (wie bei @fontsource)
BEREICHE = {
    "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
             "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
    "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,"
                 "U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF",
}
SCHRIFTEN = [  # (Familie, Dateipräfix, Gewicht, Stil)
    ("Nunito Sans", "nunito-sans", 400, "normal"),
    ("Nunito Sans", "nunito-sans", 400, "italic"),
    ("Nunito Sans", "nunito-sans", 600, "normal"),
    ("Nunito Sans", "nunito-sans", 700, "normal"),
    ("Source Code Pro", "source-code-pro", 400, "normal"),
    ("Source Code Pro", "source-code-pro", 600, "normal"),
]


def fonts_css():
    """@font-face-Regeln für die selbst gehosteten Schriften."""
    teile = ["/* Automatisch erzeugt von build.py. Schriften liegen unter /static/fonts/. */"]
    for familie, prefix, gewicht, stil in SCHRIFTEN:
        for teil, bereich in BEREICHE.items():
            datei = f"{prefix}-{teil}-{gewicht}-{'normal' if stil == 'normal' else 'italic'}.woff2"
            teile.append(
                f'@font-face {{ font-family: "{familie}"; font-style: {stil}; font-weight: {gewicht}; '
                f'font-display: swap; src: url(/static/fonts/{datei}) format("woff2"); unicode-range: {bereich}; }}'
            )
    return "\n".join(teile) + "\n"


def katex_css(roh):
    """Nur WOFF2 behalten (alle aktuellen Browser können es), Pfade auf /static/vendor/katex/ lassen."""
    return re.sub(r',url\(fonts/[^)]+\.(?:woff|ttf)\) format\("[^"]+"\)', "", roh)


def schreibe(pfad, inhalt):
    pfad.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(inhalt, bytes):
        pfad.write_bytes(inhalt)
    else:
        pfad.write_text(inhalt, encoding="utf-8")


def kopiere(quelle, ziel):
    ziel.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(quelle, ziel)


def lade_artefakte(wurzel=WURZEL):
    artefakte = []
    for pfad in sorted((wurzel / "artefakte").glob("*/*/artefakt.json")):
        meta = json.loads(pfad.read_text(encoding="utf-8"))
        meta["_ordner"] = pfad.parent
        artefakte.append(meta)
    return artefakte


abschnitt_id = artefakt_daten.abschnitt_id
BILD_ENDUNGEN = (".png", ".jpg", ".webp", ".svg")


def lade_module(wurzel=WURZEL):
    return json.loads((wurzel / "inhalt/module.json").read_text(encoding="utf-8"))["module"]


def umgebung():
    return Environment(loader=FileSystemLoader(WURZEL / "templates"), autoescape=select_autoescape(["html"]),
                       undefined=StrictUndefined)


def basisdaten(module, allgemein=None, fuss=None, wurzel=WURZEL):
    """allgemein/fuss: geprüfte Daten aus seiten.py statt der gespeicherten (Vorschau im Editor)."""
    if allgemein is None:
        allgemein = seiten.lade_allgemein(wurzel)
    if fuss is None:
        fuss = seiten.lade_fuss(wurzel, allgemein=allgemein)
    tokens = json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))
    farben = {t["name"]: t["value"] for t in tokens["color"]["tokens"]}
    return {"csp": CSP, "farben": farben, "versionen": VERSIONEN, "module": module, "lang": "de",
            "nav": "", "seitenleiste": True, "mit_formeln": False, "thema_id": "", "thema_titel": "",
            "url_de": "/de/", "url_en": "/en/", "fuss": fuss, "entwurf_hinweis": allgemein["entwurf_hinweis"],
            "beschreibung": "Sinelo: ruhige Lernplattform für Elektrotechnik-Grundlagen."}


def thema_seite(env, basis, a, module, teile=None, csp=None):
    """HTML einer Themenseite. a: artefakt.json (mit _ordner); teile: optional inhalt/aufgaben/kurzfragen
    statt der Dateien (Vorschau im Editor); csp: optional abweichende CSP (Vorschau)."""
    d = artefakt_daten.lade(a["_ordner"]) if teile is None else teile
    abs_ = artefakt_daten.abschnitte_html(d["inhalt"], d["aufgaben"], d["kurzfragen"])
    url = f"/de/{a['modul']}/{a['thema']}/"
    widget_url = (f"/artefakte/{a['modul']}/{a['thema']}/widget.js"
                  if (a["_ordner"] / "widget.js").is_file() else "")
    daten = dict(basis)
    daten.update(titel=a["titel"]["de"], mit_formeln=True,
                 thema_id=a["id"], thema_slug=a["thema"], thema_titel=a["titel"]["de"], url_de=url, nav="module",
                 pfad=a["pfad"], lernziele=a["lernziele"]["de"], modulbezug=a["modulbezug"]["de"],
                 version=a["version"], abschnitte=abs_, widget_url=widget_url, skripte=a.get("skripte", []),
                 status=a.get("council", {}).get("status", "nicht geprueft"),
                 modul=next(m for m in module if m["id"] == a["modul"]),
                 beschreibung=a["kurzbeschreibung"]["de"])
    if csp:
        daten["csp"] = csp
    return env.get_template("thema.html").render(**daten)


def seite_rendern(env, basis, name, seite, recht, csp=None):
    """HTML einer festen oder freien Seite. seite: geprüfte Seite (seiten.pruefe_seite), recht: rechtliches.lade();
    Vorschau im Editor übergibt ungespeicherte Daten; csp: optional abweichende CSP (Vorschau)."""
    info = seiten.FEST.get(name, {})
    ph = {}
    if "liste" in info.get("platzhalter", ()):
        ph["liste"] = env.get_template("_lizenzliste.html").render(versionen=VERSIONEN).strip()
    k = seiten.kontext(name, seite, recht, ph)
    d = dict(basis)
    d.update(titel=k["tab"], seite=k, seitenleiste=info.get("seitenleiste", False), lang=info.get("lang", "de"),
             nav=info.get("nav", ""), url_de=info.get("url", f"/de/{name}/"))
    if info.get("lang") == "en":
        d.update(url_en=info["url"], url_de="/de/")
    if k["beschreibung"]:
        d["beschreibung"] = k["beschreibung"]
    if csp:
        d["csp"] = csp
    return env.get_template(info.get("vorlage", "seite.html")).render(**d)


def module_mit_aufwand(module, artefakte):
    """Ergänzt in der Modulliste den Aufwand der verfügbaren Themen; prüft, dass es die Artefakte gibt."""
    verfuegbar = {(a["modul"], a["thema"]): a for a in artefakte}
    for m in module:
        for t in m["themen"]:
            a = verfuegbar.get((m["id"], t["id"]))
            if t["status"] == "verfuegbar":
                assert a, f"Thema {m['id']}/{t['id']} ist als verfügbar markiert, aber ohne Artefakt"
                t["aufwand_min"] = a["aufwand_min"]
    return module


def baue(ziel):
    if ziel.exists():
        # nur das erzeugte Ausgabeverzeichnis leeren, nie etwas außerhalb davon
        assert ziel.resolve().parent == WURZEL, "Ausgabeordner muss direkt im Projekt liegen"
        shutil.rmtree(ziel)
    ziel.mkdir(parents=True)

    module = lade_module()
    alle_seiten = seiten.lade_alle(WURZEL)
    basis = basisdaten(module, fuss=seiten.lade_fuss(WURZEL, alle_seiten))
    farben = basis["farben"]
    tokens = json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))

    # --- Stil, Schriften, KaTeX, Skripte, Bilder ---
    schreibe(ziel / "static/css/tokens.css", tokens_css.erzeuge(tokens))
    schreibe(ziel / "static/css/fonts.css", fonts_css())
    kopiere(WURZEL / "static/css/site.css", ziel / "static/css/site.css")
    for f in (WURZEL / "vendor/fonts").glob("*.woff2"):
        kopiere(f, ziel / "static/fonts" / f.name)
    kat = WURZEL / "vendor/katex"
    schreibe(ziel / "static/vendor/katex/katex.min.css", katex_css((kat / "katex.min.css").read_text(encoding="utf-8")))
    kopiere(kat / "katex.min.js", ziel / "static/vendor/katex/katex.min.js")
    for f in (kat / "fonts").glob("*.woff2"):
        kopiere(f, ziel / "static/vendor/katex/fonts" / f.name)
    kopiere(kat / "LICENSE", ziel / "static/licenses/KaTeX-LICENSE.txt")
    kopiere(WURZEL / "vendor/fonts/LICENSE-nunito-sans", ziel / "static/licenses/NunitoSans-OFL.txt")
    kopiere(WURZEL / "vendor/fonts/LICENSE-source-code-pro", ziel / "static/licenses/SourceCodePro-OFL.txt")
    for f in (WURZEL / "static/js").glob("*.js"):
        kopiere(f, ziel / "static/js" / f.name)
    for f in sorted((WURZEL / "static/img").iterdir()):
        if f.suffix in (".png", ".svg"):
            kopiere(f, ziel / "static/img" / f.name)
    # hochgeladene Bilder aus dem Editor (nur geprüfte Formate, flach im Ordner)
    uploads = WURZEL / "static/img/uploads"
    if uploads.is_dir():
        for f in sorted(uploads.iterdir()):
            if f.is_file() and f.suffix in BILD_ENDUNGEN:
                kopiere(f, ziel / "static/img/uploads" / f.name)

    # --- Inhalte laden ---
    artefakte = lade_artefakte()
    module_mit_aufwand(module, artefakte)

    env = umgebung()

    recht = rechtliches.lade(WURZEL)
    for name, sd in alle_seiten.items():
        ausgabe = seiten.FEST[name]["ausgabe"] if name in seiten.FEST else f"de/{name}/index.html"
        schreibe(ziel / ausgabe, seite_rendern(env, basis, name, sd, recht))

    for a in artefakte:
        url = f"de/{a['modul']}/{a['thema']}/index.html"
        if (a["_ordner"] / "widget.js").is_file():
            kopiere(a["_ordner"] / "widget.js", ziel / f"artefakte/{a['modul']}/{a['thema']}/widget.js")
        schreibe(ziel / url, thema_seite(env, basis, a, module))

    schreibe(ziel / "index.html",
             '<!doctype html><html lang="de"><head><meta charset="utf-8">'
             f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
             '<meta http-equiv="refresh" content="0; url=/de/"><title>Sinelo</title></head>'
             '<body><p><a href="/de/">Weiter zu Sinelo</a></p></body></html>')

    # --- PWA: Manifest, Service Worker; Header-Vorlage für das Hosting ---
    manifest = {
        "name": "Sinelo", "short_name": "Sinelo", "lang": "de", "start_url": "/de/", "scope": "/",
        "display": "standalone", "background_color": farben["page"], "theme_color": farben["brand"],
        "description": "Ruhige Lernplattform für Elektrotechnik-Grundlagen",
        "icons": [
            {"src": "/static/img/sinelo-symbol-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/static/img/sinelo-symbol-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
            {"src": "/static/img/sinelo-symbol.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
        ],
    }
    schreibe(ziel / "manifest.webmanifest", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    schreibe(ziel / "_headers",
             "/*\n  Content-Security-Policy: " + CSP + "; frame-ancestors 'none'\n"
             "  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n"
             "  Permissions-Policy: camera=(), microphone=(), geolocation=()\n")

    dateien = sorted(p for p in ziel.rglob("*") if p.is_file() and p.name != "_headers")
    pruef = hashlib.sha256()
    for p in dateien:
        pruef.update(str(p.relative_to(ziel)).encode())
        pruef.update(p.read_bytes())
    version = pruef.hexdigest()[:12]
    urls = ["/"] + [("/" + str(p.relative_to(ziel))).replace("/index.html", "/") for p in dateien]
    sw = (WURZEL / "static/sw.template.js").read_text(encoding="utf-8")
    sw = sw.replace("__VERSION__", version).replace("__URLS__", json.dumps(sorted(set(urls)), indent=2))
    schreibe(ziel / "sw.js", sw)
    return len(dateien) + 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ziel", default="dist")
    args = ap.parse_args()
    n = baue(WURZEL / args.ziel)
    print(f"Fertig: {n} Dateien in {args.ziel}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
