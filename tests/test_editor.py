"""Editor: Anmeldung über Cloudflare Access, CSRF/Herkunft, Pfade, Bilder, Speichern als Commit, Veröffentlichen.

Alle Tests arbeiten auf einem Klon des Repos in tmp_path; das echte Repo und /var/www bleiben unberührt.
Tokens werden mit einem eigenen RSA-Schlüssel signiert, der Schlüsselabruf von Cloudflare ist ersetzt.
"""
import base64
import http.client
import json
import os
import re
import subprocess
import sys
import threading
import time

import jwt
import pytest

import rechtliches
import seiten
from cryptography.hazmat.primitives.asymmetric import rsa

from conftest import WURZEL
from editor import bilder
from editor import konfig as konfig_modul
from editor.server import App, Server
from editor.speicher import Eingabefehler, Konflikt, Repo
from editor.veroeffentlichen import Veroeffentlicher
from editor.zugang import Zugang

TEAM = "https://test-team.cloudflareaccess.com"
AUD = "a" * 64
EMAIL = "luis@example.org"
SCHLUESSEL = rsa.generate_private_key(public_exponent=65537, key_size=2048)
FREMD = rsa.generate_private_key(public_exponent=65537, key_size=2048)


class FalscheJwks:
    """Ersatz für PyJWKClient: liefert den Testschlüssel."""

    class _K:
        key = SCHLUESSEL.public_key()

    def get_signing_key_from_jwt(self, token):
        return self._K()


def token(**kw):
    jetzt = int(time.time())
    claims = {"aud": AUD, "iss": TEAM, "email": EMAIL, "sub": "id-1", "iat": jetzt, "exp": jetzt + 600}
    schluessel = kw.pop("schluessel", SCHLUESSEL)
    claims.update(kw)
    claims = {k: v for k, v in claims.items() if v is not None}
    return jwt.encode(claims, schluessel, algorithm="RS256")


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout


@pytest.fixture
def umgebung(tmp_path):
    """Klon des Repos, Konfiguration, laufender Server auf Zufallsport."""
    repo = tmp_path / "repo"
    subprocess.run(["git", "clone", "-q", str(WURZEL), str(repo)], check=True, capture_output=True)
    zweig = git(repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    aud = tmp_path / "access.aud"
    aud.write_text(AUD + "\n")
    ziel = tmp_path / "www"
    ziel.mkdir()
    k = dict(konfig_modul.STANDARD)
    k.update(team=TEAM, aud_datei=str(aud), repo=str(repo), zweig=zweig, ziel=str(ziel), erlaubte_emails=[EMAIL])
    app = App(k, zugang=Zugang(k, jwks=FalscheJwks()))
    server = Server(("127.0.0.1", 0), app)
    port = server.server_address[1]
    host = f"127.0.0.1:{port}"
    app.hosts = {host}
    app.konfig["herkunft"] = f"http://{host}"
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    class U:
        pass
    u = U()
    u.repo, u.app, u.port, u.host, u.ziel, u.aud = repo, app, port, host, ziel, aud
    u.herkunft = f"http://{host}"

    def anfrage(methode, pfad, body=None, kopf=None, mit_token=True, roh=None):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
        h = {"Host": host}
        if mit_token:
            h["Cf-Access-Jwt-Assertion"] = mit_token if isinstance(mit_token, str) else token()
        daten = None
        if body is not None:
            daten = json.dumps(body).encode()
            h.update({"Content-Type": "application/json", "Origin": u.herkunft, "X-Sinelo-Csrf": u.csrf()})
        if roh is not None:
            daten = roh
        h.update(kopf or {})
        h = {k: v for k, v in h.items() if v is not None}
        c.request(methode, pfad, body=daten, headers=h)
        r = c.getresponse()
        inhalt = r.read()
        c.close()
        return r.status, dict(r.getheaders()), inhalt

    def csrf():
        return app.zugang.csrf_token({"email": EMAIL})

    u.anfrage, u.csrf = anfrage, csrf
    yield u
    server.shutdown()
    server.server_close()


# ---------- Anmeldung ----------

@pytest.mark.parametrize("pfad", ["/", "/_editor/editor.js", "/static/css/site.css", "/static/js/lp-plot.js",
                                  "/api/uebersicht", "/static/img/sinelo-logo.svg", "/gibt-es-nicht"])
def test_ohne_token_nichts(umgebung, pfad):
    code, kopf, body = umgebung.anfrage("GET", pfad, mit_token=False)
    assert code == 401
    assert b"Nicht angemeldet" in body and b"<html" not in body


@pytest.mark.parametrize("falsch", [
    {"schluessel": FREMD},
    {"aud": "falsch"},
    {"iss": "https://anderes-team.cloudflareaccess.com"},
    {"exp": int(time.time()) - 3600},
    {"email": "fremd@example.org"},
    {"exp": None},
])
def test_falsches_token_abgelehnt(umgebung, falsch):
    code, _, body = umgebung.anfrage("GET", "/api/uebersicht", mit_token=token(**falsch))
    assert code == 401


def test_kaputtes_token_und_alg_none(umgebung):
    for t in ("abc", "a.b.c", jwt.encode({"aud": AUD, "iss": TEAM, "email": EMAIL}, key=None, algorithm="none")):
        assert umgebung.anfrage("GET", "/", mit_token=t)[0] == 401
    # HS256 mit dem öffentlichen Schlüssel als Geheimnis (Algorithmus-Verwechslung)
    from cryptography.hazmat.primitives import serialization
    pem = SCHLUESSEL.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo)
    try:
        t = jwt.encode({"aud": AUD, "iss": TEAM, "email": EMAIL, "exp": int(time.time()) + 600, "iat": int(time.time())},
                       pem, algorithm="HS256")
    except Exception:
        return                                   # PyJWT verweigert das schon beim Signieren
    assert umgebung.anfrage("GET", "/", mit_token=t)[0] == 401


def test_ohne_aud_datei_503(umgebung):
    umgebung.aud.unlink()
    code, _, body = umgebung.anfrage("GET", "/")
    assert code == 503


