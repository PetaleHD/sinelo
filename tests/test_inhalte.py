"""Deklarative Aufgaben/Kurzfragen, Migration und abgedichteter Markdown-Umsetzer."""
import json
import re
import subprocess
import sys
import io
import shutil
import tarfile

import pytest

import artefakt_daten
import mini_md
from conftest import WURZEL

ARTEFAKTE = sorted(p.parent for p in (WURZEL / "artefakte").glob("*/*/artefakt.json"))
VOR_MIGRATION = "98ee758"   # letzter Stand von main mit Aufgaben und Kurzfragen im Markdown


# ---------- Markdown: kein rohes HTML, Links nur http(s)/relativ ----------

@pytest.mark.parametrize("roh", [
    "<script>alert(1)</script>",
    '<div onclick="x()">a</div>',
    '<img src="/static/img/a.png" alt="a" onerror="x()">',
    "<iframe src=\"https://example.org\"></iframe>",
    "<style>body{}</style>",
    '<a href="javascript:alert(1)">x</a>',
    '<a href=" JaVaScRiPt:alert(1)">x</a>',
    '<a href="//boese.example/">x</a>',
    "<div><!-- kommentar --></div>",
    '<img src="https://boese.example/a.png" alt="a">',
    '<img src="/static/img/../../etc/passwd" alt="a">',
    "<lp-schritt nr=\"1\" titel=\"x\">",
    "<lp-kurzfrage nr=\"1\"></lp-kurzfrage>",
    '<button type="submit">x</button>',
    "<button>x</button>",
    "<div><![if x]>a</div>",
    "<div><!x>a</div>",
    "<div>offen",
    "<svg><script>alert(1)</script></svg>",
    "<form action=\"/api\"></form>",
    '<div style="color:red">x</div>',
])
def test_markdown_lehnt_gefaehrliches_html_ab(roh):
    with pytest.raises(mini_md.UnsicheresHTML):
        mini_md.render("Text\n\n" + roh)


@pytest.mark.parametrize("md", [
    "[x](javascript:alert(1))",
    "[x](JAVASCRIPT:alert(1))",
    "[x](data:text/html,abc)",
    "[x](//boese.example)",
    "![b](https://boese.example/b.png)",
    "![b](javascript:x)",
])
def test_markdown_links_und_bilder_nur_sicher(md):
    with pytest.raises(mini_md.UnsicheresHTML):
        mini_md.render(md)


def test_markdown_erlaubte_links_und_maskierung():
    h = mini_md.render('[a](https://example.org/x?a=1&b=2) [b](/de/module/) [c](#ueben) [d](teil/seite)')
    assert '<a href="https://example.org/x?a=1&amp;b=2">a</a>' in h
    assert '<a href="/de/module/">b</a>' in h and '<a href="#ueben">c</a>' in h and '<a href="teil/seite">d</a>' in h
    # Anführungszeichen in der Adresse können das Attribut nicht verlassen
    h = mini_md.render('[x](/a"onmouseover="alert(1))')
    assert 'onmouseover="' not in h and "&quot;" in h
    # Inline-HTML im Fließtext wird maskiert
    h = mini_md.render("Text <script>alert(1)</script> und <b>fett</b>")
    assert "<script>" not in h and "&lt;script&gt;" in h
    h = mini_md.render("![Schaltung](/static/img/uploads/schaltung-1.png)")
    assert '<img src="/static/img/uploads/schaltung-1.png" alt="Schaltung">' in h


def test_markdown_html_block_wird_neu_geschrieben():
    h = mini_md.render('<div class="sim" data-sim="x"><lp-regler name="K" wert="1">K &amp; $T$</lp-regler></div>')
    assert h == '<div class="sim" data-sim="x"><lp-regler name="K" wert="1">K &amp; <lp-formel>T</lp-formel></lp-regler></div>'
    h = mini_md.render('<p title="a&quot;b">x</p>')
    assert h == '<p title="a&quot;b">x</p>'


