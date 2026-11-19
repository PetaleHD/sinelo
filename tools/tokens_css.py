"""Erzeugt tokens.css aus tokens.json (Design System „Lehrbuch Dunkelgrün“).

Aufruf: python3 tools/tokens_css.py [tokens.json] [tokens.css]
Farb-Tokens werden zu --<name>; Verweise wie {brand} werden zu var(--brand).
Artefakte und Bausteine nutzen ausschließlich diese Variablen.
"""
import json
import re
import sys
from pathlib import Path


def _wert(w):
    """Löst Verweise der Form {name} in var(--name) auf."""
    return re.sub(r"\{([a-z0-9-]+)\}", r"var(--\1)", w)


def erzeuge(tokens):
    zeilen = []
    zeilen.append("/* Automatisch erzeugt aus tokens.json (tools/tokens_css.py). Nicht von Hand ändern. */")
    zeilen.append(":root {")
    for t in tokens["color"]["tokens"]:
        zeilen.append(f"  --{t['name']}: {_wert(t['value'])};")
    for name, wert in tokens["type"]["families"].items():
        zeilen.append(f"  --font-{name}: {wert};")
    for gruppe in tokens["type"]["groups"]:
        for s in gruppe["styles"]:
            n = s["name"]
            zeilen.append(f"  --{n}-size: {s['fontSize']};")
            zeilen.append(f"  --{n}-line: {s['lineHeight']};")
            zeilen.append(f"  --{n}-weight: {s['fontWeight']};")
            zeilen.append(f"  --{n}-family: var(--font-{gruppe['family']});")
    for gruppe in ("spacing", "radius"):
        for t in tokens[gruppe]["tokens"]:
            zeilen.append(f"  --{t['name']}: {t['value']};")
    zeilen.append("}")
    return "\n".join(zeilen) + "\n"


def main(quelle="tokens.json", ziel="tokens.css"):
    tokens = json.loads(Path(quelle).read_text(encoding="utf-8"))
    Path(ziel).write_text(erzeuge(tokens), encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:3])