def test_gueltiges_token_und_sicherheitskoepfe(umgebung):
    code, kopf, body = umgebung.anfrage("GET", "/")
    assert code == 200
    html = body.decode()
    assert umgebung.csrf() in html and EMAIL in html
    assert "<script>" not in html and not re.search(r"<script(?![^>]*\bsrc=)", html)
    csp = kopf["Content-Security-Policy"]
    assert "script-src 'self'" in csp and "frame-ancestors 'none'" in csp and "unsafe-inline" not in csp
    assert kopf["X-Content-Type-Options"] == "nosniff" and kopf["Cache-Control"] == "no-store"
    assert kopf["X-Frame-Options"] == "DENY"
    for pfad in ("/_editor/editor.js", "/_editor/editor.css", "/static/css/tokens.css", "/static/css/fonts.css",
                 "/static/img/sinelo-logo.svg", "/static/fonts/nunito-sans-latin-400-normal.woff2"):
        assert umgebung.anfrage("GET", pfad)[0] == 200, pfad
    # Skripte der Seite gibt es nur eingebettet in der Vorschau, nicht als eigene Adressen im Editor-Ursprung
    for pfad in ("/static/js/lp-plot.js", "/static/vendor/katex/katex.min.js", "/artefakte/get/grundlagen/widget.js"):
        assert umgebung.anfrage("GET", pfad)[0] == 404, pfad


def test_falscher_host(umgebung):
    code, _, _ = umgebung.anfrage("GET", "/", kopf={"Host": "boese.example"})
    assert code == 421


# ---------- Schreiben: Herkunft, CSRF, JSON ----------

@pytest.mark.parametrize("kopf", [
    {"Origin": None},
    {"Origin": "https://boese.example"},
    {"Origin": "null"},
    {"X-Sinelo-Csrf": None},
    {"X-Sinelo-Csrf": "falsch"},
    {"Content-Type": "text/plain"},
    {"Content-Type": "application/x-www-form-urlencoded"},
    {"Sec-Fetch-Site": "cross-site"},
])
def test_schreiben_braucht_herkunft_csrf_json(umgebung, kopf):
    vorher = git(umgebung.repo, "rev-parse", "HEAD")
    code, _, body = umgebung.anfrage("POST", "/api/modul/neu", {"id": "testmodul", "titel": "T", "kurz": ""}, kopf=kopf)
    assert code == 403
    assert git(umgebung.repo, "rev-parse", "HEAD") == vorher


def test_csrf_an_person_gebunden(umgebung):
    anderes = umgebung.app.zugang.csrf_token({"email": "andere@example.org"})
    code, _, _ = umgebung.anfrage("POST", "/api/modul/neu", {"id": "x1", "titel": "T"}, kopf={"X-Sinelo-Csrf": anderes})
    assert code == 403


def test_groessenlimit_und_laenge(umgebung):
    code, _, _ = umgebung.anfrage("POST", "/api/modul/neu", {"id": "x", "titel": "y" * (1024 * 1024)})
    assert code == 413
    code, _, _ = umgebung.anfrage("POST", "/api/modul/neu", None, roh=b"{nicht json",
                                  kopf={"Content-Type": "application/json", "Origin": umgebung.herkunft,
                                        "X-Sinelo-Csrf": umgebung.csrf()})
    assert code == 400


def test_andere_methoden(umgebung):
    for m in ("PUT", "DELETE", "PATCH"):
        assert umgebung.anfrage(m, "/api/uebersicht")[0] == 405


# ---------- Pfade ----------

@pytest.mark.parametrize("pfad", [
    "/api/seite/../../etc/passwd", "/api/seite/get/..", "/api/seite/%2e%2e/x", "/static/js/../../build.py",
    "/static/js/..%2f..%2fbuild.py", "/static/img/uploads/../../../build.py", "/artefakte/get/../../build.py",
    "/artefakte/get/grundlagen/pruefung.py", "/static/css/../../tokens.json", "/_editor/../server.py",
    "/api/seite/GET/Grundlagen", "/static/fonts/../LICENSE-nunito-sans",
])
def test_pfad_traversal(umgebung, pfad):
    code, _, body = umgebung.anfrage("GET", pfad)
    assert code in (400, 404), pfad
    assert b"import" not in body and b"root:" not in body


def test_repo_namen_und_symlinks(umgebung):
    r = umgebung.app.repo
    for m, t in (("..", "x"), ("get", "../x"), ("get/x", "y"), ("", "x"), ("a" * 60, "x"), ("Get", "x"), ("get", "x\n")):
        with pytest.raises(Eingabefehler):
            r.ordner(m, t)
    with pytest.raises(Eingabefehler):
        r.bild_datei("../build.py")
    (umgebung.repo / "artefakte/get/link").symlink_to(umgebung.repo / "artefakte/regelungstechnik/pt1-sprungantwort")
    with pytest.raises(Eingabefehler):
        r.ordner("get", "link")
    (umgebung.repo / "artefakte/aussen").symlink_to(umgebung.repo.parent)
    with pytest.raises(Eingabefehler):
        r.ordner("aussen", "x", muss_existieren=False)


# ---------- Bilder ----------

GUTES_SVG = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><title>t</title><rect width="5" height="5" fill="#123456"/><use href="#a"/></svg>'


