"""Kleiner Markdown-Umsetzer für Artefakt-Inhalte (ohne Fremdbibliothek).

Unterstützt: Überschriften (## bis ####), Absätze, Listen (- und 1.), **fett**, *kursiv*, `code`,
[Text](URL), ![Alt](/static/img/…), $formel$ und $$formel$$ (werden zu <lp-formel>), Platzhalter-Blöcke
[[name]] (setzt der Aufrufer ein, z. B. Aufgaben und Kurzfragen) sowie HTML-Blöcke, die mit "<" beginnen.

HTML-Blöcke werden nicht roh durchgereicht: Sie werden geparst und nur mit erlaubten Elementen und
Attributen neu geschrieben (Liste unten). Alles andere (script, style, iframe, on…-Attribute,
javascript:-Adressen, Kommentare) bricht mit UnsicheresHTML ab, damit der Fehler im Editor und im Build
sichtbar wird statt still verschluckt. Links nur http(s), mailto (einfache Adresse), relativ oder Anker.
Blöcke trennt eine Leerzeile.
"""
import html
import re
from html.parser import HTMLParser

_MATHE = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", re.S)
_PLATZHALTER = re.compile(r"^\[\[([a-z]+)\]\]$")


class UnsicheresHTML(ValueError):
    """Inhalt enthält HTML, das nicht erlaubt ist."""


# Erlaubte Elemente und ihre Attribute (zusätzlich zu den globalen). Bausteine für Aufgaben und Kurzfragen
# (lp-schritt, lp-eingabe, lp-kurzfrage) fehlen absichtlich: Sie kommen aus aufgaben.json / kurzfragen.json.
_GLOBAL = {"class", "aria-live", "aria-label", "lang", "title"}
_ELEMENTE = {
    "div": set(), "p": set(), "span": set(), "section": set(), "br": set(), "hr": set(),
    "i": set(), "b": set(), "em": set(), "strong": set(), "sub": set(), "sup": set(), "code": set(), "small": set(),
    "h3": set(), "h4": set(), "ul": set(), "ol": {"start"}, "li": set(),
    "table": set(), "caption": set(), "thead": set(), "tbody": set(), "tfoot": set(), "tr": set(),
    "th": {"scope", "colspan", "rowspan"}, "td": {"colspan", "rowspan"},
    "figure": set(), "figcaption": set(), "img": {"src", "alt", "width", "height"}, "a": {"href"},
    "button": {"type"},
    "details": set(), "summary": set(),
    "svg": {"viewbox", "role", "preserveaspectratio"},
    "lp-formel": {"anzeige"},
    "lp-regler": {"name", "min", "max", "step", "wert", "nachkomma", "einheit"},
    "lp-plot": {"x-label", "y-label", "beschriftung"},
    "lp-schaltbild": {"beschriftung"},
}
# Für Beschriftungen (z. B. Antwortfelder): nur Auszeichnung ohne Attribute
INLINE_ELEMENTE = {"i", "b", "em", "strong", "sub", "sup", "code", "lp-formel"}
_LEER = {"br", "hr", "img"}
_DATA_ATTR = re.compile(r"^data-[a-z0-9-]{1,40}$")
_BILD_SRC = re.compile(r"^/static/img/[A-Za-z0-9_-][A-Za-z0-9._/-]{0,200}$")
_MAILTO = re.compile(r"^mailto:[A-Za-z0-9._%+@{}-]{1,254}$", re.I)   # {} nur für die Variable {{email}} (seiten.py)
_SCHEMA = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*):")


def link_erlaubt(url):
    """Nur http(s), Anker und relative Adressen (ohne Schema, nicht protokollrelativ)."""
    url = url.strip()
    if not url or any(ord(c) < 33 for c in url) or "\\" in url:
        return False
    if url[:7].lower() == "mailto:":
        return bool(_MAILTO.match(url))
    m = _SCHEMA.match(url)
    if m:
        return m.group(1).lower() in ("http", "https") and url.lower().startswith(("http://", "https://"))
    return not url.startswith("//")


def bild_erlaubt(src):
    """Bilder nur aus /static/img/ der eigenen Seite (CSP erlaubt ohnehin nur 'self')."""
    return bool(_BILD_SRC.match(src)) and ".." not in src and "//" not in src


def _attr_wert(wert):
    return wert.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


