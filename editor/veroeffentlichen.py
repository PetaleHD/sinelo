"""Veröffentlichen: bauen, die Seiten- und Inhalts-Tests (nicht tests/test_editor.py) und alle pruefung.py, nur wenn alles grün: rsync nach /var/www/sinelo.

Entspricht deploy/veroeffentlichen.sh, zusätzlich mit allen pruefung.py, Prüfung von Zweig und Arbeitskopie
und der Freigaberegel (Schalter entwuerfe_veroeffentlichen). Läuft im Hintergrund, nie parallel (Sperre),
jeder Schritt mit Zeitlimit; Ergebnis und Protokoll fragt die Oberfläche ab.
"""
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

MAX_AUSGABE = 20_000


class Veroeffentlicher:
    def __init__(self, konfig, repo, schritte=None):
        self.konfig = konfig
        self.repo = repo                      # speicher.Repo (Zweig, Sperre für Schreibzugriffe)
        self.wurzel = repo.wurzel
        self._lauf_sperre = threading.Lock()
        self._zustand_sperre = threading.Lock()
        self._zustand = {"laeuft": False, "ok": None, "start": None, "ende": None, "schritte": [], "wer": None}
        self._schritte = schritte             # nur für Tests: feste Schrittliste

    def zustand(self):
        with self._zustand_sperre:
            return json.loads(json.dumps(self._zustand))

    def _melde(self, **kw):
        with self._zustand_sperre:
            self._zustand.update(kw)

    def _schritt(self, name, ok, ausgabe, dauer):
        with self._zustand_sperre:
            self._zustand["schritte"].append({"name": name, "ok": ok, "dauer": round(dauer, 1),
                                              "ausgabe": ausgabe[-MAX_AUSGABE:]})

    def schritte(self):
        if self._schritte is not None:
            return self._schritte
        py = sys.executable
        k = self.konfig
        liste = [("Bauen (build.py)", [py, "build.py"], k["zeit_build"]),
                 ("Tests (Seiten und Inhalte, pytest)", [py, "-m", "pytest", "-q", "-p", "no:cacheprovider", *k["pytest_dateien"]],
                  k["zeit_pytest"])]
        for p in sorted((self.wurzel / "artefakte").glob("*/*/pruefung.py")):
            liste.append((f"Nachrechnung {p.parent.parent.name}/{p.parent.name}", [py, "-I", str(p)], k["zeit_pruefung"]))
        ziel = str(Path(k["ziel"])) + "/"
        # --delay-updates/--delete-delay: neue Dateien erst am Ende an ihren Platz, Löschen ganz zum Schluss
        liste.append(("Übertragen (rsync)", ["rsync", "-a", "--delete", "--delete-delay", "--delay-updates",
                                             "--exclude", "_headers", "dist/", ziel],
                      k["zeit_rsync"]))
        return liste

    def starte(self, wer):
        """Startet im Hintergrund. False, wenn schon ein Lauf aktiv ist."""
        if not self._lauf_sperre.acquire(blocking=False):
            return False
        self._melde(laeuft=True, ok=None, start=time.time(), ende=None, schritte=[], wer=wer)
        t = threading.Thread(target=self._lauf, name="veroeffentlichen", daemon=True)
        t.start()
        return True

    def lauf_sofort(self, wer=None):
        """Synchron (für Tests). Gibt den Zustand zurück."""
        if not self._lauf_sperre.acquire(blocking=False):
            raise RuntimeError("läuft schon")
        self._melde(laeuft=True, ok=None, start=time.time(), ende=None, schritte=[], wer=wer)
        self._lauf()
        return self.zustand()

    def _vorpruefung(self):
        """Zweig, saubere Arbeitskopie, Freigaberegel, Ziel vorhanden. Gibt Fehlertext oder None."""
        zweig = self.repo.aktueller_zweig()
        if zweig != self.konfig["zweig"]:
            return f"Ausgecheckt ist {zweig}, veröffentlicht wird nur von {self.konfig['zweig']}"
        offen = self.repo.git("status", "--porcelain", "--untracked-files=all").strip()
        if offen:
            return "Arbeitskopie hat Änderungen außerhalb des Editors:\n" + offen[:2000]
        if not self.konfig["entwuerfe_veroeffentlichen"]:
            entwuerfe = []
            for p in sorted((self.wurzel / "artefakte").glob("*/*/artefakt.json")):
                status = json.loads(p.read_text(encoding="utf-8")).get("council", {}).get("status")
                if status != "freigegeben":
                    entwuerfe.append(f"{p.parent.parent.name}/{p.parent.name} ({status})")
            if entwuerfe:
                return "Entwürfe dürfen nicht veröffentlicht werden (Schalter entwuerfe_veroeffentlichen): " + ", ".join(entwuerfe)
        ziel = Path(self.konfig["ziel"])
        if self._schritte is None and not ziel.is_dir():
            return f"Ziel {ziel} fehlt (einmalig deploy/einrichten.sh als verwalter ausführen)"
        return None

    def _lauf(self):
        try:
            with self.repo.sperre:            # keine Speichervorgänge während des Laufs
                fehler = self._vorpruefung()
                if fehler:
                    self._schritt("Vorprüfung", False, fehler, 0)
                    self._melde(ok=False)
                    return
                self._schritt("Vorprüfung", True, "Zweig, Arbeitskopie und Freigaberegel in Ordnung", 0)
                umgebung = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", ""),
                            "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
                for name, befehl, zeit in self.schritte():
                    start = time.time()
                    try:
                        r = subprocess.run(befehl, cwd=self.wurzel, capture_output=True, text=True, timeout=zeit,
                                           env=umgebung, shell=False)
                        ok = r.returncode == 0
                        ausgabe = (r.stdout + ("\n" + r.stderr if r.stderr else "")).strip()
                        if not ok:
                            ausgabe += f"\n(Exit-Code {r.returncode})"
                    except subprocess.TimeoutExpired:
                        ok, ausgabe = False, f"Zeitlimit {zeit} s überschritten"
                    except OSError as e:
                        ok, ausgabe = False, f"Start fehlgeschlagen: {e}"
                    self._schritt(name, ok, ausgabe, time.time() - start)
                    if not ok:
                        self._melde(ok=False)
                        return
                self._melde(ok=True)
        except Exception as e:   # nichts darf den Lauf hängen lassen
            self._schritt("Interner Fehler", False, f"{type(e).__name__}: {e}", 0)
            self._melde(ok=False)
        finally:
            self._melde(laeuft=False, ende=time.time())
            self._lauf_sperre.release()
