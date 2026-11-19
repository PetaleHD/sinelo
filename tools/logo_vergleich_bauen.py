#!/usr/bin/env python3
"""Baut die Sichtvergleichsseite tools/logo-vergleich/index.html: PNG-Vorlage und neu gezeichnetes SVG
nebeneinander, übereinander (SVG zu 50 % Deckkraft) und als Differenzbild (mix-blend-mode: difference).

Die PNG-Originale werden aus ~/sinelo-quellen (oder dem angegebenen Ordner) neben die Seite kopiert
(tools/logo-vergleich/*.png, nicht im Git). Die Seite gehört nicht zur Website und liegt absichtlich nicht in dist/.
Ansehen: cd ~/sinelo && python3 -m http.server 8765 --bind 127.0.0.1, dann
http://127.0.0.1:8765/tools/logo-vergleich/ im Browser öffnen, danach mit Strg+C beenden.
Aufruf: python3 tools/logo_vergleich_bauen.py [quellordner]
"""
import shutil
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
ZIEL = WURZEL / "tools/logo-vergleich"

VARIANTEN = [
    ("gruen", "Grüne Fassung (1536 × 1024)", "sinelo-logo-gruen.png", "/static/img/sinelo-logo-gruen.svg", "gruen", "3 / 2"),
    ("transparent", "Transparente Fassung (2172 × 724), SVG auf brand-Grün", "sinelo-logo-transparent.png",
     "/static/img/sinelo-logo.svg", "transparent", "3 / 1"),
]

SEITE = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Logo-Vergleich PNG und SVG</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 0 auto; max-width: 1100px; padding: 16px; background: #f3f7f4; color: #12241b; }}
h1 {{ font-size: 1.4rem; }} h2 {{ font-size: 1.1rem; margin-top: 2rem; }} h3 {{ font-size: 1rem; margin: 1rem 0 .4rem; }}
.paar {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
.rahmen {{ position: relative; background: #1f6b4f; overflow: hidden; }}
.rahmen.gruen {{ aspect-ratio: 3 / 2; }} .rahmen.transparent {{ aspect-ratio: 3 / 1; }}
.rahmen img {{ position: absolute; inset: 0; width: 100%; height: 100%; display: block; }}
.rahmen.uebereinander img.svg {{ opacity: .5; }}
.rahmen.differenz {{ background: #000; }}
.rahmen.differenz img.svg {{ mix-blend-mode: difference; }}
.rahmen.zoom {{ aspect-ratio: auto; height: 0; padding-bottom: 66%; }}
.hinweis {{ font-size: .9rem; color: #3a4f44; max-width: 70ch; }}
@media (max-width: 700px) {{ .paar {{ grid-template-columns: 1fr; }} }}
</style>
</head>
<body>
<h1>Logo-Vergleich: PNG-Vorlage und SVG</h1>
<p class="hinweis">Links die PNG-Vorlage, rechts das neu gezeichnete SVG. Darunter beide übereinander (SVG zu 50 %) und die
Differenz: Schwarz heißt gleich, helle Ränder zeigen Abweichungen. Die Fläche ist das Markengrün (brand, #1F6B4F), die PNGs
haben ein etwas gedeckteres Grün (#375F4B). Die Differenz zeigt deshalb in der grünen Fassung auch den Farbunterschied der Fläche.</p>
{abschnitte}
</body>
</html>
"""

ABSCHNITT = """<h2>{titel}</h2>
<h3>Nebeneinander</h3>
<div class="paar">
  <div class="rahmen {kl}"><img src="{png}" alt="PNG-Vorlage"></div>
  <div class="rahmen {kl}"><img class="svg" src="../..{svg}" alt="SVG"></div>
</div>
<h3>Übereinander (PNG unten, SVG oben mit 50 % Deckkraft)</h3>
<div class="rahmen {kl} uebereinander"><img src="{png}" alt="PNG-Vorlage"><img class="svg" src="../..{svg}" alt="SVG darüber"></div>
<h3>Differenz</h3>
<div class="rahmen {kl} differenz"><img src="{png}" alt="PNG-Vorlage"><img class="svg" src="../..{svg}" alt="SVG, Differenz zur Vorlage"></div>
"""


def main(quelle):
    quelle = Path(quelle).expanduser()
    ZIEL.mkdir(parents=True, exist_ok=True)
    teile = []
    for _id, titel, png, svg, kl, _r in VARIANTEN:
        shutil.copy2(quelle / png, ZIEL / png)
        teile.append(ABSCHNITT.format(titel=titel, png=png, svg=svg, kl=kl))
    (ZIEL / "index.html").write_text(SEITE.format(abschnitte="\n".join(teile)), encoding="utf-8")
    print("geschrieben:", ZIEL / "index.html")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/sinelo-quellen")