def test_markdown_details_und_svg_nur_gerueste():
    h = mini_md.render('<details class="steps"><summary>Rechenweg</summary><ol><li>a $x$</li></ol></details>')
    assert h == '<details class="steps"><summary>Rechenweg</summary><ol><li>a <lp-formel>x</lp-formel></li></ol></details>'
    h = mini_md.render('<svg class="sch" data-id="a-b" viewBox="0 0 10 10" role="img" aria-label="x"></svg>')
    assert 'viewbox="0 0 10 10"' in h and "data-id=" in h
    for roh in ('<svg><circle r="1"></circle></svg>', '<svg onload="x()"></svg>', '<svg><foreignObject></foreignObject></svg>',
                '<details onclick="x()"></details>'):
        with pytest.raises(mini_md.UnsicheresHTML):
            mini_md.render(roh)


def test_markdown_formeln_maskiert():
    h = mini_md.render("$a < b$ und $$</lp-formel><script>$$")
    assert "<script>" not in h and "&lt;/lp-formel&gt;&lt;script&gt;" in h


def test_beschriftung_nur_inline():
    assert mini_md.saeubere_html("Antwort für <i>U</i><sub>2</sub> und $x$", nur_inline=True) == \
        "Antwort für <i>U</i><sub>2</sub> und <lp-formel>x</lp-formel>"
    for roh in ('<i class="x">a</i>', "<div>a</div>", '<a href="/">a</a>', "<i onclick=x>a</i>"):
        with pytest.raises(mini_md.UnsicheresHTML):
            mini_md.saeubere_html(roh, nur_inline=True)


def test_platzhalter():
    assert mini_md.platzhalter_in("a\n\n[[aufgaben]]\n\nb\n\n[[kurzfragen]]") == ["aufgaben", "kurzfragen"]
    with pytest.raises(mini_md.UnsicheresHTML):
        mini_md.render("[[unbekannt]]", {})


# ---------- Schema der Daten ----------

def _aufgabe(**kw):
    a = {"titel": "Aufgabe", "text": "Text", "schritte": [{"titel": "S", "formeln": ["a=b"], "erklaerung": "e"}],
         "antworten": [{"beschriftung": "x", "richtig": 1.5, "toleranz": 1, "einheit": "V"}]}
    a.update(kw)
    return {"aufgaben": [a]}


@pytest.mark.parametrize("daten", [
    {"aufgaben": "x"},
    {"aufgaben": [], "fremd": 1},
    _aufgabe(titel=""),
    _aufgabe(antworten=[{"beschriftung": "x", "richtig": "1", "toleranz": 1}]),
    _aufgabe(antworten=[{"beschriftung": "x", "richtig": float("nan"), "toleranz": 1}]),
    _aufgabe(antworten=[{"beschriftung": "x", "richtig": 1, "toleranz": 0}]),
    _aufgabe(antworten=[{"beschriftung": "<div>x</div>", "richtig": 1, "toleranz": 1}]),
    _aufgabe(schritte=[{"titel": "S", "erklaerung": "<script>x</script>"}]),
    _aufgabe(schritte=[{"titel": "S", "offen": "ja"}]),
    _aufgabe(text="<iframe></iframe>"),
])
def test_aufgaben_schema_lehnt_ab(daten):
    with pytest.raises(ValueError):
        artefakt_daten.pruefe_aufgaben(daten)


@pytest.mark.parametrize("daten", [
    {"fragen": [{"frage": "F", "optionen": ["a"], "richtig": 0}]},
    {"fragen": [{"frage": "F", "optionen": ["a", "b"], "richtig": 2}]},
    {"fragen": [{"frage": "F", "optionen": ["a", "b"], "richtig": True}]},
    {"fragen": [{"frage": "", "optionen": ["a", "b"], "richtig": 0}]},
])
def test_kurzfragen_schema_lehnt_ab(daten):
    with pytest.raises(ValueError):
        artefakt_daten.pruefe_kurzfragen(daten)


def test_kurzfragen_maskiert_text():
    h = artefakt_daten.kurzfragen_html({"fragen": [{"frage": "<b>x</b>", "optionen": ["<i>", "b"], "richtig": 1}]})
    assert "<b>" not in h and "&lt;b&gt;x" in h and "<li data-richtig>b</li>" in h


def test_platzhalter_fehlt_ist_fehler():
    with pytest.raises(artefakt_daten.Datenfehler):
        artefakt_daten.abschnitte_html("## A\n\nText", _aufgabe(), {"fragen": []})


# ---------- Migration: Bestand liegt deklarativ vor ----------

