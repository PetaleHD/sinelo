import json
import re
import shutil
import subprocess
import sys

import mini_md
from conftest import WURZEL

THEMA = "de/regelungstechnik/pt1-sprungantwort/index.html"


def test_seiten_vorhanden(dist):
    for pfad in ("index.html", "de/index.html", "de/module/index.html", THEMA, "de/impressum/index.html",
                 "de/datenschutz/index.html", "de/lizenzen/index.html", "en/index.html",
                 "manifest.webmanifest", "sw.js", "static/css/tokens.css", "static/css/fonts.css",
                 "static/vendor/katex/katex.min.js", "static/img/sinelo-logo.svg", "static/img/sinelo-logo-gruen.svg",
                 "static/img/sinelo-symbol.svg", "static/img/sinelo-symbol-192.png", "static/img/sinelo-symbol-512.png"):
        assert (dist / pfad).is_file(), pfad


def test_thema_hat_alle_bausteine(dist):
    html = (dist / THEMA).read_text(encoding="utf-8")
    for tag in ("lp-formel", "lp-plot", "lp-schritt", "lp-regler", "lp-eingabe", "lp-kurzfrage"):
        assert f"<{tag}" in html, tag
    assert html.count("<lp-kurzfrage") == 5
    for reiter in ("verstehen", "ausprobieren", "ueben", "kurzfragen"):
        assert f'id="{reiter}"' in html and f'href="#{reiter}"' in html


def test_csp_tauglich_keine_inline_skripte_und_stile(dist):
    for seite in dist.rglob("*.html"):
        html = seite.read_text(encoding="utf-8")
        assert "Content-Security-Policy" in html, seite
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html), f"Inline-Skript in {seite}"
        assert "<style" not in html, seite
        assert not re.search(r'\sstyle="', html), seite
        assert not re.search(r'\son[a-z]+="', html), seite
    for js in (dist / "static/js").glob("*.js"):
        text = js.read_text(encoding="utf-8")
        assert not re.search(r"\beval\s*\(|new Function\(", text), js.name


def test_keine_fremdserver_in_seiten_und_stilen(dist):
    for datei in list(dist.rglob("*.html")) + list(dist.rglob("*.css")) + [dist / "manifest.webmanifest"]:
        text = datei.read_text(encoding="utf-8")
        treffer = re.findall(r'(?:src|href)="(https?://[^"]+)"|url\((https?://[^)]+)\)', text)
        assert not treffer, f"Fremdserver in {datei}: {treffer}"


def test_katex_css_nur_woff2(dist):
    css = (dist / "static/vendor/katex/katex.min.css").read_text(encoding="utf-8")
    assert ".woff)" not in css and ".ttf)" not in css and ".woff2)" in css
    assert (dist / "static/vendor/katex/fonts/KaTeX_Main-Regular.woff2").is_file()


def test_fonts_css_verweist_auf_vorhandene_dateien(dist):
    css = (dist / "static/css/fonts.css").read_text(encoding="utf-8")
    dateien = re.findall(r"url\((/static/fonts/[^)]+)\)", css)
    assert len(dateien) == 12
    for d in dateien:
        assert (dist / d.lstrip("/")).is_file(), d


def test_alle_internen_links_und_skripte_existieren(dist):
    for seite in dist.rglob("*.html"):
        html = seite.read_text(encoding="utf-8")
        for ziel in re.findall(r'(?:src|href)="(/[^"#]*)', html):
            pfad = dist / ziel.lstrip("/")
            if ziel.endswith("/"):
                pfad = pfad / "index.html"
            assert pfad.is_file(), f"{seite.name}: {ziel} fehlt"


def test_alt_texte(dist):
    for seite in dist.rglob("*.html"):
        for img in re.findall(r"<img\b[^>]*>", seite.read_text(encoding="utf-8")):
            assert 'alt="' in img, img


