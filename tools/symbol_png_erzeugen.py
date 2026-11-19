#!/usr/bin/env python3
"""Erzeugt die PNG-Symbole (192 und 512 px) für das Manifest aus den Maßen des Logos, in reinem Python.

Kein Rasterizer nötig: Das Symbol besteht nur aus einer Fläche, einem weißen Rundquadrat und einer
gestrichenen Sinuswelle. Das wird hier mit 4 x 4 Unterabtastung selbst gerechnet (Kantenglättung durch
Mittelung). Die Geometrie ist dieselbe wie in static/img/sinelo-symbol.svg (siehe logo_masse.py und
logo_svg_erzeugen.py); beide stammen aus den Messwerten der PNG-Vorlage.
Aufruf: python3 tools/symbol_png_erzeugen.py [zielordner]   (Standard: static/img)
"""
import json
import math
import sys
from pathlib import Path

from logo_masse import VORLAGEN
from logo_verkleinern import png_schreiben

WURZEL = Path(__file__).resolve().parent.parent
FEIN = 4


def farbe_brand():
    tokens = json.loads((WURZEL / "tokens.json").read_text(encoding="utf-8"))["color"]["tokens"]
    h = next(t["value"] for t in tokens if t["name"] == "brand").lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def symbol(groesse):
    """Gibt die Zeilen (bytearray, RGB) des Symbols in groesse x groesse zurück."""
    v = VORLAGEN["transparent"]
    bx, by, bw, bh, r = v["box"]
    dx, dy = 256 - (bx + bw / 2), 256 - (by + bh / 2)           # wie im SVG: Mitte auf (256, 256), Fläche 512 x 512
    s = groesse / 512 * FEIN                                      # Maßstab auf das feine Raster
    n = groesse * FEIN
    # weißes Rundquadrat: je Zeile der Bereich in x
    weiss = [bytearray(n) for _ in range(n)]
    x0, y0, x1, y1, rr = (bx + dx) * s, (by + dy) * s, (bx + dx + bw) * s, (by + dy + bh) * s, r * s
    for zy in range(n):
        y = zy + 0.5
        if y < y0 or y > y1:
            continue
        # Einrückung durch die Ecken
        ein = 0.0
        if y < y0 + rr:
            ein = rr - math.sqrt(max(0.0, rr * rr - (y0 + rr - y) ** 2))
        elif y > y1 - rr:
            ein = rr - math.sqrt(max(0.0, rr * rr - (y - (y1 - rr)) ** 2))
        a, b = int(math.ceil(x0 + ein - 0.5)), int(math.floor(x1 - ein - 0.5))
        if b >= a:
            weiss[zy][a:b + 1] = b"\x01" * (b - a + 1)
    # Welle: Scheiben entlang der Kurve, löschen das Weiß
    x0w, per, amp, cy, xs, xe, w, th = v["welle"]
    om, rad = 2 * math.pi / per, w / 2 * s
    mx, thr = (xs + xe) / 2, math.radians(th)
    ri = int(rad) + 1
    schritte = int((xe - xs) * s * 2)
    for i in range(schritte + 1):
        x = xs + (xe - xs) * i / schritte
        y = cy - amp * math.sin(om * (x - x0w))
        ddx, ddy = x - mx, y - cy
        px = (mx + ddx * math.cos(thr) - ddy * math.sin(thr) + dx) * s
        py = (cy + ddx * math.sin(thr) + ddy * math.cos(thr) + dy) * s
        for zy in range(max(0, int(py - ri)), min(n, int(py + ri) + 1)):
            q = rad * rad - (zy + 0.5 - py) ** 2
            if q < 0:
                continue
            h = math.sqrt(q)
            a, b = max(0, int(math.ceil(px - h - 0.5))), min(n - 1, int(math.floor(px + h - 0.5)))
            if b >= a:
                weiss[zy][a:b + 1] = bytes(b - a + 1)
    brand = farbe_brand()
    zeilen = []
    for y in range(groesse):
        z = bytearray()
        for x in range(groesse):
            c = 0
            for fy in range(FEIN):
                c += sum(weiss[y * FEIN + fy][x * FEIN:(x + 1) * FEIN])
            anteil = c / (FEIN * FEIN)
            z += bytes(round(brand[k] + (255 - brand[k]) * anteil) for k in range(3))
        zeilen.append(z)
    return zeilen


def main(ziel):
    ziel = Path(ziel)
    for g in (192, 512):
        png_schreiben(ziel / f"sinelo-symbol-{g}.png", g, g, 3, symbol(g))
        print(f"sinelo-symbol-{g}.png")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else WURZEL / "static/img")