class _Saeuberer(HTMLParser):
    """Parst ein HTML-Stück und schreibt es nur mit erlaubten Teilen neu."""

    def __init__(self, mathe, elemente):
        super().__init__(convert_charrefs=True)
        self.aus = []
        self.offen = []
        self.mathe = mathe
        self.elemente = elemente

    def _attribute(self, tag, attrs):
        erlaubt = (_GLOBAL | _ELEMENTE[tag]) if self.elemente is None else set()
        teile = []
        gesehen = set()
        for name, wert in attrs:
            if name in gesehen:
                raise UnsicheresHTML(f"Attribut {name} doppelt bei <{tag}>")
            gesehen.add(name)
            data_ok = self.elemente is None and _DATA_ATTR.match(name)
            if name not in erlaubt and not data_ok and not (tag == "lp-formel" and name == "anzeige"):
                raise UnsicheresHTML(f"Attribut {name} ist bei <{tag}> nicht erlaubt")
            if tag == "a" and name == "href" and not link_erlaubt(wert or ""):
                raise UnsicheresHTML("Link-Adresse nicht erlaubt (nur http(s), relativ oder Anker)")
            if tag == "img" and name == "src" and not bild_erlaubt(wert or ""):
                raise UnsicheresHTML("Bildquelle nicht erlaubt (nur /static/img/…)")
            if tag == "button" and name == "type" and wert != "button":
                raise UnsicheresHTML('Knöpfe nur mit type="button"')
            teile.append(f" {name}" if wert is None else f' {name}="{_attr_wert(wert)}"')
        if tag == "img" and "alt" not in gesehen:
            raise UnsicheresHTML("Bild ohne alt-Text")
        if tag == "button" and "type" not in gesehen:
            raise UnsicheresHTML('Knöpfe nur mit type="button"')
        return "".join(teile)

    def handle_starttag(self, tag, attrs):
        erlaubt = _ELEMENTE if self.elemente is None else self.elemente
        if tag not in erlaubt:
            raise UnsicheresHTML(f"Element <{tag}> ist nicht erlaubt")
        self.aus.append(f"<{tag}{self._attribute(tag, attrs)}>")
        if tag not in _LEER:
            self.offen.append(tag)

    def handle_startendtag(self, tag, attrs):
        if tag not in _LEER:
            raise UnsicheresHTML(f"<{tag}/> bitte mit Endtag schreiben")
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in _LEER:
            return
        if not self.offen or self.offen[-1] != tag:
            raise UnsicheresHTML(f"Endtag </{tag}> passt nicht (offen: {', '.join(self.offen) or 'nichts'})")
        self.offen.pop()
        self.aus.append(f"</{tag}>")

    def handle_data(self, data):
        if self.mathe and not (self.offen and self.offen[-1] == "lp-formel"):
            self.aus.append(_mathe_ersetzen(data))
        else:
            self.aus.append(html.escape(data, quote=False))

    def handle_comment(self, data):
        raise UnsicheresHTML("HTML-Kommentare sind nicht erlaubt")

    def handle_decl(self, decl):
        raise UnsicheresHTML("Deklarationen sind nicht erlaubt")

    def handle_pi(self, data):
        raise UnsicheresHTML("Verarbeitungsanweisungen sind nicht erlaubt")

    def unknown_decl(self, data):
        raise UnsicheresHTML("Deklarationen sind nicht erlaubt")


def saeubere_html(text, mathe=True, nur_inline=False):
    """HTML-Stück prüfen und sauber neu schreiben. mathe: $…$ in Textknoten zu <lp-formel>.
    nur_inline: nur Auszeichnung ohne Attribute (INLINE_ELEMENTE), z. B. für Beschriftungen."""
    p = _Saeuberer(mathe, INLINE_ELEMENTE if nur_inline else None)
    try:
        p.feed(text)
        p.close()
    except UnsicheresHTML:
        raise
    except Exception as e:   # z. B. AssertionError des Parsers bei kaputten Deklarationen
        raise UnsicheresHTML(f"HTML nicht lesbar ({type(e).__name__})")
    if p.rawdata:
        raise UnsicheresHTML("HTML unvollständig (Tag nicht geschlossen)")
    if p.offen:
        raise UnsicheresHTML(f"Element nicht geschlossen: <{p.offen[-1]}>")
    return "".join(p.aus)


def _mathe_ersetzen(text):
    """TeX durch <lp-formel> ersetzen; Text außerhalb und TeX werden maskiert."""
    aus = []
    pos = 0
    for m in _MATHE.finditer(text):
        aus.append(html.escape(text[pos:m.start()], quote=False))
        if m.group(1) is not None:
            aus.append('<lp-formel anzeige>' + html.escape(m.group(1).strip(), quote=False) + '</lp-formel>')
        else:
            aus.append('<lp-formel>' + html.escape(m.group(2).strip(), quote=False) + '</lp-formel>')
        pos = m.end()
    aus.append(html.escape(text[pos:], quote=False))
    return "".join(aus)


