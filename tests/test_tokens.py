import json
import re

from tools import tokens_css
from conftest import WURZEL

TOKENS = json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))
FARBEN = {t["name"]: t["value"] for t in TOKENS["color"]["tokens"]}


def luminanz(hexwert):
    h = hexwert.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def kontrast(a, b):
    la, lb = sorted((luminanz(FARBEN[a]), luminanz(FARBEN[b])), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_tokens_css_enthaelt_alle_tokens():
    css = tokens_css.erzeuge(TOKENS)
    for gruppe in ("color", "spacing", "radius"):
        for t in TOKENS[gruppe]["tokens"]:
            assert f"--{t['name']}:" in css, t["name"]
    for stufe in ("title", "section", "step", "body", "ui", "caption", "formula", "timer", "meta"):
        assert f"--{stufe}-size:" in css
    assert "{" not in css.replace(":root {", "").replace("}", "")  # keine offenen Verweise


def test_verweise_werden_aufgeloest():
    css = tokens_css.erzeuge(TOKENS)
    assert "--plot-1: var(--brand);" in css
    assert "--plot-grid: var(--rule);" in css
    assert "--plot-axis: var(--ink);" in css


def test_kontrast_mindestens_4_5():
    paare = [("ink", "page"), ("ink", "surface"), ("ink-muted", "surface"), ("ink-muted", "page"),
             ("ink-muted", "brand-soft"), ("ink", "brand-soft"), ("brand-text", "surface"),
             ("brand-text", "brand-soft"), ("on-brand", "brand"), ("on-brand-muted", "brand"),
             ("on-brand", "brand-strong"), ("ink", "hint-bg"), ("ink-muted", "hint-bg"),
             ("warn", "surface"), ("warn", "hint-bg"), ("brand-strong", "surface")]
    for text, grund in paare:
        assert kontrast(text, grund) >= 4.5, (text, grund, kontrast(text, grund))


def test_illustrationsfarben_kontrast_und_helligkeit():
    """Neue Tokens für Schaltbilder: Linien mindestens 3:1 auf surface, Text 4,5:1, Helligkeit unterscheidbar."""
    for n in ("illu-spannung", "illu-strom", "illu-aktiv", "illu-inaktiv", "illu-kupfer", "illu-silber"):
        assert kontrast(n, "surface") >= 3.0, (n, kontrast(n, "surface"))
    for n in ("illu-spannung", "illu-aktiv", "illu-inaktiv"):
        assert kontrast(n, "surface") >= 4.5, n
    for n in ("illu-flaeche-diel", "illu-flaeche-erde"):
        assert kontrast("ink", n) >= 4.5, n
    # Farbfehlsichtigkeit: die drei Hauptfarben unterscheiden sich in der Helligkeit (Verhältnis mindestens 1,3)
    ls = sorted(luminanz(FARBEN[n]) + 0.05 for n in ("illu-spannung", "illu-aktiv", "illu-strom"))
    assert ls[1] / ls[0] >= 1.3 and ls[2] / ls[1] >= 1.3, ls
    css = tokens_css.erzeuge(TOKENS)
    assert "--illu-feld-res: var(--illu-strom);" in css


def test_keine_festen_farben_in_stil_und_skripten():
    """Artefakte und Bausteine dürfen nur Tokens nutzen."""
    dateien = [WURZEL / "static/css/site.css"]
    dateien += sorted((WURZEL / "static/js").glob("*.js"))
    dateien += sorted((WURZEL / "artefakte").glob("*/*/widget.js"))
    dateien += sorted((WURZEL / "artefakte").glob("*/*/inhalt.*.md"))
    dateien += sorted((WURZEL / "templates").glob("*.html"))
    dateien += sorted((WURZEL / "editor/static").glob("*.*"))
    for d in dateien:
        text = d.read_text(encoding="utf-8")
        assert not re.search(r"#[0-9a-fA-F]{3,8}\b", text), f"feste Farbe in {d.name}"
        assert not re.search(r"\b(rgb|rgba|hsl)\(", text), f"feste Farbe in {d.name}"