@pytest.mark.parametrize("svg", [
    b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><rect onclick="x()"/></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><use xlink:href="https://boese.example/a.svg#x"/></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><image href="https://boese.example/a.png"/></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><foreignObject><div xmlns="http://www.w3.org/1999/xhtml">x</div></foreignObject></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><a href="javascript:alert(1)"><rect/></a></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><set attributeName="href" to="javascript:alert(1)"/></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><style>@import url(https://boese.example/a.css);</style></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><rect style="fill:url(https://boese.example/x)"/></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><rect fill="url(https://boese.example/x#a)"/></svg>',
    b'<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "aaaa">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>',
    b'<svg><script>alert(1)</script></svg>',
    b'<svg xmlns="http://www.w3.org/2000/svg"><rect',
    b'<html><script>alert(1)</script></html>',
])
def test_svg_wird_abgelehnt(svg):
    with pytest.raises(bilder.Bildfehler):
        bilder.pruefe_bild(svg, 1024 * 1024)


def test_svg_sauber_neu_geschrieben():
    endung, daten = bilder.pruefe_bild(b'<?xml version="1.0"?><?xml-stylesheet href="https://boese.example/a.css"?>'
                                       b'<!-- k --><svg xmlns="http://www.w3.org/2000/svg"><rect width="1"/></svg>', 10000)
    assert endung == ".svg" and b"xml-stylesheet" not in daten and b"<!--" not in daten
    endung, daten = bilder.pruefe_bild(GUTES_SVG, 10000)
    assert endung == ".svg" and b"<rect" in daten


def test_bildtyp_am_inhalt_und_groesse():
    assert bilder.pruefe_bild(b"\x89PNG\r\n\x1a\n" + b"0" * 10, 100)[0] == ".png"
    assert bilder.pruefe_bild(b"\xff\xd8\xff\xe0" + b"0" * 10, 100)[0] == ".jpg"
    assert bilder.pruefe_bild(b"RIFF\x00\x00\x00\x00WEBPVP8 " + b"0" * 10, 100)[0] == ".webp"
    for falsch in (b"GIF89a....", b"<html>", b"%PDF-1.4", b""):
        with pytest.raises(bilder.Bildfehler):
            bilder.pruefe_bild(falsch, 100)
    with pytest.raises(bilder.Bildfehler):
        bilder.pruefe_bild(b"\x89PNG\r\n\x1a\n" + b"0" * 200, 100)


def test_dateinamen_bereinigt():
    assert bilder.bereinige_namen("../../Äpfel Öl ß.PNG") == "aepfel-oel-ss"
    assert bilder.bereinige_namen("..") == "bild"
    assert bilder.bereinige_namen("a" * 100 + ".svg") == "a" * 60
    assert bilder.bereinige_namen("x.svg\x00.png") == "x-svg"


def test_bild_hochladen_api(umgebung):
    png = b"\x89PNG\r\n\x1a\n" + os.urandom(64)
    code, _, body = umgebung.anfrage("POST", "/api/bild", {"name": "../Schaltung 1.png", "daten": base64.b64encode(png).decode()})
    assert code == 200, body
    r = json.loads(body)
    assert r["name"] == "schaltung-1.png" and r["pfad"] == "/static/img/uploads/schaltung-1.png"
    assert (umgebung.repo / "static/img/uploads/schaltung-1.png").read_bytes() == png
    assert "schaltung-1.png" in git(umgebung.repo, "show", "--stat", "HEAD")
    # zweites Bild gleichen Namens überschreibt nicht
    code, _, body = umgebung.anfrage("POST", "/api/bild", {"name": "Schaltung 1.png", "daten": base64.b64encode(png).decode()})
    assert json.loads(body)["name"] == "schaltung-1-2.png"
    code, kopf, body = umgebung.anfrage("GET", "/static/img/uploads/schaltung-1.png")
    assert code == 200 and body == png and kopf["Content-Type"] == "image/png" and "sandbox" in kopf["Content-Security-Policy"]
    code, _, body = umgebung.anfrage("POST", "/api/bild", {"name": "x.svg", "daten": base64.b64encode(
        b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>').decode()})
    assert code == 400 and not (umgebung.repo / "static/img/uploads/x.svg").exists()
    code, _, _ = umgebung.anfrage("POST", "/api/bild", {"name": "x.png", "daten": "%%%"})
    assert code == 400


# ---------- Speichern, Verlauf, Zurücksetzen ----------

def _seite(u, m="regelungstechnik", t="pt1-sprungantwort"):
    code, _, body = u.anfrage("GET", f"/api/seite/{m}/{t}")
    assert code == 200
    return json.loads(body)


def test_speichern_erzeugt_commit(umgebung):
    d = _seite(umgebung)
    alt = d["stand"]                     # letzter Commit, der diese Seite berührt hat
    d["aufgaben"]["aufgaben"][0]["schritte"][0]["hinweis"] = "Neuer Hinweis"
    neu = {"inhalt": d["inhalt"].replace("Ein PT1-Glied ist", "Ein PT1-Glied ist wirklich"),
           "aufgaben": d["aufgaben"], "kurzfragen": d["kurzfragen"], "stand": d["stand"],
           "meta": {"titel": "PT1-Glied: Sprungantwort", "status": "im council"}, "nachricht": "Text geschärft"}
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern", neu)
    assert code == 200, body
    r = json.loads(body)
    assert r["commit"] and r["commit"] != alt
    log = git(umgebung.repo, "log", "-1", "--format=%an|%ae|%s")
    assert log.strip() == f"luis|{EMAIL}|Text geschärft"
    geaendert = set(git(umgebung.repo, "show", "--name-only", "--format=", "HEAD").split())
    ordner = "artefakte/regelungstechnik/pt1-sprungantwort/"
    assert geaendert == {ordner + "inhalt.de.md", ordner + "aufgaben.json", ordner + "artefakt.json"}
    assert git(umgebung.repo, "status", "--porcelain") == ""
    meta = json.loads((umgebung.repo / ordner / "artefakt.json").read_text())
    assert meta["council"]["status"] == "im council" and meta["aufgabe"]["K"] == 2.5
    # Verlauf zeigt den Commit
    code, _, body = umgebung.anfrage("GET", "/api/seite/regelungstechnik/pt1-sprungantwort/verlauf")
    assert json.loads(body)["verlauf"][0]["commit"] == r["commit"]
    # veralteter Stand -> Konflikt
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern", neu)
    assert code == 409
    # Zurücksetzen auf den Stand davor
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/zuruecksetzen", {"commit": alt})
    assert code == 200, body
    assert "wirklich" not in (umgebung.repo / ordner / "inhalt.de.md").read_text()
    assert "zurückgesetzt" in git(umgebung.repo, "log", "-1", "--format=%s")


PLATZ = "\n\n[[aufgaben]]\n\n[[kurzfragen]]\n"


@pytest.mark.parametrize("aenderung,fehlertext", [
    ({"inhalt": "## A\n\n<script>alert(1)</script>" + PLATZ}, "nicht erlaubt"),
    ({"inhalt": "## A\n\n[x](javascript:alert(1))" + PLATZ}, "Link"),
    ({"inhalt": "## A\n\n<div onclick=\"x()\">a</div>" + PLATZ}, "nicht erlaubt"),
    ({"inhalt": "## A\n\nText ohne Platzhalter"}, "Platzhalter"),
    ({"meta": {"status": "freigegeben"}}, "Council"),
    ({"meta": {"aufgabe": {"K": 1}}}, "unbekannte"),
    ({"fremd": 1}, "Unbekannte"),
])
def test_speichern_lehnt_ungueltiges_ab(umgebung, aenderung, fehlertext):
    vorher = git(umgebung.repo, "rev-parse", "HEAD")
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern", aenderung)
    assert code == 400 and fehlertext in json.loads(body)["fehler"], body
    assert git(umgebung.repo, "rev-parse", "HEAD") == vorher
    assert git(umgebung.repo, "status", "--porcelain") == ""


def test_speichern_fehler_nimmt_alles_zurueck(umgebung, monkeypatch):
    d = _seite(umgebung)
    o = umgebung.repo / "artefakte/regelungstechnik/pt1-sprungantwort"
    vorher = {p.name: p.read_bytes() for p in o.iterdir() if p.is_file()}

    def kaputt(*a, **k):
        raise RuntimeError("git commit fehlgeschlagen")
    monkeypatch.setattr(umgebung.app.repo, "_commit", kaputt)
    code, _, _ = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern",
                                  {"inhalt": d["inhalt"] + "\nNeu.\n", "stand": d["stand"]})
    assert code == 500
    assert {p.name: p.read_bytes() for p in o.iterdir() if p.is_file()} == vorher
    assert git(umgebung.repo, "status", "--porcelain") == ""
    monkeypatch.undo()
    # neue Seite: bei Fehler bleibt kein halber Ordner zurück
    monkeypatch.setattr(umgebung.app.repo, "_commit", kaputt)
    assert umgebung.anfrage("POST", "/api/seite/neu", {"modul": "get", "thema": "halb", "titel": "Halb"})[0] == 500
    assert not (umgebung.repo / "artefakte/get/halb").exists()
    assert git(umgebung.repo, "status", "--porcelain") == ""


def test_speichern_mit_fremden_aenderungen_und_ungueltiger_nachricht(umgebung):
    d = _seite(umgebung)
    o = umgebung.repo / "artefakte/regelungstechnik/pt1-sprungantwort"
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern",
                                     {"inhalt": d["inhalt"] + "\nNeu.\n", "nachricht": ["x"]})
    assert code == 400 and git(umgebung.repo, "status", "--porcelain") == ""
    (o / "inhalt.de.md").write_text(d["inhalt"] + "\nvon Hand\n")
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern",
                                     {"inhalt": d["inhalt"] + "\nNeu.\n"})
    assert code == 409 and "außerhalb des Editors" in json.loads(body)["fehler"]
    assert (o / "inhalt.de.md").read_text().endswith("von Hand\n")


def test_zuruecksetzen_uebernimmt_keine_freigabe(umgebung):
    o = umgebung.repo / "artefakte/regelungstechnik/pt1-sprungantwort"
    meta = json.loads((o / "artefakt.json").read_text())
    meta["council"]["status"] = "freigegeben"
    (o / "artefakt.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    git(umgebung.repo, "-c", "user.name=c", "-c", "user.email=c@c", "commit", "-qam", "Council: freigegeben")
    freigabe = git(umgebung.repo, "rev-parse", "HEAD").strip()
    d = _seite(umgebung)
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern",
                                     {"inhalt": d["inhalt"] + "\nNeu.\n", "stand": d["stand"]})
    assert code == 200
    assert json.loads((o / "artefakt.json").read_text())["council"]["status"] == "nicht geprueft"
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/zuruecksetzen", {"commit": freigabe})
    assert code == 200, body
    assert json.loads((o / "artefakt.json").read_text())["council"]["status"] == "nicht geprueft"
    assert "Neu." not in (o / "inhalt.de.md").read_text()


def test_speichern_nur_auf_eingestelltem_zweig(umgebung):
    git(umgebung.repo, "switch", "-q", "-c", "claude/irgendwas")
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/speichern",
                                     {"meta": {"version": "0.1.1"}})
    assert code == 409 and "Zweig" in json.loads(body)["fehler"]
    assert git(umgebung.repo, "status", "--porcelain") == ""


