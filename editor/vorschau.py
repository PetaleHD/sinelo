"""Vorschau im echten Sinelo-Design: gleiche Vorlagen, gleiches CSS, gleiche Bausteine wie build.py.

Die Vorschau ist eine eigene Route (/vorschau/<id>/) und völlig vom Editor getrennt:
  - Antwort mit CSP "sandbox allow-scripts": das Dokument hat einen undurchsichtigen Ursprung (auch im neuen Tab),
    kann also weder das DOM des Editors noch dessen Schnittstellen mit den Zugangsdaten erreichen.
  - Weil ein solches Dokument hinter Cloudflare Access keine Dateien nachladen kann (keine Cookies), ist die Seite
    in sich geschlossen: CSS als <style>, Schriften und Bilder als data:, die Skripte der Seite (static/js, KaTeX,
    widget.js) als <script>-Blöcke. Die CSP erlaubt genau diese Blöcke über ihre SHA-256-Prüfsummen, keine anderen;
    Text aus dem Editor kann also auch so kein Skript einschleusen. connect-src, worker-src und form-action sind 'none'.
"""
import base64
import hashlib
import json
import re
import secrets
import threading
import time
from pathlib import Path

import build
import rechtliches
import seiten
from tools import tokens_css

from .speicher import Eingabefehler

LEBENSDAUER = 30 * 60
MAX_EINTRAEGE = 12
UPLOAD = re.compile(r"/static/img/uploads/([a-z0-9][a-z0-9-]{0,62}\.(?:png|jpg|webp|svg))")
PLATZHALTER_CSP = "__SINELO_VORSCHAU_CSP__"
BILDTYP = {".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml"}


def _sha(text):
    return "'sha256-" + base64.b64encode(hashlib.sha256(text.encode()).digest()).decode() + "'"


def _data(pfad, typ):
    return f"data:{typ};base64," + base64.b64encode(Path(pfad).read_bytes()).decode()


