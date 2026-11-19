"""Vorschau im echten Sinelo-Design: gleiche Vorlagen, gleiches CSS, gleiche Bausteine wie build.py.

Die Vorschau ist eine eigene Route (/vorschau/<id>/) mit der CSP der Seite, zusätzlich ohne Service Worker
und ohne Verbindungen (connect-src 'none'), damit Skripte der Vorschau keine Editor-Schnittstellen
aufrufen können; einbettbar nur in den Editor selbst (frame-ancestors 'self').
Die Dateien unter /static/ und /artefakte/ werden direkt aus dem Repo geliefert (wie build.py sie erzeugt).
"""
import json
import re
import secrets
import threading
import time
from pathlib import Path

import build
from tools import tokens_css

VORSCHAU_CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
                "connect-src 'none'; manifest-src 'none'; worker-src 'none'; object-src 'none'; base-uri 'none'; "
                "form-action 'none'")
LEBENSDAUER = 30 * 60
MAX_EINTRAEGE = 40

TYPEN = {".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".woff2": "font/woff2",
         ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".svg": "image/svg+xml"}
_DATEI = r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,100}"


class Vorschau:
    def __init__(self, repo):
        self.repo = repo
        self.wurzel = repo.wurzel
        self.env = build.umgebung()
        self._ablage = {}          # id -> (zeit, wer, html)
        self._sperre = threading.Lock()

    # ---------- Seiten ----------

    def _html(self, meta, teile):
        module = build.lade_module(self.wurzel)
        build.module_mit_aufwand(module, build.lade_artefakte(self.wurzel))
        basis = build.basisdaten(module)
        return build.thema_seite(self.env, basis, meta, module, teile=teile, csp=VORSCHAU_CSP)

    def erstelle(self, modul, thema, teile, wer):
        """Rendert ungespeicherte Teile; gibt die Kennung der Vorschau zurück."""
        neu = self.repo.pruefe_teile(modul, thema, teile)
        html = self._html(neu["meta"], neu)
        kennung = secrets.token_urlsafe(18)
        with self._sperre:
            jetzt = time.time()
            for k in [k for k, (t, _, _) in self._ablage.items() if jetzt - t > LEBENSDAUER]:
                del self._ablage[k]
            while len(self._ablage) >= MAX_EINTRAEGE:
                del self._ablage[min(self._ablage, key=lambda k: self._ablage[k][0])]
            self._ablage[kennung] = (jetzt, wer, html)
        return kennung

    def hole(self, kennung, wer):
        with self._sperre:
            eintrag = self._ablage.get(kennung)
        if not eintrag or time.time() - eintrag[0] > LEBENSDAUER or eintrag[1] != wer:
            return None
        return eintrag[2]

    def gespeichert(self, modul, thema):
        o = self.repo.ordner(modul, thema)
        meta = json.loads((o / "artefakt.json").read_text(encoding="utf-8"))
        meta["_ordner"] = o
        return self._html(meta, None)

    # ---------- Dateien der Seite ----------

    def datei(self, pfad):
        """URL-Pfad -> (bytes, typ) oder None. Nur feste Muster, nie beliebige Pfade."""
        w = self.wurzel
        if pfad == "/static/css/tokens.css":
            tokens = json.loads((w / "tokens.json").read_text(encoding="utf-8"))
            return tokens_css.erzeuge(tokens).encode(), TYPEN[".css"]
        if pfad == "/static/css/fonts.css":
            return build.fonts_css().encode(), TYPEN[".css"]
        if pfad == "/static/vendor/katex/katex.min.css":
            roh = (w / "vendor/katex/katex.min.css").read_text(encoding="utf-8")
            return build.katex_css(roh).encode(), TYPEN[".css"]
        regeln = (
            (r"/static/css/(site\.css)", w / "static/css"),
            (rf"/static/js/({_DATEI}\.js)", w / "static/js"),
            (rf"/static/fonts/({_DATEI}\.woff2)", w / "vendor/fonts"),
            (r"/static/vendor/katex/(katex\.min\.js)", w / "vendor/katex"),
            (rf"/static/vendor/katex/fonts/({_DATEI}\.woff2)", w / "vendor/katex/fonts"),
            (rf"/static/img/({_DATEI}\.(?:png|svg))", w / "static/img"),
            (r"/static/img/uploads/([a-z0-9][a-z0-9-]{0,62}\.(?:png|jpg|webp|svg))", w / "static/img/uploads"),
        )
        for muster, ordner in regeln:
            m = re.fullmatch(muster, pfad)
            if m:
                return self._lies(ordner, m.group(1))
        m = re.fullmatch(r"/artefakte/([a-z0-9-]{1,50})/([a-z0-9-]{1,50})/widget\.js", pfad)
        if m:
            try:
                o = self.repo.ordner(m.group(1), m.group(2))
            except ValueError:
                return None
            return self._lies(o, "widget.js")
        return None

    @staticmethod
    def _lies(ordner, name):
        if ".." in name or "/" in name:
            return None
        p = Path(ordner) / name
        try:
            echt = p.resolve(strict=True)
        except OSError:
            return None
        if echt.parent != Path(ordner).resolve() or not echt.is_file():
            return None
        endung = echt.suffix
        if endung not in TYPEN:
            return None
        return echt.read_bytes(), TYPEN[endung]