def test_neue_seite_modul_und_landkarte(umgebung):
    assert umgebung.anfrage("POST", "/api/modul/neu", {"id": "messtechnik", "titel": "Messtechnik", "kurz": "Messen."})[0] == 200
    code, _, body = umgebung.anfrage("POST", "/api/seite/neu", {"modul": "messtechnik", "thema": "oszilloskop", "titel": "Oszilloskop"})
    assert code == 200, body
    o = umgebung.repo / "artefakte/messtechnik/oszilloskop"
    for d in ("artefakt.json", "inhalt.de.md", "aufgaben.json", "kurzfragen.json", "pruefung.py"):
        assert (o / d).is_file(), d
    r = subprocess.run([sys.executable, "-I", str(o / "pruefung.py")], capture_output=True, text=True)
    assert r.returncode == 0 and "Alle Prüfungen bestanden" in r.stdout, r.stdout
    assert umgebung.anfrage("POST", "/api/seite/neu", {"modul": "messtechnik", "thema": "../x", "titel": "X"})[0] == 400
    assert umgebung.anfrage("POST", "/api/seite/neu", {"modul": "messtechnik", "thema": "oszilloskop", "titel": "X"})[0] == 400
    # Landkarte: Reihenfolge ändern, Thema verfügbar machen
    u = json.loads(umgebung.anfrage("GET", "/api/uebersicht")[2])
    module = u["module"]
    module.insert(0, module.pop())                       # Messtechnik nach vorn
    module[0]["themen"][0]["status"] = "verfuegbar"
    code, _, body = umgebung.anfrage("POST", "/api/module", {"module": module, "stand": u["module_stand"]})
    assert code == 200, body
    gespeichert = json.loads((umgebung.repo / "inhalt/module.json").read_text())
    assert gespeichert["module"][0]["id"] == "messtechnik" and "artefakt" not in gespeichert["module"][0]["themen"][0]
    # Thema ohne Seite darf nicht verfügbar sein; Modul mit Seiten darf nicht fehlen; alter Stand -> Konflikt
    u = json.loads(umgebung.anfrage("GET", "/api/uebersicht")[2])
    m = u["module"]
    m[-1]["themen"].append({"id": "gibtsnicht", "titel": "X", "status": "verfuegbar"})
    assert umgebung.anfrage("POST", "/api/module", {"module": m, "stand": u["module_stand"]})[0] == 400
    assert umgebung.anfrage("POST", "/api/module", {"module": u["module"][1:], "stand": u["module_stand"]})[0] == 400
    assert umgebung.anfrage("POST", "/api/module", {"module": u["module"], "stand": "0" * 40})[0] == 409
    # gebaute Seite enthält die neue Seite
    r = subprocess.run([sys.executable, "build.py"], cwd=umgebung.repo, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (umgebung.repo / "dist/de/messtechnik/oszilloskop/index.html").is_file()


# ---------- Vorschau ----------

def test_vorschau(umgebung):
    import base64 as b64
    import hashlib
    d = _seite(umgebung)
    teile = {"inhalt": d["inhalt"].replace("Ein PT1-Glied ist", "VORSCHAUTEXT ist"), "aufgaben": d["aufgaben"],
             "kurzfragen": d["kurzfragen"]}
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/vorschau", teile)
    assert code == 200, body
    url = json.loads(body)["url"]
    code, kopf, body = umgebung.anfrage("GET", url)
    assert code == 200
    html = body.decode()
    assert "VORSCHAUTEXT" in html and "<lp-schritt" in html and "<style>" in html
    # in sich geschlossen: keine Datei wird nachgeladen
    assert not re.search(r'(?:src|href)="/(?!de/|en/)', html), re.findall(r'(?:src|href)="/[^"]*"', html)[:5]
    assert "url(/" not in html and "url(fonts/" not in html
    csp = kopf["Content-Security-Policy"]
    assert "sandbox allow-scripts" in csp and "allow-same-origin" not in csp
    assert "frame-ancestors 'self'" in csp and "connect-src 'none'" in csp and "worker-src 'none'" in csp
    assert "unsafe-inline" not in csp and "'self'" not in csp.replace("frame-ancestors 'self'", "")
    assert kopf["X-Frame-Options"] == "SAMEORIGIN"
    # genau die eingebetteten Skripte sind per Prüfsumme erlaubt
    skripte = re.findall(r"<script>(.*?)</script>", html, re.S)
    assert len(skripte) >= 10 and not re.search(r"<script\b[^>]*\bsrc=", html)
    for sk in skripte:
        assert "'sha256-" + b64.b64encode(hashlib.sha256(sk.encode()).digest()).decode() + "'" in csp
    assert html.count("'sha256-") >= len(skripte)          # gleiche CSP auch im <meta>
    # nichts gespeichert
    assert git(umgebung.repo, "status", "--porcelain") == ""
    # andere Person sieht die Vorschau nicht
    assert umgebung.anfrage("GET", url, mit_token=token(email="andere@example.org"))[0] == 401
    umgebung.app.zugang.erlaubte = set()
    assert umgebung.anfrage("GET", url, mit_token=token(email="andere@example.org"))[0] == 404
    # ungültiger Text: Fehlermeldung statt Vorschau
    teile["inhalt"] = "## A\n\n<iframe></iframe>"
    code, _, body = umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/vorschau", teile)
    assert code == 400
    code, kopf, body = umgebung.anfrage("GET", "/vorschau/gespeichert/get/grundlagen/")
    assert code == 200 and "sandbox allow-scripts" in kopf["Content-Security-Policy"]
    assert "GET.bereit(" in body.decode()                    # widget.js eingebettet (Marker der GET-Widgets; DATEN-BEGINN steht nur in Widgets mit Aufgabendaten)


def test_vorschau_bild_eingebettet(umgebung):
    png = b"\x89PNG\r\n\x1a\n" + b"x" * 20
    r = json.loads(umgebung.anfrage("POST", "/api/bild", {"name": "b.png", "daten": base64.b64encode(png).decode()})[2])
    d = _seite(umgebung)
    teile = {"inhalt": d["inhalt"] + "\n\n![Bild](" + r["pfad"] + ")\n", "aufgaben": d["aufgaben"], "kurzfragen": d["kurzfragen"]}
    url = json.loads(umgebung.anfrage("POST", "/api/seite/regelungstechnik/pt1-sprungantwort/vorschau", teile)[2])["url"]
    html = umgebung.anfrage("GET", url)[2].decode()
    assert 'src="data:image/png;base64,' + base64.b64encode(png).decode() + '"' in html


# ---------- Veröffentlichen ----------

def _veroeffentlicher(u, schritte):
    return Veroeffentlicher(u.app.konfig, u.app.repo, schritte=schritte)


def _echte_schritte(u, ohne_pytest=True):
    py = sys.executable
    liste = [("Bauen", [py, "build.py"], 300)]
    for p in sorted((u.repo / "artefakte").glob("*/*/pruefung.py")):
        liste.append((f"Nachrechnung {p.parent.name}", [py, "-I", str(p)], 120))
    liste.append(("Übertragen", ["rsync", "-a", "--delete", "--exclude", "_headers", "dist/", str(u.ziel) + "/"], 120))
    return liste


def test_veroeffentlichen_bricht_bei_rotem_test_ab(umgebung):
    py = sys.executable
    v = _veroeffentlicher(umgebung, [("gruen", [py, "-c", "print('ok')"], 10),
                                     ("rot", [py, "-c", "import sys; print('kaputt'); sys.exit(1)"], 10),
                                     ("Übertragen", [py, "-c", f"open({str(umgebung.ziel / 'x')!r}, 'w')"], 10)])
    z = v.lauf_sofort()
    assert z["ok"] is False and [s["name"] for s in z["schritte"]] == ["Vorprüfung", "gruen", "rot"]
    assert "kaputt" in z["schritte"][-1]["ausgabe"]
    assert list(umgebung.ziel.iterdir()) == []


def test_veroeffentlichen_mit_roter_nachrechnung(umgebung):
    o = umgebung.repo / "artefakte/get/spannungsteiler/artefakt.json"
    d = json.loads(o.read_text())
    d["aufgabe"]["R2"] = 2500.0           # Startwerte in widget.js und artefakt.json stimmen nicht mehr überein
    o.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    git(umgebung.repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qam", "falscher Startwert")
    z = _veroeffentlicher(umgebung, _echte_schritte(umgebung)).lauf_sofort()
    assert z["ok"] is False
    assert z["schritte"][-1]["name"] == "Nachrechnung spannungsteiler" and "FEHLER" in z["schritte"][-1]["ausgabe"]
    assert list(umgebung.ziel.iterdir()) == []


def test_veroeffentlichen_schlanke_pruefung(umgebung):
    """Standard-Schritte: build.py, nur Seiten-/Inhalts-Tests (nicht test_editor.py), alle pruefung.py, rsync."""
    v = Veroeffentlicher(umgebung.app.konfig, umgebung.app.repo)
    namen = [s[0] for s in v.schritte()]
    assert namen[0].startswith("Bauen") and namen[-1].startswith("Übertragen")
    tests = [s for s in v.schritte() if s[0].startswith("Tests")]
    assert len(tests) == 1
    dateien = [a for a in tests[0][1] if a.startswith("tests/")]
    assert dateien and "tests/test_editor.py" not in dateien and "tests/test_build.py" in dateien
    assert all((umgebung.repo / d).is_file() for d in dateien)
    assert sum(n.startswith("Nachrechnung") for n in namen) == len(list((umgebung.repo / "artefakte").glob("*/*/pruefung.py")))


def test_veroeffentlichen_gruen_ueberträgt(umgebung):
    z = _veroeffentlicher(umgebung, _echte_schritte(umgebung)).lauf_sofort()
    assert z["ok"] is True, z["schritte"][-1]
    assert (umgebung.ziel / "de/regelungstechnik/pt1-sprungantwort/index.html").is_file()
    assert not (umgebung.ziel / "_headers").exists()


def test_veroeffentlichen_vorpruefung(umgebung):
    py = sys.executable
    schritte = [("Übertragen", [py, "-c", f"open({str(umgebung.ziel / 'x')!r}, 'w')"], 10)]
    (umgebung.repo / "fremd.txt").write_text("x")
    z = _veroeffentlicher(umgebung, schritte).lauf_sofort()
    assert z["ok"] is False and "Arbeitskopie" in z["schritte"][0]["ausgabe"]
    (umgebung.repo / "fremd.txt").unlink()
    umgebung.app.konfig["entwuerfe_veroeffentlichen"] = False
    z = _veroeffentlicher(umgebung, schritte).lauf_sofort()
    assert z["ok"] is False and "Entwürfe" in z["schritte"][0]["ausgabe"]
    umgebung.app.konfig["entwuerfe_veroeffentlichen"] = True
    git(umgebung.repo, "switch", "-q", "-c", "anderer-zweig")
    z = _veroeffentlicher(umgebung, schritte).lauf_sofort()
    assert z["ok"] is False and "veröffentlicht wird nur" in z["schritte"][0]["ausgabe"]
    assert list(umgebung.ziel.iterdir()) == []


def test_veroeffentlichen_nicht_parallel(umgebung):
    py = sys.executable
    v = _veroeffentlicher(umgebung, [("warten", [py, "-c", "import time; time.sleep(1.5)"], 10)])
    umgebung.app.veroeffentlicher = v
    code, _, body = umgebung.anfrage("POST", "/api/veroeffentlichen", {})
    assert code == 202
    code, _, body = umgebung.anfrage("POST", "/api/veroeffentlichen", {})
    assert code == 409
    # Speichern wartet nicht ewig, solange veröffentlicht wird
    for _ in range(50):
        if not v.zustand()["laeuft"]:
            break
        time.sleep(0.1)
    z = json.loads(umgebung.anfrage("GET", "/api/veroeffentlichen")[2])
    assert z["laeuft"] is False and z["ok"] is True


def test_zeitlimit(umgebung):
    py = sys.executable
    z = _veroeffentlicher(umgebung, [("langsam", [py, "-c", "import time; time.sleep(5)"], 1)]).lauf_sofort()
    assert z["ok"] is False and "Zeitlimit" in z["schritte"][-1]["ausgabe"]


def test_standardschritte_vollstaendig(umgebung):
    namen = [s[0] for s in Veroeffentlicher(umgebung.app.konfig, umgebung.app.repo).schritte()]
    assert namen[0].startswith("Bauen") and namen[1].startswith("Tests") and namen[-1].startswith("Übertragen")
    assert sum(n.startswith("Nachrechnung") for n in namen) >= 6


def test_konfig_unbekannter_schluessel(tmp_path):
    p = tmp_path / "k.json"
    p.write_text('{"tippfehler": 1}')
    with pytest.raises(ValueError):
        konfig_modul.lade(p)
    p.write_text('{"zweig": "main", "erlaubte_emails": ["Luis@Example.org"]}')
    assert konfig_modul.lade(p)["erlaubte_emails"] == ["luis@example.org"]


def test_repo_konflikt_bei_belegter_sperre(umgebung):
    r = umgebung.app.repo
    r.sperre.acquire()
    try:
        with pytest.raises(Konflikt):
            with r.gesperrt(warten=0.2):
                pass
    finally:
        r.sperre.release()
    assert isinstance(r, Repo)


# ---------- Seiten: feste und freie Seiten, Angaben, Fuß ----------

def _sx(umgebung):
    code, _, body = umgebung.anfrage("GET", "/api/seiten")
    assert code == 200, body
    return json.loads(body)


def _seite_von(d, name):
    return next(s for s in d["seiten"] if s["name"] == name)


def _sx_senden(d, name=None, **extra):
    """Sendet eine Seite (Kopf und Text) mit Stand; weitere Teile über extra."""
    aus = {"stand": d["stand"], **extra}
    if name:
        s = _seite_von(d, name)
        aus["seiten"] = {name: {"kopf": s["kopf"], "text": s["text"]}}
    return aus


def test_seiten_laden(umgebung):
    d = _sx(umgebung)
    namen = [s["name"] for s in d["seiten"]]
    assert namen[:6] == ["startseite", "module", "impressum", "datenschutz", "lizenzen", "en-start"]
    assert [f["name"] for f in d["felder"]["impressum"]] == [
        "name", "anschrift", "email", "telefon", "ust_hinweis", "aufsicht_register", "verantwortlich_abweichend"]
    assert "name" in d["variablen"] and d["text_max"] == seiten.TEXT_MAX
    assert set(d["allgemein"]) == {"fuss_text", "fuss_links", "entwurf_hinweis"} and isinstance(d["warnungen"], list)
    assert d["stand"] and umgebung.anfrage("GET", "/api/seiten", mit_token=False)[0] == 401


def test_seite_speichern_commit_und_build(umgebung):
    d = _sx(umgebung)
    s = _seite_von(d, "impressum")
    s["text"] = "## Anbieter\n\n{{name}}\n{{anschrift}}\n\n## Kontakt\n\nE-Mail: {{email}}\n\n## Eigener Abschnitt\n\nHallo **Welt**.\n"
    s["kopf"]["beschreibung"] = "Impressum von Sinelo"
    d["recht"]["impressum"].update(name="Erika Muster & Co", anschrift="Weg 1\n38100 Braunschweig", email="erika@example.org")
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "impressum", recht=d["recht"], nachricht="Impressum neu"))
    assert code == 200, body
    r = json.loads(body)
    assert r["commit"] and r["stand"] != d["stand"]
    assert git(umgebung.repo, "log", "-1", "--format=%an|%ae|%s").strip() == f"luis|{EMAIL}|Impressum neu"
    geaendert = set(git(umgebung.repo, "show", "--name-only", "--format=", "HEAD").split())
    assert geaendert == {"inhalt/seiten/impressum.md", "inhalt/rechtliches/impressum.json"}
    assert git(umgebung.repo, "status", "--porcelain") == ""
    # gleiche Daten nochmals: kein neuer Commit
    d2 = _sx(umgebung)
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d2, "impressum", recht=d2["recht"]))
    assert code == 200 and json.loads(body)["commit"] is None
    b = subprocess.run([sys.executable, "build.py"], cwd=umgebung.repo, capture_output=True, text=True)
    assert b.returncode == 0, b.stderr
    imp = (umgebung.repo / "dist/de/impressum/index.html").read_text(encoding="utf-8")
    assert "Erika Muster &amp; Co" in imp and "Weg 1<br>38100 Braunschweig" in imp and "Hallo <strong>Welt</strong>." in imp
    assert 'content="Impressum von Sinelo"' in imp and "[AUSFÜLLEN]" not in imp and "Gerüst" not in imp
    assert umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "impressum"))[0] == 409   # veralteter Stand


