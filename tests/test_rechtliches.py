"""Impressum und Datenschutz aus Daten (inhalt/rechtliches/): Prüfung, Platzhalter, Escaping."""
import copy

import pytest

import build
import mini_md
import rechtliches
from conftest import WURZEL

PLATZ = '<mark class="platzhalter">[AUSFÜLLEN]</mark>'


def _leer():
    """Daten aus dem Repo, aber mit leeren Feldern: unabhängig davon, was Luis im Editor eingetragen hat."""
    d = rechtliches.lade(WURZEL)
    d["impressum"] = {k: "" for k in d["impressum"]}
    d["datenschutz"] = {k: (v if k == "text" else "") for k, v in d["datenschutz"].items()}
    return d


def _seite(name, daten):
    env = build.umgebung()
    module = build.lade_module()
    return build.rechtliche_seite(env, build.basisdaten(module), name, daten)


def _voll():
    d = _leer()
    d["impressum"].update(name="Erika Beispiel", anschrift="Beispielweg 1\n38100 Braunschweig", email="erika@example.org")
    return d


def test_leere_daten_geben_platzhalter_und_geruest():
    html = _seite("impressum", _leer())
    assert html.count(PLATZ) == 4 and "Gerüst" in html      # Hinweis + Name, Anschrift, E-Mail
    for weg in ("Telefon", "Umsatzsteuer", "Aufsichtsbehörde", "Verantwortlich für den Inhalt"):
        assert weg not in html
    assert "Hinweis zur TU Braunschweig" in html


def test_ausgefuellt_kein_platzhalter_und_ohne_geruest():
    d = _voll()
    d["impressum"].update(telefon="0531 123", ust_hinweis="Kleinunternehmer nach § 19 UStG",
                          aufsicht_register="Amtsgericht X\nHRB 1", verantwortlich_abweichend="Max Muster\nWeg 2")
    html = _seite("impressum", d)
    assert PLATZ not in html and "[AUSFÜLLEN]" not in html and "Gerüst" not in html
    for text in ("Erika Beispiel", "Beispielweg 1<br>38100 Braunschweig", "erika@example.org", "0531 123",
                 "Kleinunternehmer nach § 19 UStG", "Amtsgericht X<br>HRB 1", "Max Muster<br>Weg 2",
                 "Hinweis zur TU Braunschweig"):
        assert text in html, text


def test_werte_werden_escaped():
    d = _voll()
    d["impressum"]["name"] = 'Fa. "A" & Söhne'
    html = _seite("impressum", d)
    assert "Fa. &#34;A&#34; &amp; Söhne" in html or "Fa. &quot;A&quot; &amp; Söhne" in html
    # Selbst wenn ungeprüfte Daten durchkämen, escaped die Vorlage
    d["impressum"]["name"] = "<script>alert(1)</script>"
    html = _seite("impressum", d)
    assert "<script>alert" not in html and "&lt;script&gt;" in html


def test_datenschutz_fallback_auf_impressum_und_geruest():
    html = _seite("datenschutz", _leer())
    assert "Gerüst" in html and html.count(PLATZ) >= 5
    d = _voll()
    d["datenschutz"]["text"] = d["datenschutz"]["text"].replace("[AUSFÜLLEN]", "erledigt")
    html = _seite("datenschutz", d)
    assert "Gerüst" not in html and "[AUSFÜLLEN]" not in html
    assert "Erika Beispiel<br>Beispielweg 1<br>38100 Braunschweig" in html and "erika@example.org" in html
    d["datenschutz"].update(verantwortlicher="Anderer\nOrt", kontakt="datenschutz@example.org")
    html = _seite("datenschutz", d)
    assert "Anderer<br>Ort" in html and "datenschutz@example.org" in html and "Erika Beispiel" not in html


def test_platzhalter_nur_im_text_nicht_in_attributen():
    abschnitte = rechtliches.abschnitte_datenschutz("## A\n\n[x](/de/a[AUSFÜLLEN]b/) und [AUSFÜLLEN]\n")
    assert 'href="/de/a[AUSFÜLLEN]b/"' in abschnitte[0]["html"]
    assert abschnitte[0]["html"].count(PLATZ) == 1


@pytest.mark.parametrize("feld,wert", [
    ("name", "<b>X</b>"), ("name", "x" * 201), ("name", "zwei\nZeilen"), ("anschrift", "x" * 501),
    ("anschrift", "a > b"), ("email", "keine-adresse"), ("email", "a@b"), ("email", "a b@example.org"),
    ("email", 'a"@example.org'), ("telefon", "x" * 61), ("ust_hinweis", "<i>"), ("name", "a\x00b"), ("name", 5),
])
def test_impressum_lehnt_ungueltiges_ab(feld, wert):
    d = _voll()
    d["impressum"][feld] = wert
    with pytest.raises(rechtliches.Datenfehler):
        rechtliches.pruefe(d)


def test_impressum_unbekanntes_feld_und_gueltige_email():
    d = _voll()
    d["impressum"]["extra"] = "x"
    with pytest.raises(rechtliches.Datenfehler):
        rechtliches.pruefe(d)
    d = _voll()
    d["impressum"]["email"] = "  vor.name+tag@sub.example.org "
    assert rechtliches.pruefe(d)["impressum"]["email"] == "vor.name+tag@sub.example.org"


@pytest.mark.parametrize("text", [
    "Text ohne Überschrift", "", "## A\n\n<script>alert(1)</script>", "## A\n\n<iframe></iframe>",
    "## A\n\n[x](javascript:alert(1))", "## A\n\n[[aufgaben]]", "## A\n\n" + "x" * rechtliches.TEXT_MAX,
])
def test_datenschutztext_abgedichtet(text):
    d = copy.deepcopy(_voll())
    d["datenschutz"]["text"] = text
    with pytest.raises((rechtliches.Datenfehler, mini_md.UnsicheresHTML)):
        rechtliches.pruefe(d)
