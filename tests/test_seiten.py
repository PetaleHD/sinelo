"""Seiten als Daten (inhalt/seiten/): Migration gleichwertig, Variablen, Escaping, Fuß, freie Seiten.

Die Tests nutzen eigene Testdaten und den eingefrorenen Standardtext in tests/golden/standard/ und hängen nicht von
dem ab, was im Editor an inhalt/seiten/ geändert wird (nur Struktur und Konsistenz der echten Dateien werden geprüft).
"""
import json
import shutil
from html.parser import HTMLParser
from pathlib import Path

import pytest

import build
import mini_md
import rechtliches
import seiten
from conftest import WURZEL

GOLD = Path(__file__).resolve().parent / "golden"
STD = GOLD / "standard"
PLATZ = '<mark class="platzhalter">[AUSFÜLLEN]</mark>'


class _Sig(HTMLParser):
    """Struktur und Text ohne Whitespace-Unterschiede: Tags mit Klasse, Links, Textknoten (ids bleiben außen vor)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.teile = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.teile.append(f"<{tag} {a.get('class', '')} {a.get('href', '')}>")

    def handle_data(self, d):
        d = " ".join(d.split())
        if d:
            self.teile.append(d)


def sig(html):
    p = _Sig()
    p.feed(html)
    return p.teile


def kern(h):
    return h[h.index("<main"):h.index("</footer>") + 9]


def std_seiten():
    return {n: seiten.pruefe_seite(n, dict(zip(("kopf", "text"), seiten.zerlege((STD / f"{n}.md").read_text(encoding="utf-8")))))
            for n in seiten.FEST}


def std_allgemein():
    return seiten.pruefe_allgemein(json.loads((STD / "allgemein.json").read_text(encoding="utf-8")))


def rendern(name, recht, seite=None, allgemein=None):
    env = build.umgebung()
    module = build.lade_module()
    build.module_mit_aufwand(module, build.lade_artefakte())
    a = allgemein or std_allgemein()
    basis = build.basisdaten(module, allgemein=a, fuss=seiten.lade_fuss(None, {}, a))
    return build.seite_rendern(env, basis, name, seite or std_seiten()[name], recht)


def _recht(art):
    imp = dict(name="Erika Beispiel", anschrift="Beispielweg 1\n38100 Braunschweig", email="erika@example.org", telefon="0531 123",
               ust_hinweis="Kleinunternehmer nach § 19 UStG", aufsicht_register="Amtsgericht X\nHRB 1",
               verantwortlich_abweichend="Max Muster\nWeg 2")
    if art == "minimal":
        imp.update(telefon="", ust_hinweis="", aufsicht_register="", verantwortlich_abweichend="")
    if art == "leer":
        imp = {k: "" for k in imp}
    return {"impressum": imp, "datenschutz": {"verantwortlicher": "", "kontakt": ""}}


# ---------- Migration: gleiche Ausgabe wie die bisherigen Vorlagen ----------

@pytest.mark.parametrize("art", ["voll", "minimal", "leer"])
@pytest.mark.parametrize("name", ["impressum", "datenschutz"])
def test_migration_rechtliche_seiten_gleich(name, art):
    neu = rendern(name, _recht(art))
    alt = (GOLD / f"{name}_{art}.html").read_text(encoding="utf-8")
    assert sig(kern(neu)) == sig(alt)


@pytest.mark.parametrize("name,golden", [("startseite", "startseite"), ("module", "module"), ("lizenzen", "lizenzen"),
                                         ("en-start", "en_start")])
def test_migration_feste_seiten_gleich(name, golden):
    neu = rendern(name, _recht("voll"))
    alt = (GOLD / f"{golden}.html").read_text(encoding="utf-8")
    assert sig(kern(neu)) == sig(alt)


def test_standardtexte_im_repo_sind_noch_die_vorbefuellten_oder_gueltig():
    """Nur Konsistenz: alle echten Dateien laden und prüfen (Inhalt pflegt Luis im Editor)."""
    alle = seiten.lade_alle(WURZEL)
    assert set(seiten.FEST) <= set(alle)
    seiten.lade_allgemein(WURZEL)


# ---------- Variablen und Escaping ----------

def _seite(text, name="impressum", **kopf):
    return seiten.pruefe_seite(name, {"kopf": {"titel": "T", **kopf}, "text": text})


def test_variablen_escaped_und_zeilen():
    r = _recht("voll")
    r["impressum"]["name"] = 'Fa. "A" & Söhne'
    html = rendern("impressum", r, _seite("## A\n\nName: {{name}}\nAdresse: {{anschrift}}\n"))
    assert 'Fa. "A" &amp; Söhne' in html
    assert "Adresse: Beispielweg 1<br>38100 Braunschweig" in html


def test_ungepruefte_werte_werden_trotzdem_escaped():
    r = _recht("voll")
    r["impressum"]["name"] = "<script>alert(1)</script>"        # käme so nie durch die Prüfung
    html = rendern("impressum", r, _seite("## A\n\n{{name}}\n"))
    assert "<script>alert" not in html and "&lt;script&gt;" in html


def test_leere_pflichtvariable_gibt_platzhalter_und_geruest():
    html = rendern("impressum", _recht("leer"), _seite("## A\n\n{{name}}\n"))
    assert PLATZ in html and "Gerüst" in html


def test_leere_optionale_variable_entfernt_zeile_und_leeren_abschnitt():
    seite = _seite("## A\n\nText\n\n## B\n\nTel: {{telefon}}\nMail: {{email}}\n\n## C\n\n{{telefon}}\n")
    html = rendern("impressum", _recht("minimal"), seite)
    assert "Tel:" not in html and "Mail: erika@example.org" in html and "<h2" in html
    assert html.count("<h2") == 2 and ">C</h2>" not in html


def test_variable_in_mailto_link():
    seite = _seite("## K\n\n[{{email}}](mailto:{{email}})\n")
    html = rendern("impressum", _recht("voll"), seite)
    assert '<a href="mailto:erika@example.org">erika@example.org</a>' in html


@pytest.mark.parametrize("text", [
    "## A\n\n{{unbekannt}}", "## {{name}}\n\nx", "## A\n\n<script>alert(1)</script>", "## A\n\n[x](javascript:alert(1))",
    "## A\n\n[x](mailto:a@b.de?subject=x)", "## A\n\n[[aufgaben]]", "## A\n\n[[liste]]", "## A\n\n" + "x" * seiten.TEXT_MAX, "",
    "## A\n\n<a href=\"//evil.example\">x</a>", "## A\n\n<img src=\"https://evil.example/x.png\" alt=\"\">",
])
def test_text_abgedichtet(text):
    with pytest.raises((seiten.Datenfehler, mini_md.UnsicheresHTML)):
        _seite(text)


def test_mailto_in_markdown_erlaubt_javascript_nicht():
    assert mini_md.link_erlaubt("mailto:a.b+c@example.org") and not mini_md.link_erlaubt("mailto:a@b.de?cc=x")
    assert not mini_md.link_erlaubt("javascript:alert(1)") and not mini_md.link_erlaubt("data:text/html,x")


@pytest.mark.parametrize("kopf", [{"titel": ""}, {"titel": "<b>x</b>"}, {"titel": "x" * 161}, {"titel": "a\nb"},
                                  {"titel": "T", "beschreibung": "x" * 301}, {"titel": "T", "fremd": "x"},
                                  {"titel": "T", "fussmenue": "vielleicht"}])
def test_kopf_abgelehnt(kopf):
    with pytest.raises(seiten.Datenfehler):
        seiten.pruefe_seite("ueber-sinelo", {"kopf": kopf, "text": "Text\n"})


def test_kopf_und_text_zerlegen_und_zusammensetzen():
    kopf, text = seiten.zerlege("---\ntitel: A: B\ntab: x\n---\nText\n")
    assert kopf == {"titel": "A: B", "tab": "x"} and text == "Text\n"
    assert seiten.zerlege(seiten.zusammen(kopf, text)) == (kopf, text)
    with pytest.raises(seiten.Datenfehler):
        seiten.zerlege("ohne Kopf\n")


# ---------- Keine festen Bestandteile: alles änderbar, nur Hinweise ----------

def test_nichts_ist_gesperrt_aber_der_editor_warnt():
    a = {"fuss_text": "", "fuss_links": [], "entwurf_hinweis": ""}
    seiten.pruefe_allgemein(a)                                   # leer ist erlaubt
    alle = {"impressum": _seite("## A\n\nnichts\n"), "datenschutz": _seite("## A\n\nnichts\n", "datenschutz")}
    w = " ".join(seiten.warnungen(a, alle))
    for teil in ("Impressum-Link", "Datenschutz-Link", "TU Braunschweig", "Entwurfs-Kennzeichnung", "{{name}}", "{{kontakt}}"):
        assert teil in w, teil
    assert seiten.warnungen(std_allgemein(), std_seiten()) == []
    html = rendern("startseite", _recht("voll"), allgemein=a)
    assert "<footer" in html and "Impressum" not in html.split("<footer")[1]


def test_lizenzliste_ist_optional():
    html = rendern("lizenzen", _recht("voll"), _seite("Nur Text.\n", "lizenzen"))
    assert "Nur Text." in html and "KaTeX" not in html
    assert "KaTeX" in rendern("lizenzen", _recht("voll"))


def test_entwurfshinweis_aus_daten():
    env, module = build.umgebung(), build.lade_module()
    a = {"fuss_text": "", "fuss_links": [], "entwurf_hinweis": "Eigener Hinweis zu {version}."}
    b = build.basisdaten(module, allgemein=a, fuss={"text": "", "links": []})
    art = build.lade_artefakte()[0]
    html = build.thema_seite(env, b, art, module)
    ohne = build.thema_seite(env, build.basisdaten(module, allgemein=dict(a, entwurf_hinweis=""), fuss={"text": "", "links": []}),
                             art, module)
    if art.get("council", {}).get("status", "nicht geprueft") == "nicht geprueft":
        assert f"Eigener Hinweis zu {art['version']}." in html and "Eigener Hinweis" not in ohne


# ---------- Fuß ----------

@pytest.mark.parametrize("daten", [
    {"fuss_text": "<b>x</b>", "fuss_links": [], "entwurf_hinweis": ""},
    {"fuss_text": "x" * 501, "fuss_links": [], "entwurf_hinweis": ""},
    {"fuss_text": "", "fuss_links": [{"text": "a", "url": "javascript:alert(1)"}], "entwurf_hinweis": ""},
    {"fuss_text": "", "fuss_links": [{"text": "a", "url": "//evil.example"}], "entwurf_hinweis": ""},
    {"fuss_text": "", "fuss_links": [{"text": "", "url": "/x/"}], "entwurf_hinweis": ""},
    {"fuss_text": "", "fuss_links": [{"text": "a", "url": "/x/"}] * 11, "entwurf_hinweis": ""},
    {"fuss_text": "", "fuss_links": [], "entwurf_hinweis": "{andere}"},
    {"fuss_text": "", "fuss_links": [], "entwurf_hinweis": "", "fremd": 1},
])
def test_allgemein_abgelehnt(daten):
    with pytest.raises(seiten.Datenfehler):
        seiten.pruefe_allgemein(daten)


def test_fuss_zeigt_links_und_freie_seiten_im_fussmenue():
    a = std_allgemein()
    frei = {"ueber-sinelo": _seite("Text\n", "ueber-sinelo", fussmenue="ja"), "still": _seite("x\n", "still")}
    fuss = seiten.lade_fuss(None, frei, a)
    assert {"text": "Über Sinelo", "url": "/de/ueber-sinelo/"} not in fuss["links"]      # Titel ist "T"
    assert {"text": "T", "url": "/de/ueber-sinelo/"} in fuss["links"] and all("still" not in l["url"] for l in fuss["links"])


# ---------- Freie Seiten ----------

@pytest.mark.parametrize("name", ["a", "Ab", "ab_c", "-ab", "ab-", "impressum", "static", "module", "x" * 51, "../x", "a b"])
def test_freie_seite_name_abgelehnt(name):
    with pytest.raises(seiten.Datenfehler):
        seiten.pruefe_neuer_name(name)
    if name not in seiten.FEST:
        with pytest.raises(seiten.Datenfehler):
            seiten.pruefe_seite(name, {"kopf": {"titel": "T"}, "text": "x\n"})


def test_freie_seite_name_nicht_wie_modul():
    with pytest.raises(seiten.Datenfehler):
        seiten.pruefe_seite("regelungstechnik", {"kopf": {"titel": "T"}, "text": "x\n"}, reserviert={"regelungstechnik"})


def test_freie_seite_wird_gebaut(tmp_path):
    ziel = WURZEL / "dist-seitentest"
    aus = WURZEL / "inhalt/seiten/ueber-testseite.md"
    assert not aus.exists()
    aus.write_text(seiten.zusammen({"titel": "Über Test", "fussmenue": "ja"}, "## Wer\n\nWir & ihr.\n"), encoding="utf-8")
    try:
        build.baue(ziel)
        html = (ziel / "de/ueber-testseite/index.html").read_text(encoding="utf-8")
        assert "<h1>Über Test</h1>" in html and "Wir &amp; ihr." in html
        assert 'href="/de/ueber-testseite/">Über Test</a>' in (ziel / "de/index.html").read_text(encoding="utf-8")
    finally:
        aus.unlink()
        shutil.rmtree(ziel, ignore_errors=True)