def test_alles_aenderbar_nichts_gesperrt(umgebung):
    """Fuß, TU-Hinweis, Pflichtlinks, Entwurfs-Hinweis lassen sich entfernen; der Editor warnt nur."""
    d = _sx(umgebung)
    leer = {"fuss_text": "", "fuss_links": [], "entwurf_hinweis": ""}
    s = _seite_von(d, "impressum")
    s["text"] = "## Anbieter\n\nNur Text.\n"
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "impressum", allgemein=leer))
    assert code == 200, body
    d2 = _sx(umgebung)
    assert d2["allgemein"] == leer
    w = " ".join(d2["warnungen"])
    assert "Impressum-Link" in w and "TU Braunschweig" in w and "{{name}}" in w
    b = subprocess.run([sys.executable, "build.py"], cwd=umgebung.repo, capture_output=True, text=True)
    assert b.returncode == 0, b.stderr
    assert "<footer" in (umgebung.repo / "dist/de/index.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("aenderung,fehlertext", [
    (("seite", "text", "## A\n\n<script>alert(1)</script>"), ""),
    (("seite", "text", "## A\n\n[x](javascript:alert(1))"), ""),
    (("seite", "text", "## A\n\n{{gibtsnicht}}"), "Variable"),
    (("seite", "text", "## A\n" + "x" * 31000), "höchstens"),
    (("seite", "text", ""), "leer"),
    (("kopf", "titel", ""), "Titel"),
    (("kopf", "titel", "<b>x</b>"), "kein HTML"),
    (("kopf", "beschreibung", "x" * 301), "höchstens"),
    (("kopf", "fremd", "x"), "unbekannte Felder"),
    (("recht", "name", "<b>Fett</b>"), "kein HTML"),
    (("recht", "name", "x" * 201), "höchstens 200"),
    (("recht", "email", "keine-adresse"), "E-Mail"),
    (("recht", "telefon", "zwei\nZeilen"), "Zeilenumbruch"),
    (("recht", "fremdfeld", "x"), "unbekannte Felder"),
    (("allgemein", "fuss_text", "<i>"), "kein HTML"),
    (("allgemein", "fuss_links", [{"text": "x", "url": "javascript:alert(1)"}]), "nicht erlaubt"),
    (("allgemein", "fuss_links", [{"text": "x", "url": "//evil.example"}]), "nicht erlaubt"),
    (("allgemein", "entwurf_hinweis", "{evil}"), "{version}"),
])
def test_seiten_lehnen_ungueltiges_ab(umgebung, aenderung, fehlertext):
    d = _sx(umgebung)
    bereich, feld, wert = aenderung
    senden = _sx_senden(d, "startseite")
    if bereich == "seite":
        senden["seiten"]["startseite"]["text"] = wert
    elif bereich == "kopf":
        senden["seiten"]["startseite"]["kopf"][feld] = wert
    elif bereich == "recht":
        d["recht"]["impressum"][feld] = wert
        senden["recht"] = d["recht"]
    else:
        d["allgemein"][feld] = wert
        senden["allgemein"] = d["allgemein"]
    vorher = git(umgebung.repo, "rev-parse", "HEAD")
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", senden)
    assert code == 400, body
    assert fehlertext in json.loads(body)["fehler"]
    assert git(umgebung.repo, "rev-parse", "HEAD") == vorher and git(umgebung.repo, "status", "--porcelain") == ""
    assert umgebung.anfrage("POST", "/api/seiten/pruefen", senden)[0] == 400