def test_manifest_und_service_worker(dist):
    m = json.loads((dist / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert m["start_url"] == "/de/" and m["display"] == "standalone" and m["icons"]
    sw = (dist / "sw.js").read_text(encoding="utf-8")
    assert "__VERSION__" not in sw and "__URLS__" not in sw
    assert '"/de/regelungstechnik/pt1-sprungantwort/"' in sw
    assert '"/static/js/lp-plot.js"' in sw


def test_service_worker_hat_offline_auswahl(dist):
    js = (dist / "static/js/sw-start.js").read_text(encoding="utf-8")
    assert "'offline'" in js
    assert "SineloSpeicher" in js
    assert "getRegistrations" in js


def test_jede_seite_hat_eine_offline_auswahl(dist):
    for seite in dist.rglob("*.html"):
        html = seite.read_text(encoding="utf-8")
        for attribut in ("data-offline", "data-offline-knopf"):
            assert len(re.findall(rf"\s{attribut}(?=[\s=>])", html)) == 1, (seite, attribut)


def test_logo_svgs_gueltig_ohne_text_und_symbol_quadratisch(dist):
    import xml.etree.ElementTree as ET
    brand = json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))["color"]["tokens"]
    brand = next(x["value"] for x in brand if x["name"] == "brand")
    for name, vb in (("sinelo-logo", "0 0 2172 724"), ("sinelo-logo-gruen", "0 0 1536 1024"), ("sinelo-symbol", "0 0 512 512")):
        text = (dist / f"static/img/{name}.svg").read_text(encoding="utf-8")
        wurzel = ET.fromstring(text)
        assert wurzel.get("viewBox") == vb, name
        assert "<text" not in text and "<script" not in text and "style=" not in text, name
        assert brand in text, name
    vorlagen = (dist / "static/img/sinelo-symbol.svg").read_text(encoding="utf-8")
    assert vorlagen.count("<rect") == 2


def test_header_favicon_und_manifest_nutzen_svg(dist):
    html = (dist / "de/index.html").read_text(encoding="utf-8")
    assert 'src="/static/img/sinelo-logo.svg"' in html
    assert 'href="/static/img/sinelo-symbol.svg"' in html
    m = json.loads((dist / "manifest.webmanifest").read_text(encoding="utf-8"))
    quellen = {i["src"] for i in m["icons"]}
    assert "/static/img/sinelo-symbol.svg" in quellen and "/static/img/sinelo-symbol-512.png" in quellen
    for i in m["icons"]:
        assert (dist / i["src"].lstrip("/")).is_file()


def test_impressum_und_datenschutz_passen_zu_den_daten(dist):
    """Nur Konsistenz (Inhalt pflegt Luis im Editor): Gerüst-Hinweis genau dann, wenn eine Pflichtangabe leer ist
    oder im Text noch [AUSFÜLLEN] steht; leere optionale Angaben lassen ihre Zeile weg."""
    import rechtliches
    import seiten
    from conftest import WURZEL
    daten = rechtliches.lade(WURZEL)
    leer = [k for k in ("name", "anschrift", "email") if not daten["impressum"].get(k, "").strip()]
    text = seiten.lade_seite(WURZEL, "impressum")["text"]
    imp = (dist / "de/impressum/index.html").read_text(encoding="utf-8")
    assert ("Gerüst" in imp) == bool(leer or "[AUSFÜLLEN]" in text)
    for feld, marke in (("telefon", "Telefon:"), ("ust_hinweis", "Umsatzsteuer-Identifikationsnummer")):
        if "{{" + feld + "}}" in text and not daten["impressum"].get(feld, "").strip():
            assert marke not in imp
    assert "<h1>" in (dist / "de/datenschutz/index.html").read_text(encoding="utf-8")


def test_fuss_kommt_aus_den_daten(dist):
    import seiten
    from conftest import WURZEL
    fuss = seiten.lade_fuss(WURZEL)
    html = (dist / "de/index.html").read_text(encoding="utf-8")
    teil = html[html.index("<footer"):]
    for l in fuss["links"]:
        assert f'<a href="{l["url"]}">' in teil
    assert (fuss["text"] in teil) if fuss["text"] else "<p>" not in teil


def test_keine_originallogos_oder_tu_dateien(dist):
    """Plausibilitätsprüfung: kein TU-Logo, keine Dateien aus dem Quellordner."""
    assert not list(dist.rglob("*tu-*"))
    assert not (dist / "static/img/sinelo-logo-transparent.png").exists()  # nur die verkleinerte Kopie


def test_minimarkdown():
    h = mini_md.render("Text mit *kursiv* und $x_1$\n\n$$a = b$$\n\n- eins\n- zwei\n\n<div>roh</div>")
    assert "<em>kursiv</em>" in h
    assert "<lp-formel>x_1</lp-formel>" in h
    assert "<lp-formel anzeige>a = b</lp-formel>" in h
    assert "<ul><li>eins</li><li>zwei</li></ul>" in h
    assert "<div>roh</div>" in h


ARTEFAKTE = sorted((WURZEL / "artefakte").glob("*/*/artefakt.json"))