def test_artefakte_deklarativ():
    assert len(ARTEFAKTE) >= 6
    for ordner in ARTEFAKTE:
        d = artefakt_daten.lade(ordner)
        artefakt_daten.pruefe_aufgaben(d["aufgaben"])
        artefakt_daten.pruefe_kurzfragen(d["kurzfragen"])
        for alt in ("<lp-schritt", "<lp-eingabe", "<lp-kurzfrage", "<section"):
            assert alt not in d["inhalt"], (ordner.name, alt)
        # Platzhalter nur nötig, wenn es Daten gibt (die GET-Seiten sind 1:1-Übernahmen mit Aufgaben und Kurzfragen im Text)
        assert bool(d["aufgaben"]["aufgaben"]) == ("[[aufgaben]]" in d["inhalt"]), ordner.name
        assert bool(d["kurzfragen"]["fragen"]) == ("[[kurzfragen]]" in d["inhalt"]), ordner.name
        if (ordner / "widget.js").is_file():
            js = (ordner / "widget.js").read_text(encoding="utf-8")
            assert "kurzfragenZaehlen" not in js and "antwort_" not in js, ordner.name


def _git(*args):
    return subprocess.run(["git", "-C", str(WURZEL), *args], capture_output=True, timeout=60)


@pytest.mark.skip(reason="Einmalige Migrationsprüfung, durch freie Seiten und den 1:1-Umbau überholt")
def test_migration_gibt_gleiche_seiten(tmp_path):
    """Baut den Stand vor der Migration und vergleicht jede Themenseite mit dem heutigen Build.
    Einziger erlaubter Unterschied: das neue Skript kurzfragen.js (Auswertung, früher in widget.js)."""
    if _git("cat-file", "-e", VOR_MIGRATION + "^{commit}").returncode:
        pytest.skip("Stand vor der Migration nicht im Repo")
    archiv = _git("archive", "--format=tar", VOR_MIGRATION)
    assert archiv.returncode == 0
    alt = tmp_path / "alt"
    alt.mkdir()
    with tarfile.open(fileobj=io.BytesIO(archiv.stdout)) as t:
        t.extractall(alt, filter="data")
    for wurzel, ziel in ((alt, "dist"), (WURZEL, "dist-vergleich")):
        r = subprocess.run([sys.executable, "build.py", "--ziel", ziel], cwd=wurzel,
                           capture_output=True, text=True, timeout=120)
        assert r.returncode == 0, r.stderr
    try:
        neu = WURZEL / "dist-vergleich"
        # Impressum und Datenschutz kommen seit inhalt/rechtliches aus Daten (eigene Tests in test_rechtliches.py)
        seiten = sorted(p.relative_to(alt / "dist") for p in (alt / "dist/de").rglob("index.html")
                        if p.parent.name not in ("impressum", "datenschutz"))
        assert len(seiten) >= 8
        for s in seiten:
            a = (alt / "dist" / s).read_text(encoding="utf-8")
            n = (neu / s).read_text(encoding="utf-8").replace('<script defer src="/static/js/kurzfragen.js"></script>\n', "")
            assert a == n, f"{s} unterscheidet sich"
    finally:
        shutil.rmtree(WURZEL / "dist-vergleich", ignore_errors=True)


def test_pruefung_erkennt_falschen_sollwert(tmp_path):
    """pruefung.py liest die Sollwerte aus aufgaben.json: ein falscher Wert macht sie rot."""
    kopie = tmp_path / "repo"
    kopie.mkdir()
    for teil in ("artefakt_daten.py", "mini_md.py"):
        shutil.copy2(WURZEL / teil, kopie / teil)
    ordner = kopie / "artefakte/regelungstechnik/pt1-sprungantwort"
    shutil.copytree(WURZEL / "artefakte/regelungstechnik/pt1-sprungantwort", ordner)
    r = subprocess.run([sys.executable, "-I", str(ordner / "pruefung.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    daten = json.loads((ordner / "aufgaben.json").read_text(encoding="utf-8"))
    daten["aufgaben"][0]["antworten"][0]["richtig"] = 3.5
    (ordner / "aufgaben.json").write_text(json.dumps(daten), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(ordner / "pruefung.py")], capture_output=True, text=True)
    assert r.returncode == 1 and "FEHLER" in r.stdout
    assert re.search(r"FEHLER .*Sollwert", r.stdout)
