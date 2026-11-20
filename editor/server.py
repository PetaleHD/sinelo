#!/usr/bin/env python3
"""Sinelo-Editor: Web-Oberfläche zum Bearbeiten der Artefakte, Speichern als Git-Commit, Veröffentlichen.

Läuft als admin auf 127.0.0.1:8096 (systemd: deploy/sinelo-editor.service), öffentlich nur über den
Cloudflare-Tunnel unter sinelo-editor.board-doctor.dev mit Cloudflare Access davor.

Sicherheit (Reihenfolge je Anfrage):
  1. Host-Header muss erlaubt sein (konfig "hosts"), sonst 421.
  2. Gültiges Cf-Access-Jwt-Assertion (RS256, Team, AUD aus Datei, optional E-Mail-Liste), sonst 401/503.
     Ohne Token wird nichts ausgeliefert, auch keine statischen Dateien.
  3. Schreiben (POST): Origin = konfig "herkunft", Sec-Fetch-Site same-origin (falls gesendet),
     Content-Type application/json, CSRF-Token im Kopf X-Sinelo-Csrf, Größenlimit.
  Antworten: CSP ohne Inline-Skripte, frame-ancestors 'none' (Vorschau: 'self'), nosniff, no-store.

Aufruf: python3 -m editor.server   (aus ~/sinelo; Einstellungen siehe editor/konfig.py)
"""
import base64
import binascii
import html
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ORDNER = Path(__file__).resolve().parent
sys.path.insert(0, str(ORDNER.parent))

import artefakt_daten  # noqa: E402
import mini_md  # noqa: E402
import rechtliches  # noqa: E402
import seiten  # noqa: E402

from editor import konfig as konfig_modul  # noqa: E402
from editor import bilder  # noqa: E402
from editor.speicher import Eingabefehler, Konflikt, Repo  # noqa: E402
from editor.veroeffentlichen import Veroeffentlicher  # noqa: E402
from editor.vorschau import Vorschau  # noqa: E402
from editor.zugang import Zugang  # noqa: E402

MAX_JSON = 1024 * 1024
EDITOR_CSP = ("default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
              "connect-src 'self'; frame-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; "
              "frame-ancestors 'none'")
DATEN_CSP = "default-src 'none'; frame-ancestors 'none'; sandbox"
EDITOR_DATEIEN = {"editor.js": "text/javascript; charset=utf-8", "editor.css": "text/css; charset=utf-8"}
FELD_SCHLUESSEL = ("name", "beschriftung", "max", "mehrzeilig", "pflicht")
SEITE = r"/api/seite/([a-z0-9-]{1,50})/([a-z0-9-]{1,50})"


class App:
    """Bündelt Einstellungen und Dienste; ein Objekt pro Server (Tests bauen eigene)."""

    def __init__(self, konfig, zugang=None, veroeffentlicher=None):
        self.konfig = konfig
        self.zugang = zugang or Zugang(konfig)
        self.repo = Repo(konfig)
        self.vorschau = Vorschau(self.repo)
        self.veroeffentlicher = veroeffentlicher or Veroeffentlicher(konfig, self.repo)
        self.hosts = {h.lower() for h in konfig["hosts"]}
        self.max_upload = int(konfig["max_bild_bytes"]) * 4 // 3 + 64 * 1024


