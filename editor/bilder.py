"""Bilder hochladen: Typ am Inhalt erkennen (nicht am Namen), SVG prüfen und sauber neu schreiben, Namen bereinigen.

Erlaubt: PNG, JPEG, WebP, SVG. SVG wird nur angenommen, wenn es keine Skripte, Event-Handler, externen
Verweise, foreignObject, Animationen, <style>-Blöcke, DOCTYPE/ENTITY oder fremde Namensräume enthält;
gespeichert wird die neu geschriebene Fassung (ohne Kommentare und Verarbeitungsanweisungen).
"""
import re
import unicodedata
import xml.etree.ElementTree as ET


class Bildfehler(ValueError):
    pass


SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

SVG_ELEMENTE = {
    "svg", "g", "defs", "title", "desc", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon",
    "text", "tspan", "linearGradient", "radialGradient", "stop", "clipPath", "mask", "symbol", "use", "marker",
    "pattern", "metadata",
}
SVG_ATTRIBUTE = {
    "id", "class", "viewBox", "width", "height", "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry",
    "d", "points", "fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity",
    "stroke-linecap", "stroke-linejoin", "stroke-dasharray", "stroke-dashoffset", "stroke-miterlimit",
    "opacity", "transform", "preserveAspectRatio", "version", "offset", "stop-color", "stop-opacity",
    "gradientUnits", "gradientTransform", "spreadMethod", "fx", "fy", "font-family", "font-size", "font-weight",
    "font-style", "text-anchor", "dominant-baseline", "dx", "dy", "clip-path", "clip-rule", "mask", "clipPathUnits",
    "maskUnits", "maskContentUnits", "patternUnits", "patternContentUnits", "patternTransform", "markerWidth",
    "markerHeight", "refX", "refY", "orient", "markerUnits", "marker-start", "marker-mid", "marker-end",
    "vector-effect", "shape-rendering", "visibility", "display", "letter-spacing", "role", "aria-label",
    "aria-hidden", "style", "href", "lengthAdjust", "textLength", "xml:space",
}
_URL = re.compile(r"url\(\s*(['\"]?)(.*?)\1\s*\)", re.I)
_STIL_VERBOTEN = re.compile(r"@import|expression\s*\(|javascript:|behavio(u)?r\s*:|-moz-binding|\\", re.I)


def _lokal(name):
    if name.startswith("{"):
        ns, lokal = name[1:].split("}", 1)
        return ns, lokal
    return "", name


def _pruefe_wert(name, wert):
    if _STIL_VERBOTEN.search(wert):
        raise Bildfehler(f"SVG: unzulässiger Inhalt in {name}")
    for m in _URL.finditer(wert):
        if not m.group(2).startswith("#"):
            raise Bildfehler(f"SVG: externer Verweis in {name}")
    if re.search(r"url\s*\(", wert, re.I) and not _URL.search(wert):
        raise Bildfehler(f"SVG: unklarer Verweis in {name}")


def pruefe_svg(daten):
    """Prüft ein SVG und gibt es neu geschrieben (bytes) zurück; wirft Bildfehler."""
    try:
        text = daten.decode("utf-8")
    except UnicodeDecodeError:
        raise Bildfehler("SVG: nicht UTF-8")
    if re.search(r"<!DOCTYPE|<!ENTITY|<!\[CDATA\[", text, re.I):
        raise Bildfehler("SVG: DOCTYPE, ENTITY oder CDATA nicht erlaubt")
    try:
        wurzel = ET.fromstring(text)
    except ET.ParseError as e:
        raise Bildfehler(f"SVG: kein gültiges XML ({e})")
    if wurzel.tag != f"{{{SVG_NS}}}svg":
        raise Bildfehler("SVG: Wurzel ist kein <svg> im SVG-Namensraum")
    for el in wurzel.iter():
        if not isinstance(el.tag, str):
            raise Bildfehler("SVG: unerwarteter Knoten")
        ns, lokal = _lokal(el.tag)
        if ns != SVG_NS or lokal not in SVG_ELEMENTE:
            raise Bildfehler(f"SVG: Element <{lokal}> nicht erlaubt")
        for name, wert in el.attrib.items():
            ans, alokal = _lokal(name)
            if ans == XLINK_NS and alokal == "href":
                alokal = "href"
            elif ans == "http://www.w3.org/XML/1998/namespace" and alokal == "space":
                alokal = "xml:space"
            elif ans:
                raise Bildfehler(f"SVG: Attribut {alokal} aus fremdem Namensraum")
            if alokal.lower().startswith("on"):
                raise Bildfehler("SVG: Event-Handler nicht erlaubt")
            if alokal not in SVG_ATTRIBUTE:
                raise Bildfehler(f"SVG: Attribut {alokal} nicht erlaubt")
            if alokal == "href" and not wert.strip().startswith("#"):
                raise Bildfehler("SVG: Verweise nur innerhalb der Datei (#…)")
            _pruefe_wert(alokal, wert)
        if el.text and lokal not in ("text", "tspan", "title", "desc", "metadata") and el.text.strip():
            raise Bildfehler(f"SVG: Text in <{lokal}> nicht erwartet")
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(wurzel, encoding="utf-8", xml_declaration=False)


def erkenne_typ(daten):
    """Dateityp am Inhalt; gibt die Endung (.png, .jpg, .webp, .svg) zurück oder wirft Bildfehler."""
    if daten.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if daten.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if len(daten) > 12 and daten[:4] == b"RIFF" and daten[8:12] == b"WEBP":
        return ".webp"
    kopf = daten[:1024].lstrip().lower()
    if kopf.startswith(b"<?xml") or kopf.startswith(b"<svg"):
        return ".svg"
    raise Bildfehler("Nur PNG, JPEG, WebP oder SVG")


def bereinige_namen(name):
    """Dateiname ohne Endung: Kleinbuchstaben, Umlaute umschreiben, nur a-z0-9 und Bindestrich, höchstens 60."""
    name = re.sub(r"\.[A-Za-z0-9]{1,5}$", "", name or "")
    name = name.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        name = name.replace(a, b)
    name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    name = re.sub(r"[^a-z0-9]+", "-", name).strip("-")[:60].strip("-")
    return name or "bild"


def pruefe_bild(daten, max_bytes):
    """Gibt (endung, zu_speichernde_bytes) zurück."""
    if not daten:
        raise Bildfehler("Datei ist leer")
    if len(daten) > max_bytes:
        raise Bildfehler(f"Datei zu groß (höchstens {max_bytes // (1024 * 1024)} MB)")
    endung = erkenne_typ(daten)
    if endung == ".svg":
        return endung, pruefe_svg(daten)
    return endung, daten