def test_seiten_unbekannte_felder_namen_und_nachricht(umgebung):
    d = _sx(umgebung)
    s = _seite_von(d, "startseite")
    ok = {"kopf": s["kopf"], "text": s["text"]}
    assert umgebung.anfrage("POST", "/api/seiten/speichern", {"stand": d["stand"], "seiten": {"startseite": ok}, "pfad": "../x"})[0] == 400
    assert umgebung.anfrage("POST", "/api/seiten/speichern", {"stand": d["stand"], "nachricht": "x" * 201, "seiten": {"startseite": ok}})[0] == 400
    for name in ("../x", "gibt-es-nicht", "impressum.md", "a/b", "", "static"):
        assert umgebung.anfrage("POST", "/api/seiten/speichern", {"seiten": {name: ok}})[0] == 400, name
    assert umgebung.anfrage("POST", "/api/seiten/speichern", {"seiten": []})[0] == 400
    assert umgebung.anfrage("POST", "/api/seiten/speichern", {})[0] == 400          # nichts zu speichern


@pytest.mark.parametrize("kopf", [
    {"Origin": None}, {"Origin": "https://boese.example"}, {"X-Sinelo-Csrf": None}, {"X-Sinelo-Csrf": "falsch"},
    {"Content-Type": "text/plain"}, {"Sec-Fetch-Site": "cross-site"},
])
def test_seiten_schreiben_braucht_herkunft_csrf_json(umgebung, kopf):
    d = _sx(umgebung)
    d["recht"]["impressum"]["name"] = "Eindringling"
    senden = _sx_senden(d, "startseite", recht=d["recht"])
    vorher = git(umgebung.repo, "rev-parse", "HEAD")
    for pfad in ("/api/seiten/speichern", "/api/seiten/pruefen", "/api/seiten/neu"):
        assert umgebung.anfrage("POST", pfad, senden, kopf=kopf)[0] == 403
    assert umgebung.anfrage("POST", "/api/seiten/vorschau", {**senden, "seite": "startseite"}, kopf=kopf)[0] == 403
    assert umgebung.anfrage("POST", "/api/seiten/speichern", senden, mit_token=False)[0] == 401
    assert git(umgebung.repo, "rev-parse", "HEAD") == vorher


