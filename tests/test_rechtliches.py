"""Angaben für Impressum und Datenschutz (inhalt/rechtliches/): Prüfung und Variablen.
Die Seitentexte und ihre Ausgabe prüft test_seiten.py."""
import pytest

import rechtliches


def _voll():
    return {"impressum": {"name": "Erika Beispiel", "anschrift": "Beispielweg 1\n38100 Braunschweig", "email": "erika@example.org"},
            "datenschutz": {}}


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


def test_datenschutzfelder_abgelehnt():
    for ds in ({"kontakt": "<i>"}, {"verantwortlicher": 5}, {"text": "## A"}):
        d = _voll()
        d["datenschutz"] = ds
        with pytest.raises(rechtliches.Datenfehler):
            rechtliches.pruefe(d)


def test_variablen_fallbacks():
    v = rechtliches.variablen(rechtliches.pruefe(_voll()))
    assert v["verantwortlicher"] == "Erika Beispiel\nBeispielweg 1\n38100 Braunschweig" and v["kontakt"] == "erika@example.org"
    d = _voll()
    d["datenschutz"] = {"verantwortlicher": "Anderer\nOrt", "kontakt": "datenschutz@example.org"}
    v = rechtliches.variablen(rechtliches.pruefe(d))
    assert v["verantwortlicher"] == "Anderer\nOrt" and v["kontakt"] == "datenschutz@example.org"
    leer = rechtliches.variablen(rechtliches.pruefe({"impressum": {}, "datenschutz": {}}))
    assert leer["verantwortlicher"] == "" and leer["kontakt"] == ""