class Anfrage(BaseHTTPRequestHandler):
    server_version = "sinelo-editor"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = 60                                   # gegen hängende Verbindungen

    @property
    def app(self):
        return self.server.app

    # ---------- Antworten ----------

    def sende(self, code, body, typ, csp=DATEN_CSP, rahmen="DENY", extra=None):
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", csp)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", rahmen)
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Opener-Policy", "same-origin")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=()")
        self.send_header("X-Robots-Tag", "noindex, nofollow")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def json(self, code, daten):
        self.sende(code, json.dumps(daten, ensure_ascii=False).encode(), "application/json; charset=utf-8")

    def fehler(self, code, text):
        # Bei Fehlern Verbindung schließen: ein ungelesener Rumpf darf nicht als nächste Anfrage gelten
        self.close_connection = True
        self.sende(code, json.dumps({"fehler": text}, ensure_ascii=False).encode(), "application/json; charset=utf-8",
                   extra={"Connection": "close"})

    def log_message(self, fmt, *args):
        # keine Tokens oder Inhalte ins Protokoll, nur Methode, Pfad ohne Abfrage, Code
        sys.stderr.write("%s %s\n" % (self.command, (fmt % args)[:200]))

    def log_request(self, code="-", size="-"):
        sys.stderr.write(f"{self.command} {self.path.split('?', 1)[0][:120]} {code}\n")

    # ---------- Zugang ----------

    def host_ok(self):
        host = (self.headers.get("Host") or "").strip().lower()
        if host not in self.app.hosts:
            self.fehler(421, "Unbekannter Host")
            return False
        return True

    def anmelden(self):
        """Gibt die Claims zurück oder antwortet selbst und gibt None."""
        if not self.host_ok():
            return None
        if not self.app.zugang.aud():
            self.fehler(503, "Cloudflare Access ist noch nicht eingerichtet (access.aud fehlt)")
            return None
        claims = self.app.zugang.pruefe(self.headers.get("Cf-Access-Jwt-Assertion"))
        if claims is None:
            self.fehler(401, "Nicht angemeldet, bitte die Seite neu laden")
            return None
        return claims

    def schreiben_erlaubt(self, claims):
        """Herkunft, Fetch-Metadaten, Inhaltstyp und CSRF-Token für Schreibzugriffe."""
        if self.headers.get("Origin") != self.app.konfig["herkunft"]:
            return "Herkunft nicht erlaubt"
        sfs = self.headers.get("Sec-Fetch-Site")
        if sfs is not None and sfs != "same-origin":
            return "Herkunft nicht erlaubt"
        if (self.headers.get("Content-Type") or "").split(";")[0].strip().lower() != "application/json":
            return "Nur JSON"
        if not self.app.zugang.csrf_ok(claims, self.headers.get("X-Sinelo-Csrf")):
            return "Sitzung abgelaufen, bitte die Seite neu laden"
        return None

    def lies_json(self, grenze):
        if self.headers.get("Transfer-Encoding"):
            self.fehler(411, "Länge fehlt")
            return None
        try:
            laenge = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self.fehler(411, "Länge fehlt")
            return None
        if not 0 < laenge <= grenze:
            self.fehler(413, "Anfrage zu groß")
            return None
        try:
            daten = json.loads(self.rfile.read(laenge).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            self.fehler(400, "Ungültiges JSON")
            return None
        if not isinstance(daten, dict):
            self.fehler(400, "Objekt erwartet")
            return None
        return daten

    # ---------- GET ----------

    def do_HEAD(self):
        self.fehler(405, "Nicht erlaubt")

    def do_PUT(self):
        self.fehler(405, "Nicht erlaubt")

    do_DELETE = do_PATCH = do_OPTIONS = do_PUT

    def do_GET(self):
        claims = self.anmelden()
        if claims is None:
            return
        pfad = self.path.split("?", 1)[0]
        try:
            self._get(pfad, claims)
        except Eingabefehler as e:
            self.fehler(400, str(e))
        except Exception as e:
            print(f"Fehler bei GET {pfad[:100]}: {type(e).__name__}: {e}", file=sys.stderr)
            self.fehler(500, "Interner Fehler")

    def _get(self, pfad, claims):
        app = self.app
        if pfad == "/":
            seite = (ORDNER / "static/index.html").read_text(encoding="utf-8")
            seite = seite.replace("{{CSRF}}", app.zugang.csrf_token(claims))
            seite = seite.replace("{{EMAIL}}", html.escape(str(claims.get("email", "")), quote=True))
            return self.sende(200, seite.encode(), "text/html; charset=utf-8", csp=EDITOR_CSP)
        m = re.fullmatch(r"/_editor/([a-z]+\.(?:js|css))", pfad)
        if m and m.group(1) in EDITOR_DATEIEN:
            return self.sende(200, (ORDNER / "static" / m.group(1)).read_bytes(), EDITOR_DATEIEN[m.group(1)])
        if pfad == "/api/uebersicht":
            return self.json(200, {"module": app.repo.uebersicht()["module"], "module_stand": app.repo.module_stand(),
                                   "bilder": app.repo.bilder(), "zweig": app.repo.aktueller_zweig(),
                                   "zweig_soll": app.konfig["zweig"],
                                   "entwuerfe_veroeffentlichen": app.konfig["entwuerfe_veroeffentlichen"],
                                   "status": artefakt_daten.STATUS, "email": claims.get("email", "")})
        m = re.fullmatch(SEITE, pfad)
        if m:
            d = app.repo.lade(*m.groups())
            return self.json(200, d)
        m = re.fullmatch(SEITE + "/verlauf", pfad)
        if m:
            return self.json(200, {"verlauf": app.repo.verlauf(*m.groups())})
        m = re.fullmatch(SEITE + r"/stand/([0-9a-f]{7,40})", pfad)
        if m:
            return self.json(200, app.repo.stand_von(m.group(1), m.group(2), m.group(3)))
        if pfad == "/api/seiten":
            d = app.repo.seiten_lade()
            d["felder"] = {"impressum": [dict(zip(FELD_SCHLUESSEL, f)) for f in rechtliches.FELDER_IMPRESSUM],
                           "datenschutz": [dict(zip(FELD_SCHLUESSEL, f)) for f in rechtliches.FELDER_DATENSCHUTZ]}
            d["kopf_felder"] = [dict(zip(("name", "beschriftung", "max", "pflicht"), f)) for f in seiten.KOPF_FELDER]
            d["text_max"] = seiten.TEXT_MAX
            d["variablen"] = list(rechtliches.VARIABLEN)
            d["platzhalter"] = {n: list(i.get("platzhalter", ())) for n, i in seiten.FEST.items()}
            return self.json(200, d)
        if pfad == "/api/veroeffentlichen":
            return self.json(200, app.veroeffentlicher.zustand())
        m = re.fullmatch(r"/vorschau/([A-Za-z0-9_-]{20,40})/", pfad)
        if m:
            seite = app.vorschau.hole(m.group(1), claims.get("email") or claims.get("sub"))
            if seite is None:
                return self.fehler(404, "Vorschau abgelaufen, bitte neu erzeugen")
            return self.vorschau_senden(*seite)
        m = re.fullmatch(r"/vorschau/gespeichert/([a-z0-9-]{1,50})/([a-z0-9-]{1,50})/", pfad)
        if m:
            try:
                seite = app.vorschau.gespeichert(*m.groups())
            except (artefakt_daten.Datenfehler, mini_md.UnsicheresHTML) as e:
                return self.fehler(400, str(e))
            return self.vorschau_senden(*seite)
        datei = app.vorschau.datei(pfad)
        if datei:
            body, typ = datei
            csp = DATEN_CSP if typ.startswith("image/") else "default-src 'none'; frame-ancestors 'none'"
            return self.sende(200, body, typ, csp=csp)
        self.fehler(404, "Unbekannte Adresse")

    def vorschau_senden(self, seite, csp):
        """Vorschau: eigener, undurchsichtiger Ursprung (sandbox ohne allow-same-origin), nur im Editor einbettbar."""
        return self.sende(200, seite.encode(), "text/html; charset=utf-8",
                          csp=csp + "; frame-ancestors 'self'; sandbox allow-scripts", rahmen="SAMEORIGIN")

    # ---------- POST ----------

    def do_POST(self):
        claims = self.anmelden()
        if claims is None:
            return
        grund = self.schreiben_erlaubt(claims)
        if grund:
            return self.fehler(403, grund)
        pfad = self.path.split("?", 1)[0]
        grenze = self.app.max_upload if pfad == "/api/bild" else MAX_JSON
        daten = self.lies_json(grenze)
        if daten is None:
            return
        try:
            self._post(pfad, daten, claims)
        except (Eingabefehler, bilder.Bildfehler, artefakt_daten.Datenfehler, mini_md.UnsicheresHTML) as e:
            self.fehler(400, str(e))
        except Konflikt as e:
            self.fehler(409, str(e))
        except Exception as e:
            print(f"Fehler bei POST {pfad[:100]}: {type(e).__name__}: {e}", file=sys.stderr)
            self.fehler(500, "Interner Fehler")

    def _post(self, pfad, daten, claims):
        app = self.app
        wer = {"email": claims.get("email")} if claims.get("email") else None
        m = re.fullmatch(SEITE + r"/(speichern|pruefen|vorschau|zuruecksetzen)", pfad)
        if m:
            modul, thema, aktion = m.groups()
            if aktion == "speichern":
                return self.json(200, app.repo.speichere(modul, thema, daten, wer))
            if aktion == "pruefen":
                app.repo.pruefe_teile(modul, thema, daten)
                return self.json(200, {"ok": True})
            if aktion == "vorschau":
                kennung = app.vorschau.erstelle(modul, thema, daten, claims.get("email") or claims.get("sub"))
                return self.json(200, {"url": f"/vorschau/{kennung}/"})
            return self.json(200, app.repo.zuruecksetzen(modul, thema, daten.get("commit"), wer))
        if pfad == "/api/seiten/speichern":
            return self.json(200, app.repo.speichere_seiten(daten, wer))
        if pfad == "/api/seiten/pruefen":
            app.repo.seiten_pruefe(daten)
            return self.json(200, {"ok": True})
        if pfad == "/api/seiten/vorschau":
            kennung = app.vorschau.erstelle_seite(daten.get("seite"), {k: v for k, v in daten.items() if k != "seite"},
                                                  claims.get("email") or claims.get("sub"))
            return self.json(200, {"url": f"/vorschau/{kennung}/"})
        if pfad == "/api/seiten/neu":
            return self.json(200, app.repo.neue_freie_seite(daten, wer))
        if pfad == "/api/module":
            return self.json(200, app.repo.speichere_module({"module": daten.get("module")}, wer, daten.get("stand")))
        if pfad == "/api/modul/neu":
            return self.json(200, app.repo.neues_modul(daten, wer))
        if pfad == "/api/seite/neu":
            return self.json(200, app.repo.neue_seite(daten, wer))
        if pfad == "/api/bild":
            try:
                roh = base64.b64decode(str(daten.get("daten", "")), validate=True)
            except (binascii.Error, ValueError):
                raise Eingabefehler("Bilddaten ungültig")
            return self.json(200, app.repo.bild_hochladen(str(daten.get("name", ""))[:200], roh, wer))
        if pfad == "/api/veroeffentlichen":
            if not app.veroeffentlicher.starte(claims.get("email")):
                return self.fehler(409, "Veröffentlichen läuft schon")
            return self.json(202, app.veroeffentlicher.zustand())
        self.fehler(404, "Unbekannte Adresse")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, adresse, app):
        self.app = app
        super().__init__(adresse, Anfrage)


def main():
    k = konfig_modul.lade()
    app = App(k)
    if not app.zugang.aud():
        print("Warnung: access.aud fehlt, alle Anfragen werden mit 503 abgelehnt", file=sys.stderr)
    print(f"Sinelo-Editor auf http://127.0.0.1:{k['port']} (Repo {k['repo']}, Zweig {k['zweig']})", file=sys.stderr)
    Server(("127.0.0.1", int(k["port"])), app).serve_forever()


if __name__ == "__main__":
    main()