def test_seiten_nur_auf_eingestelltem_zweig(umgebung):
    d = _sx(umgebung)
    git(umgebung.repo, "switch", "-q", "-c", "claude/irgendwas")
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "startseite"))
    assert code == 409 and "Zweig" in json.loads(body)["fehler"]
    assert umgebung.anfrage("POST", "/api/seiten/neu", {"name": "ueber-sinelo", "titel": "Über"})[0] == 409


def test_seiten_fremde_aenderung_und_symlink(umgebung):
    d = _sx(umgebung)
    datei = umgebung.repo / "inhalt/seiten/startseite.md"
    datei.write_text(datei.read_text() + " ")
    s = _seite_von(d, "startseite")
    s["text"] += "\nNeu\n"
    assert umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "startseite"))[0] == 409
    git(umgebung.repo, "checkout", "--", "inhalt/seiten/startseite.md")
    ordner = umgebung.repo / "inhalt/seiten"             # Ordner als Symlink: abgelehnt
    ziel = umgebung.repo.parent / "fremd"
    ordner.rename(ziel)
    ordner.symlink_to(ziel)
    code, _, body = umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "startseite"))
    assert code == 400 and "Neu" not in (ziel / "startseite.md").read_text()


def test_seiten_vorschau(umgebung):
    d = _sx(umgebung)
    d["recht"]["impressum"].update(name="VORSCHAUNAME & Co", anschrift="Weg 1", email="v@example.org")
    s = _seite_von(d, "impressum")
    code, _, body = umgebung.anfrage("POST", "/api/seiten/vorschau", {"seite": "impressum", "kopf": s["kopf"], "text": s["text"], "recht": d["recht"]})
    assert code == 200, body
    code, kopf, body = umgebung.anfrage("GET", json.loads(body)["url"])
    html = body.decode()
    assert code == 200 and "VORSCHAUNAME &amp; Co" in html and "<style>" in html
    assert "sandbox allow-scripts" in kopf["Content-Security-Policy"] and "allow-same-origin" not in kopf["Content-Security-Policy"]
    assert git(umgebung.repo, "status", "--porcelain") == ""
    for name in ("startseite", "module", "datenschutz", "lizenzen", "en-start"):
        s = _seite_von(d, name)
        assert umgebung.anfrage("POST", "/api/seiten/vorschau", {"seite": name, "kopf": s["kopf"], "text": s["text"]})[0] == 200, name
    s = _seite_von(d, "impressum")
    for falsch in ("../x", ["impressum"], None, "gibt-es-nicht"):
        assert umgebung.anfrage("POST", "/api/seiten/vorschau", {"seite": falsch, "kopf": s["kopf"], "text": s["text"]})[0] == 400
    assert umgebung.anfrage("POST", "/api/seiten/vorschau", {"seite": "impressum", "kopf": s["kopf"], "text": "<script>x</script>"})[0] == 400
    d["recht"]["impressum"]["name"] = "<b>x</b>"
    assert umgebung.anfrage("POST", "/api/seiten/vorschau", {"seite": "impressum", "kopf": s["kopf"], "text": s["text"], "recht": d["recht"]})[0] == 400