def text_mit_formeln(text):
    """Klartext maskieren, $…$ zu <lp-formel> (z. B. für Kurzfragen)."""
    return _mathe_ersetzen(text)


def _link(m):
    text, url = m.group(1), html.unescape(m.group(2))
    if not link_erlaubt(url):
        raise UnsicheresHTML(f"Link-Adresse nicht erlaubt: {url[:60]}")
    return f'<a href="{_attr_wert(url)}">{text}</a>'


def _bild(m):
    alt, src = html.unescape(m.group(1)), html.unescape(m.group(2))
    if not bild_erlaubt(src):
        raise UnsicheresHTML(f"Bildquelle nicht erlaubt (nur /static/img/…): {src[:60]}")
    return f'<img src="{_attr_wert(src)}" alt="{_attr_wert(alt)}">'


def _inline(text):
    """Inline-Markdown; Formeln werden zu <lp-formel>, alles andere maskiert."""
    teile = _MATHE.split(text)
    # split mit zwei Gruppen: [text, anzeige, inline, text, anzeige, inline, …]
    aus = []
    for i in range(0, len(teile), 3):
        t = html.escape(teile[i], quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        t = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", _bild, t)
        t = re.sub(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)\)", _link, t)
        aus.append(t)
        if i + 2 < len(teile):
            if teile[i + 1] is not None:
                aus.append('<lp-formel anzeige>' + html.escape(teile[i + 1].strip(), quote=False) + '</lp-formel>')
            else:
                aus.append('<lp-formel>' + html.escape(teile[i + 2].strip(), quote=False) + '</lp-formel>')
    return "".join(aus)


def _liste(zeilen, geordnet):
    muster = r"^\d+\.\s+" if geordnet else r"^[-*]\s+"
    punkte = []
    for z in zeilen:
        if re.match(muster, z):
            punkte.append(re.sub(muster, "", z))
        elif punkte:
            punkte[-1] += " " + z.strip()
    tag = "ol" if geordnet else "ul"
    return f"<{tag}>" + "".join(f"<li>{_inline(p)}</li>" for p in punkte) + f"</{tag}>"


def block_zu_html(block, platzhalter=None, umbrueche=False):
    block = block.strip("\n")
    if not block.strip():
        return ""
    m = _PLATZHALTER.match(block.strip())
    if m:
        name = m.group(1)
        if platzhalter is None or name not in platzhalter:
            raise UnsicheresHTML(f"Unbekannter Platzhalter [[{name}]]")
        return platzhalter[name]
    if block.lstrip().startswith("<"):
        return saeubere_html(block)              # HTML-Block: geprüft neu geschrieben, Formeln ersetzt
    m = re.fullmatch(r"\$\$(.+?)\$\$", block.strip(), re.S)
    if m and "$$" not in m.group(1):
        return '<lp-formel anzeige>' + html.escape(m.group(1).strip(), quote=False) + '</lp-formel>'
    m = re.match(r"^(#{2,4})\s+(.*)$", block)
    if m and "\n" not in block:
        stufe = len(m.group(1))
        return f"<h{stufe}>{_inline(m.group(2))}</h{stufe}>"
    zeilen = block.split("\n")
    if all(re.match(r"^[-*]\s+", z) or z.startswith("  ") for z in zeilen):
        return _liste(zeilen, False)
    if all(re.match(r"^\d+\.\s+", z) or z.startswith("  ") for z in zeilen):
        return _liste(zeilen, True)
    if umbrueche:                                 # Zeilenumbruch im Absatz bleibt sichtbar (Anschriften)
        return "<p>" + "<br>".join(_inline(z.strip()) for z in zeilen) + "</p>"
    return "<p>" + _inline(" ".join(z.strip() for z in zeilen)) + "</p>"


def render(text, platzhalter=None, umbrueche=False):
    blocks = re.split(r"\n\s*\n", text.strip("\n"))
    teile = [block_zu_html(b, platzhalter, umbrueche) for b in blocks]
    return "\n".join(t for t in teile if t)


def platzhalter_in(text):
    """Namen aller Platzhalter-Blöcke [[name]] im Text, in Reihenfolge."""
    namen = []
    for b in re.split(r"\n\s*\n", text.strip("\n")):
        m = _PLATZHALTER.match(b.strip())
        if m:
            namen.append(m.group(1))
    return namen


def abschnitte(text):
    """Teilt den Text an '## Titel'-Zeilen. Gibt [(titel, markdown), …] zurück."""
    teile = re.split(r"(?m)^## +(.+)$", text)
    # teile = [vorspann, titel1, text1, titel2, text2, …]
    return [(teile[i].strip(), teile[i + 1]) for i in range(1, len(teile) - 1, 2)]