def test_artefakt_pruefung_laeuft_gruen():
    assert len(ARTEFAKTE) >= 6
    for a in ARTEFAKTE:
        p = a.parent / "pruefung.py"
        r = subprocess.run([sys.executable, "-I", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, p.parent.name + "\n" + r.stdout + r.stderr
        assert "Alle Prüfungen bestanden" in r.stdout, p.parent.name


def test_artefakt_format_vollstaendig():
    for a in ARTEFAKTE:
        ordner = a.parent
        for datei in ("artefakt.json", "inhalt.de.md", "aufgaben.json", "kurzfragen.json", "pruefung.py"):
            assert (ordner / datei).is_file(), f"{ordner.name}/{datei}"
        meta = json.loads(a.read_text(encoding="utf-8"))
        for feld in ("id", "modul", "thema", "lernziele", "sprachen", "version", "council"):
            assert feld in meta, f"{ordner.name}: {feld}"
        assert meta["council"]["status"] != "freigegeben"
        assert (ordner.parent.name, ordner.name) == (meta["modul"], meta["thema"])


GET_THEMEN = ("grundlagen", "gleichstromnetzwerke", "elektrostatik", "stroemungsfeld", "spannungsteiler")


def test_get_seiten_mit_landkarte_und_entwurfskennzeichnung(dist):
    import seiten
    from conftest import WURZEL
    for thema in GET_THEMEN:
        html = (dist / f"de/get/{thema}/index.html").read_text(encoding="utf-8")
        if seiten.lade_allgemein(WURZEL)["entwurf_hinweis"]:      # Text pflegt Luis im Editor, Kennzeichnung ist änderbar
            assert "Entwurf" in html, thema
        assert 'class="modul modulkarte"' in html, thema
        for andere in GET_THEMEN:                       # Landkarte verlinkt alle anderen Seiten des Moduls
            if andere != thema:
                assert f'href="/de/get/{andere}/"' in html, (thema, andere)
        assert "(diese Seite)" in html
        assert "<lp-formel" in html, thema
        assert '<script defer src="/static/js/get-bausteine.js"></script>' in html, thema
        assert f'src="/artefakte/get/{thema}/widget.js"' in html, thema
        assert "TU" not in re.sub(r"kein Angebot der TU Braunschweig.*?\.", "", html, flags=re.S).replace("TUV", ""), thema


def test_get_modul_steht_vor_regelungstechnik(dist):
    html = (dist / "de/module/index.html").read_text(encoding="utf-8")
    assert html.index('id="modul-get"') < html.index('id="modul-regelungstechnik"')
    for thema in GET_THEMEN:
        assert f'href="/de/get/{thema}/"' in html


def test_get_artefakte_originalitaet_ungeprueft():
    """Die GET-Seiten sind 1:1-Übernahmen der Lernvorlagen: bis zur Originalitätsprüfung bleiben sie Entwurf."""
    for a in ARTEFAKTE:
        if a.parent.parent.name != "get":
            continue
        meta = json.loads(a.read_text(encoding="utf-8"))
        assert meta["originalitaet"] == "ungeprüft", a.parent.name
        assert meta["council"]["status"] == "nicht geprueft"
        assert "1:1" in meta["originalitaet_notiz"] and meta["skripte"] == ["get-bausteine"], a.parent.name


def test_get_seiten_ohne_fremdserver_und_inline_stil(dist):
    for thema in GET_THEMEN:
        html = (dist / f"de/get/{thema}/index.html").read_text(encoding="utf-8")
        assert "cdn.jsdelivr" not in html and "fonts.googleapis" not in html and "mathjax" not in html.lower(), thema
        assert " style=" not in html, thema
        js = (dist / f"artefakte/get/{thema}/widget.js").read_text(encoding="utf-8")
        assert "eval(" not in js and "new Function" not in js and "http" not in js, thema


def test_js_klammern_ausgeglichen():
    """Grobe Syntaxprüfung ohne JS-Engine: Klammern je Datei ausgeglichen (Strings und Kommentare entfernt)."""
    dateien = list((WURZEL / "static/js").glob("*.js")) + list((WURZEL / "artefakte").glob("*/*/widget.js"))
    dateien += list((WURZEL / "editor/static").glob("*.js"))
    node = shutil.which("node")
    for d in dateien:
        t = d.read_text(encoding="utf-8")
        if "`" in t:
            # Vorlagen-Zeichenketten (Schaltbilder der GET-Seiten): die grobe Zählung versteht sie nicht, echte Prüfung mit Node
            if node:
                r = subprocess.run([node, "--check", str(d)], capture_output=True, text=True, timeout=60)
                assert r.returncode == 0, f"{d.parent.name}/{d.name}: {r.stderr[:300]}"
            continue
        t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
        t = re.sub(r"//[^\n]*", "", t)
        t = re.sub(r"'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"", "''", t)
        t = re.sub(r"/(?![/*])(?:\\.|\[[^\]\n]*\]|[^/\\\n])+/[gimsuy]*(?=[.,;)\s])", "0", t)
        for auf, zu in ("()", "{}", "[]"):
            assert t.count(auf) == t.count(zu), f"{d.name}: {auf}{zu} nicht ausgeglichen"
