"""Gemessene Maße des Logos (aus den PNG-Vorlagen), gemeinsam für logo_svg_erzeugen.py und symbol_png_erzeugen.py.

Koordinaten sind Pixel der jeweiligen PNG-Vorlage (grün 1536 x 1024, transparent 2172 x 724).
"""
import json
from pathlib import Path

HIER = Path(__file__).resolve().parent

# Messwerte je Vorlage. Hülle (x0, x1, y0, y1) in Pixelkanten; "box": x, y, Breite, Höhe, Eckradius;
# "welle" (Dateien tools/logo_welle_*.json): x0 (aufsteigender Nulldurchgang), Periode, Amplitude, Mittellinie,
# Start-x, End-x, Strichbreite, Drehung in Grad um die Mitte der Welle.
VORLAGEN = {
    "gruen": {
        "breite": 1536, "hoehe": 1024,
        "box": (367.0, 398.1, 236.0, 227.7, 34.0),
        "welle": json.loads((HIER / "logo_welle_gruen.json").read_text()),
        "buchstaben": {"S": (663, 760, 443, 574), "n": (823.5, 910.0, 477, 572.1), "e": (925, 1015, 477, 574),
                       "o": (1071, 1169, 477, 574)},
        "i_stamm": (777.7, 802.4, 476.0, 571.8), "i_punkt": (790.0, 454.0, 14.3),
        "l": (1030.2, 1055.0, 441.5, 572.0),
    },
    "transparent": {
        "breite": 2172, "hoehe": 724,
        "box": (231.0, 159.0, 410.0, 407.0, 87.0),
        "welle": json.loads((HIER / "logo_welle_transparent.json").read_text()),
        "buchstaben": {"S": (717, 966, 210, 531), "n": (1105.4, 1323.6, 290, 526.2), "e": (1351, 1583, 288, 533),
                       "o": (1703, 1945, 286, 532)},
        "i_stamm": (1000.7, 1062.7, 296.7, 526.1), "i_punkt": (1031.0, 240.0, 39.0),
        "l": (1615.4, 1677.3, 212.1, 526.0),
    },
}


