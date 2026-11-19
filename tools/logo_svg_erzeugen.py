#!/usr/bin/env python3
"""Erzeugt die Logo-SVGs (static/img/sinelo-logo.svg, sinelo-logo-gruen.svg, sinelo-symbol.svg).

Das Logo ist nach den PNG-Vorlagen in ~/sinelo-quellen neu gezeichnet (Luis: „neu zeichnen, aber identisch“):
  - Quadrat und Welle: Maße aus den Pixeln der PNGs gemessen (Kanten auf Teilpixel genau), Welle als Sinus
    mit Parametern, die per Flächenvergleich (IoU) an die Pixel der Vorlage angepasst wurden.
  - Wortmarke: Nunito Sans ExtraBold (tools/schrift), Buchstaben als Pfade (keine <text>-Elemente); jeder Buchstabe
    ist auf die gemessene Hülle in der Vorlage skaliert. Das „i“ (Stamm aus dem Glyph ı, Punkt als Kreis) und das
    „l“ (schlichter Strich, Nunito hat dort einen Fuß) weichen von der Schrift ab, weil die Vorlage sie so zeigt.
  - Farbe: brand aus tokens.json statt des Grüns der PNGs (#375F4B), siehe README.
Die PNGs haben zwei verschiedene Proportionen (grün: Wortmarke kleiner zum Quadrat, transparent: größer);
beide sind getrennt vermessen. Koordinaten = Pixelkoordinaten der jeweiligen PNG, damit der Vergleich deckungsgleich ist.

Benötigt fontTools und brotli, nur zum Erzeugen (nicht Teil des Builds):
  python3 -m venv /tmp/venv && /tmp/venv/bin/pip install fonttools brotli
  /tmp/venv/bin/python tools/logo_svg_erzeugen.py
"""
import json
import math
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from logo_masse import VORLAGEN

WURZEL = Path(__file__).resolve().parent.parent
BRAND = next(t["value"] for t in json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))["color"]["tokens"]
             if t["name"] == "brand")

# Nunito Sans ExtraBold (800), @fontsource/nunito-sans@5.3.0 über jsDelivr, SIL OFL (Lizenz: vendor/fonts/LICENSE-nunito-sans).
# 600, 700 und 900 wurden gegen die Pixel der PNGs verglichen, 800 passt am besten (siehe README, Abschnitt Logo).
SCHRIFT = WURZEL / "tools/schrift/nunito-sans-latin-800-normal.woff2"

def f(x):
    """Zahl knapp ausgeben."""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


def glyph_pfad(gs, cm, zeichen, ziel):
    """Pfad (SVG-d) des Glyphs, in die Hülle ziel = (x0, x1, y0, y1) skaliert (y nach unten)."""
    g = gs[cm[ord(zeichen)]]
    bp = BoundsPen(gs)
    g.draw(bp)
    gx0, gy0, gx1, gy1 = bp.bounds
    x0, x1, y0, y1 = ziel
    sx, sy = (x1 - x0) / (gx1 - gx0), (y1 - y0) / (gy1 - gy0)
    # Font: y nach oben; SVG: y nach unten. y_svg = y1 - (gy - gy0) * sy
    pen = SVGPathPen(gs, ntos=lambda v: f(v))
    g.draw(TransformPen(pen, (sx, 0, 0, -sy, x0 - gx0 * sx, y1 + gy0 * sy)))
    return pen.getCommands()


def welle_pfad(p):
    """Sinus als Kette kubischer Bézier-Segmente (Hermite-Form)."""
    x0, per, amp, cy, xs, xe = p[:6]
    om = 2 * math.pi / per
    y = lambda x: cy - amp * math.sin(om * (x - x0))
    dy = lambda x: -amp * om * math.cos(om * (x - x0))
    n = 16
    xsn = [xs + (xe - xs) * i / n for i in range(n + 1)]
    d = f"M{f(xsn[0])} {f(y(xsn[0]))}"
    for a, b in zip(xsn, xsn[1:]):
        h = (b - a) / 3
        d += f"C{f(a + h)} {f(y(a) + dy(a) * h)} {f(b - h)} {f(y(b) - dy(b) * h)} {f(b)} {f(y(b))}"
    return d