class Vorschau:
    def __init__(self, repo):
        self.repo = repo
        self.wurzel = repo.wurzel
        self.env = build.umgebung()
        self._ablage = {}          # id -> (zeit, wer, html, csp)
        self._sperre = threading.Lock()
        self._buendel = None
        self._buendel_stand = None

    # ---------- Bündel: CSS, Skripte, Bilder der Seite ----------

    def _stand(self):
        """Änderungsstand der Quelldateien (neu bündeln, wenn sich etwas ändert)."""
        w = self.wurzel
        dateien = [w / "tokens.json", w / "static/css/site.css", w / "vendor/katex/katex.min.css",
                   w / "vendor/katex/katex.min.js"] + sorted((w / "static/js").glob("*.js"))
        return tuple((str(p), p.stat().st_mtime_ns) for p in dateien if p.exists())

    def buendel(self):
        stand = self._stand()
        if self._buendel is not None and self._buendel_stand == stand:
            return self._buendel
        w = self.wurzel
        tokens = json.loads((w / "tokens.json").read_text(encoding="utf-8"))
        fonts = re.sub(r"url\(/static/fonts/([A-Za-z0-9_.-]+\.woff2)\)",
                       lambda m: f"url({_data(w / 'vendor/fonts' / m.group(1), 'font/woff2')})", build.fonts_css())
        katex = build.katex_css((w / "vendor/katex/katex.min.css").read_text(encoding="utf-8"))
        katex = re.sub(r"url\(fonts/([A-Za-z0-9_.-]+\.woff2)\)",
                       lambda m: f"url({_data(w / 'vendor/katex/fonts' / m.group(1), 'font/woff2')})", katex)
        css = {
            "/static/css/fonts.css": fonts,
            "/static/css/tokens.css": tokens_css.erzeuge(tokens),
            "/static/vendor/katex/katex.min.css": katex,
            "/static/css/site.css": (w / "static/css/site.css").read_text(encoding="utf-8"),
        }
        js = {f"/static/js/{p.name}": p.read_text(encoding="utf-8") for p in sorted((w / "static/js").glob("*.js"))}
        js["/static/vendor/katex/katex.min.js"] = (w / "vendor/katex/katex.min.js").read_text(encoding="utf-8")
        for name, text in list(css.items()) + list(js.items()):
            if re.search(r"</(script|style)", text, re.I):
                raise RuntimeError(f"{name} enthält ein schließendes Tag und lässt sich nicht einbetten")
        bilder = {f"/static/img/{p.name}": _data(p, BILDTYP[p.suffix])
                  for p in sorted((w / "static/img").glob("*")) if p.suffix in (".png", ".svg") and p.is_file()}
        self._buendel = {"css": css, "js": js, "bilder": bilder}
        self._buendel_stand = stand
        return self._buendel

    def _bild(self, pfad, bilder):
        if pfad in bilder:
            return bilder[pfad]
        m = UPLOAD.fullmatch(pfad)
        if m:
            p = self.wurzel / "static/img/uploads" / m.group(1)
            if p.is_file() and not p.is_symlink():
                return _data(p, BILDTYP[p.suffix])
        return None

    def eigenstaendig(self, html, widget_ordner):
        """Macht aus einer gebauten Seite eine in sich geschlossene; gibt (html, csp) zurück."""
        b = self.buendel()
        skripte = []

        def stil(m):
            text = b["css"].get(m.group(1))
            if text is None:
                return ""
            return f"<style>{text}</style>"

        def skript(m):
            url = m.group(1)
            text = b["js"].get(url)
            w = re.fullmatch(r"/artefakte/([a-z0-9-]+)/([a-z0-9-]+)/widget\.js", url)
            if text is None and w and widget_ordner is not None and (widget_ordner / "widget.js").is_file():
                text = (widget_ordner / "widget.js").read_text(encoding="utf-8")
                if re.search(r"</script", text, re.I):
                    text = None
            if text is not None:
                skripte.append(text)
            return ""

        def bild(m):
            daten = self._bild(m.group(2), b["bilder"])
            return f'{m.group(1)}"{daten}"' if daten else f'{m.group(1)}""'

        html = re.sub(r'<link rel="stylesheet" href="([^"]+)">\n?', stil, html)
        html = re.sub(r'<link rel="(?:manifest|icon|apple-touch-icon)"[^>]*>\n?', "", html)
        html = re.sub(r'<script defer src="([^"]+)"></script>\n?', skript, html)
        html = re.sub(r'(<img\b[^>]*?\bsrc=)"([^"]+)"', bild, html)
        # Skripte ans Ende von <body>: gleiche Reihenfolge und Wirkung wie "defer"
        bloecke = "".join(f"<script>{s}</script>\n" for s in skripte)
        html = html.replace("</body>", bloecke + "</body>", 1)
        stile = re.findall(r"<style>(.*?)</style>", html, re.S)
        csp = ("default-src 'none'; script-src " + " ".join(_sha(s) for s in skripte) +
               "; style-src " + " ".join(_sha(s) for s in stile) +
               "; img-src data:; font-src data:; connect-src 'none'; worker-src 'none'; manifest-src 'none'; "
               "object-src 'none'; base-uri 'none'; form-action 'none'")
        # gleiche CSP auch im <meta> der Seite (dort ohne sandbox/frame-ancestors, die gehen nur als HTTP-Kopf)
        html = html.replace(PLATZHALTER_CSP, csp, 1)
        return html, csp

    # ---------- Seiten ----------

    def _seite(self, meta, teile):
        module = build.lade_module(self.wurzel)
        build.module_mit_aufwand(module, build.lade_artefakte(self.wurzel))
        basis = build.basisdaten(module, wurzel=self.wurzel)
        html = build.thema_seite(self.env, basis, meta, module, teile=teile, csp=PLATZHALTER_CSP)
        if html.count(PLATZHALTER_CSP) != 1:
            raise RuntimeError("CSP-Platzhalter nicht eindeutig")
        return self.eigenstaendig(html, meta["_ordner"])

    def erstelle_seite(self, name, daten, wer):
        """Rendert eine feste oder freie Seite aus ungespeicherten Daten (Text, Angaben, Fuß); gibt die Kennung zurück."""
        if not isinstance(name, str) or name not in self.repo._seiten_namen():
            raise Eingabefehler("Unbekannte Seite")
        daten = dict(daten)
        daten["seiten"] = {name: {"kopf": daten.get("kopf", {}), "text": daten.get("text", "")}}
        daten.pop("kopf", None)
        daten.pop("text", None)
        neu = self.repo.seiten_pruefe(daten)
        try:
            recht = neu.get("recht") or rechtliches.lade(self.wurzel)
            allgemein = neu.get("allgemein") or seiten.lade_allgemein(self.wurzel)
            alle = seiten.lade_alle(self.wurzel)
        except (seiten.Datenfehler, ValueError) as e:
            raise Eingabefehler(str(e))
        alle.update(neu["seiten"])
        module = build.lade_module(self.wurzel)
        build.module_mit_aufwand(module, build.lade_artefakte(self.wurzel))
        basis = build.basisdaten(module, allgemein=allgemein, fuss=seiten.lade_fuss(self.wurzel, alle, allgemein))
        html = build.seite_rendern(self.env, basis, name, neu["seiten"][name], recht, csp=PLATZHALTER_CSP)
        if html.count(PLATZHALTER_CSP) != 1:
            raise RuntimeError("CSP-Platzhalter nicht eindeutig")
        return self._ablegen(wer, *self.eigenstaendig(html, None))

    def _ablegen(self, wer, html, csp):
        kennung = secrets.token_urlsafe(18)
        with self._sperre:
            jetzt = time.time()
            for k in [k for k, e in self._ablage.items() if jetzt - e[0] > LEBENSDAUER]:
                del self._ablage[k]
            while len(self._ablage) >= MAX_EINTRAEGE:
                del self._ablage[min(self._ablage, key=lambda k: self._ablage[k][0])]
            self._ablage[kennung] = (jetzt, wer, html, csp)
        return kennung

    def erstelle(self, modul, thema, teile, wer):
        """Rendert ungespeicherte Teile; gibt die Kennung der Vorschau zurück."""
        neu = self.repo.pruefe_teile(modul, thema, teile)
        html, csp = self._seite(neu["meta"], neu)
        return self._ablegen(wer, html, csp)

    def hole(self, kennung, wer):
        """(html, csp) oder None."""
        with self._sperre:
            eintrag = self._ablage.get(kennung)
        if not eintrag or time.time() - eintrag[0] > LEBENSDAUER or eintrag[1] != wer:
            return None
        return eintrag[2], eintrag[3]

    def gespeichert(self, modul, thema):
        o = self.repo.ordner(modul, thema)
        meta = json.loads((o / "artefakt.json").read_text(encoding="utf-8"))
        meta["_ordner"] = o
        return self._seite(meta, None)

    # ---------- Dateien für die Editor-Oberfläche (Logo, Schriften, Tokens) und Bildvorschau ----------

    def datei(self, pfad):
        """URL-Pfad -> (bytes, typ) oder None. Nur feste Namen, nie beliebige Pfade."""
        w = self.wurzel
        if pfad == "/static/css/tokens.css":
            tokens = json.loads((w / "tokens.json").read_text(encoding="utf-8"))
            return tokens_css.erzeuge(tokens).encode(), "text/css; charset=utf-8"
        if pfad == "/static/css/fonts.css":
            return build.fonts_css().encode(), "text/css; charset=utf-8"
        m = re.fullmatch(r"/static/fonts/([a-z0-9-]{1,80}\.woff2)", pfad)
        if m:
            return self._lies(w / "vendor/fonts", m.group(1), "font/woff2")
        m = re.fullmatch(r"/static/img/(sinelo-(?:logo|symbol)[a-z0-9-]{0,30}\.svg)", pfad)
        if m:
            return self._lies(w / "static/img", m.group(1), "image/svg+xml")
        m = UPLOAD.fullmatch(pfad)
        if m:
            return self._lies(w / "static/img/uploads", m.group(1), BILDTYP[Path(m.group(1)).suffix])
        return None

    @staticmethod
    def _lies(ordner, name, typ):
        p = Path(ordner) / name
        try:
            echt = p.resolve(strict=True)
        except OSError:
            return None
        if echt.parent != Path(ordner).resolve() or not echt.is_file():
            return None
        return echt.read_bytes(), typ