def test_neue_freie_seite_anlegen_und_bauen(umgebung):
    code, _, body = umgebung.anfrage("POST", "/api/seiten/neu", {"name": "ueber-sinelo", "titel": "Über Sinelo", "fussmenue": True})
    assert code == 200, body
    r = json.loads(body)
    assert r["name"] == "ueber-sinelo" and r["commit"]
    assert set(git(umgebung.repo, "show", "--name-only", "--format=", "HEAD").split()) == {"inhalt/seiten/ueber-sinelo.md"}
    d = _sx(umgebung)
    s = _seite_von(d, "ueber-sinelo")
    assert not s["fest"] and s["url"] == "/de/ueber-sinelo/" and s["kopf"]["fussmenue"] == "ja"
    s["text"] = "Wir sind **Sinelo**.\n"
    assert umgebung.anfrage("POST", "/api/seiten/speichern", _sx_senden(d, "ueber-sinelo"))[0] == 200
    b = subprocess.run([sys.executable, "build.py"], cwd=umgebung.repo, capture_output=True, text=True)
    assert b.returncode == 0, b.stderr
    html = (umgebung.repo / "dist/de/ueber-sinelo/index.html").read_text(encoding="utf-8")
    assert "<h1>Über Sinelo</h1>" in html and "Wir sind <strong>Sinelo</strong>." in html
    assert 'href="/de/ueber-sinelo/">Über Sinelo</a>' in (umgebung.repo / "dist/de/index.html").read_text(encoding="utf-8")
    assert umgebung.anfrage("POST", "/api/seiten/neu", {"name": "ueber-sinelo", "titel": "Nochmal"})[0] == 400   # gibt es schon


@pytest.mark.parametrize("felder", [
    {"name": "impressum", "titel": "X"}, {"name": "static", "titel": "X"}, {"name": "regelungstechnik", "titel": "X"},
    {"name": "../x", "titel": "X"}, {"name": "A-B", "titel": "X"}, {"name": "a", "titel": "X"}, {"name": "x" * 51, "titel": "X"},
    {"name": "gut-so", "titel": ""}, {"name": "gut-so", "titel": "<b>"}, {"name": "gut-so", "titel": "X", "fremd": 1},
    {"name": 5, "titel": "X"}, {"titel": "X"},
])
def test_neue_freie_seite_abgelehnt(umgebung, felder):
    vorher = git(umgebung.repo, "rev-parse", "HEAD")
    assert umgebung.anfrage("POST", "/api/seiten/neu", felder)[0] == 400
    assert git(umgebung.repo, "rev-parse", "HEAD") == vorher and git(umgebung.repo, "status", "--porcelain") == ""