def figur(v, farbe_flaeche, weiss="#FFFFFF"):
    """Quadrat + Welle + Wortmarke einer Vorlage als SVG-Elemente (ohne Hintergrund)."""
    font = TTFont(str(SCHRIFT))
    gs = font.getGlyphSet()
    cm = font.getBestCmap()
    bx, by, bw, bh, r = v["box"]
    wp = v["welle"]
    drehung = f' transform="rotate({wp[7]:.2f} {f((wp[4] + wp[5]) / 2)} {f(wp[3])})"' if abs(wp[7]) > 0.05 else ""
    quadrat = (f'<rect x="{f(bx)}" y="{f(by)}" width="{f(bw)}" height="{f(bh)}" rx="{f(r)}" fill="{weiss}"/>'
               f'<path d="{welle_pfad(wp)}" fill="none" stroke="{farbe_flaeche}" stroke-width="{f(wp[6])}" '
               f'stroke-linecap="round"{drehung}/>')
    teile = []
    for z, ziel in v["buchstaben"].items():
        teile.append(glyph_pfad(gs, cm, z, ziel))
    ix0, ix1, iy0, iy1 = v["i_stamm"]
    teile.append(glyph_pfad(gs, cm, "ı", (ix0, ix1, iy0, iy1)))
    px, py, pr = v["i_punkt"]
    teile.append(f"M{f(px - pr)} {f(py)}a{f(pr)} {f(pr)} 0 1 0 {f(2 * pr)} 0a{f(pr)} {f(pr)} 0 1 0 {f(-2 * pr)} 0Z")
    lx0, lx1, ly0, ly1 = v["l"]
    teile.append(f"M{f(lx0)} {f(ly0)}H{f(lx1)}V{f(ly1)}H{f(lx0)}Z")
    wort = f'<path d="{"".join(teile)}" fill="{weiss}"/>'
    return quadrat, wort


def svg(breite, hoehe, titel, inhalt, vorspann=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {breite} {hoehe}" width="{breite}" height="{hoehe}" '
            f'role="img" aria-label="{titel}">\n<title>{titel}</title>\n{vorspann}{inhalt}\n</svg>\n')


def main():
    ziel = WURZEL / "static/img"
    g, t = VORLAGEN["gruen"], VORLAGEN["transparent"]

    q, w = figur(g, BRAND)
    flaeche = f'<rect width="{g["breite"]}" height="{g["hoehe"]}" fill="{BRAND}"/>\n'
    (ziel / "sinelo-logo-gruen.svg").write_text(svg(g["breite"], g["hoehe"], "Sinelo", q + "\n" + w, flaeche), encoding="utf-8")

    q, w = figur(t, BRAND)
    (ziel / "sinelo-logo.svg").write_text(svg(t["breite"], t["hoehe"], "Sinelo", q + "\n" + w), encoding="utf-8")

    # Symbol: nur Quadrat mit Welle, quadratisch 512 x 512, grüne Fläche (damit es auf hellem Grund sichtbar bleibt),
    # Inhalt auf 80 % (Sicherheitsrand für runde Masken)
    bx, by, bw, bh, _ = t["box"]
    dx, dy = 256 - (bx + bw / 2), 256 - (by + bh / 2)
    q, _w = figur(t, BRAND)
    inhalt = f'<g transform="translate({f(dx)} {f(dy)})">{q}</g>'
    (ziel / "sinelo-symbol.svg").write_text(
        svg(512, 512, "Sinelo", inhalt, f'<rect width="512" height="512" fill="{BRAND}"/>\n'), encoding="utf-8")
    print("geschrieben:", [p.name for p in sorted(ziel.glob("*.svg"))])


if __name__ == "__main__":
    main()
