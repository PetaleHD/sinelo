"""Kleiner Markdown-Umsetzer für Artefakt-Inhalte (ohne Fremdbibliothek).

Unterstützt: Überschriften (## bis ####), Absätze, Listen (- und 1.), **fett**, *kursiv*, `code`,
[Text](URL), $formel$ und $$formel$$ (werden zu <lp-formel>) sowie rohe HTML-Blöcke,
die mit "<" beginnen (zum Beispiel <lp-schritt …>, <table>, <div>). Blöcke trennt eine Leerzeile.
"""
import html
import re

_MATHE = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$", re.S)


def _mathe_ersetzen(text):
    """TeX durch <lp-formel> ersetzen; Anführungszeichen und Spitzklammern im TeX werden maskiert."""
    def ersatz(m):
        if m.group(1) is not None:
            return '<lp-formel anzeige>' + html.escape(m.group(1).strip(), quote=False) + '</lp-formel>'
        return '<lp-formel>' + html.escape(m.group(2).strip(), quote=False) + '</lp-formel>'
    return _MATHE.sub(ersatz, text)


def _inline(text):
    """Inline-Markdown; die <lp-formel>-Stücke bleiben unangetastet."""
    teile = re.split(r"(<lp-formel[^>]*>.*?</lp-formel>)", text, flags=re.S)
    aus = []
    for teil in teile:
        if teil.startswith("<lp-formel"):
            aus.append(teil)
            continue
        t = html.escape(teil, quote=False)
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
        aus.append(t)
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


def block_zu_html(block):
    block = block.strip("\n")
    if not block.strip():
        return ""
    if block.lstrip().startswith("<") and not block.lstrip().startswith("<lp-formel"):
        return _mathe_ersetzen(block)           # roher HTML-Block, nur Formeln ersetzen
    block = _mathe_ersetzen(block)
    if block.startswith("<lp-formel anzeige>") and block.endswith("</lp-formel>") and block.count("<lp-formel") == 1:
        return block
    m = re.match(r"^(#{2,4})\s+(.*)$", block)
    if m and "\n" not in block:
        stufe = len(m.group(1))
        return f"<h{stufe}>{_inline(m.group(2))}</h{stufe}>"
    zeilen = block.split("\n")
    if all(re.match(r"^[-*]\s+", z) or z.startswith("  ") for z in zeilen):
        return _liste(zeilen, False)
    if all(re.match(r"^\d+\.\s+", z) or z.startswith("  ") for z in zeilen):
        return _liste(zeilen, True)
    return "<p>" + _inline(" ".join(z.strip() for z in zeilen)) + "</p>"


def render(text):
    blocks = re.split(r"\n\s*\n", text.strip("\n"))
    teile = [block_zu_html(b) for b in blocks]
    return "\n".join(t for t in teile if t)


def abschnitte(text):
    """Teilt den Text an '## Titel'-Zeilen. Gibt [(titel, markdown), …] zurück."""
    teile = re.split(r"(?m)^## +(.+)$", text)
    # teile = [vorspann, titel1, text1, titel2, text2, …]
    return [(teile[i].strip(), teile[i + 1]) for i in range(1, len(teile) - 1, 2)]
