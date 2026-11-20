"""Lesen und Schreiben im Sinelo-Repo, jede Änderung als Git-Commit.

Geschrieben wird nur in:
  artefakte/<modul>/<thema>/{artefakt.json, inhalt.de.md, aufgaben.json, kurzfragen.json, pruefung.py (nur neu)}
  inhalt/module.json
  inhalt/rechtliches/{impressum.json, datenschutz.json}
  inhalt/seiten/{<seite>.md, allgemein.json}
  static/img/uploads/<name>.<png|jpg|webp|svg>
Namen von Modulen/Themen und Dateien gehen durch feste Muster; jeder Pfad wird nach dem Auflösen nochmals
gegen seinen erlaubten Ordner geprüft (keine Pfad-Traversal, keine Symlinks). Git läuft ohne Shell mit
Argumentliste und Zeitlimit; alle Schreibvorgänge laufen unter einer Sperre.
"""
import copy
import json
import os
import re
import subprocess
import tempfile
import threading
from pathlib import Path

import artefakt_daten
import mini_md
import rechtliches
import seiten

from . import bilder

NAME = artefakt_daten.NAME
HASH = re.compile(r"^[0-9a-f]{7,40}$")
UPLOAD_NAME = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?\.(png|jpg|webp|svg)$")
MODUL_STATUS = ("verfuegbar", "in Vorbereitung")
EDITIERBAR_STATUS = ("nicht geprueft", "im council")   # "freigegeben" setzt nur der Council
GIT_ZEIT = 30


class Eingabefehler(ValueError):
    """Fehler, die der Nutzer beheben kann (HTTP 400)."""


class Konflikt(Exception):
    """Zustand passt nicht (HTTP 409), z. B. falscher Zweig oder Datei inzwischen geändert."""


def _name(wert, was):
    if not isinstance(wert, str) or not NAME.match(wert):
        raise Eingabefehler(f"{was}: nur a–z, 0–9 und Bindestrich (höchstens 50 Zeichen)")
    return wert


def _json_text(daten):
    return json.dumps(daten, ensure_ascii=False, indent=2) + "\n"


class Repo:
    def __init__(self, konfig):
        self.wurzel = Path(konfig["repo"]).resolve()
        self.artefakte = self.wurzel / "artefakte"
        self.inhalt = self.wurzel / "inhalt"
        self.uploads = self.wurzel / "static/img/uploads"
        self.zweig = konfig["zweig"]
        self.autor_name = konfig["autor_name"]
        self.autor_email = konfig["autor_email"]
        self.max_bild = int(konfig["max_bild_bytes"])
        self.sperre = threading.Lock()

    def gesperrt(self, warten=10):
        """Sperre für Schreibvorgänge; wartet kurz, sonst Konflikt (z. B. während Veröffentlichen läuft)."""
        repo = self

        class _Kontext:
            def __enter__(self_):
                if not repo.sperre.acquire(timeout=warten):
                    raise Konflikt("Gerade läuft ein anderer Vorgang (z. B. Veröffentlichen). Bitte gleich noch einmal.")

            def __exit__(self_, *a):
                repo.sperre.release()
        return _Kontext()

    # ---------- Pfade ----------

    def _innerhalb(self, pfad, basis):
        """Pfad muss nach dem Auflösen unter basis liegen; weder er noch basis oder ein Ordner dazwischen
        darf ein Symlink sein (basis muss selbst unverändert im Repo liegen)."""
        pfad, basis = Path(pfad), Path(basis)
        if Path(os.path.realpath(basis)) != basis or Path(os.path.realpath(self.wurzel)) != self.wurzel:
            raise Eingabefehler("Repo-Ordner über symbolische Verweise ist nicht erlaubt")
        echt = Path(os.path.realpath(pfad))
        if echt != basis and basis not in echt.parents:
            raise Eingabefehler("Pfad außerhalb des erlaubten Bereichs")
        teil = pfad
        while teil != basis and basis in teil.parents:
            if teil.is_symlink():
                raise Eingabefehler("Symbolische Verweise sind nicht erlaubt")
            teil = teil.parent
        return pfad

    def ordner(self, modul, thema, muss_existieren=True):
        p = self.artefakte / _name(modul, "Modul") / _name(thema, "Thema")
        self._innerhalb(p, self.artefakte)
        if muss_existieren and not (p / "artefakt.json").is_file():
            raise Eingabefehler("Seite nicht gefunden")
        return p

    def rel(self, pfad):
        return str(Path(pfad).relative_to(self.wurzel))

    # ---------- Git ----------

    def git(self, *args, pruefen=True, umgebung=None):
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", str(Path.home())),
               "LANG": "C.UTF-8", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1"}
        env.update(umgebung or {})
        # keine Hooks: auch Hooks nach dem Commit (post-commit) laufen nicht mit
        r = subprocess.run(["git", "-C", str(self.wurzel), "-c", "core.hooksPath=/dev/null", *args],
                           capture_output=True, text=True, timeout=GIT_ZEIT, env=env, shell=False)
        if pruefen and r.returncode != 0:
            raise RuntimeError(f"git {args[0]} fehlgeschlagen: {r.stderr.strip()[:500]}")
        return r.stdout

    def aktueller_zweig(self):
        return self.git("rev-parse", "--abbrev-ref", "HEAD").strip()

    def _zweig_pruefen(self):
        """Vor jedem Schreiben: nur auf dem eingestellten Zweig, damit Arbeitszweige unberührt bleiben."""
        zweig = self.aktueller_zweig()
        if zweig != self.zweig:
            raise Konflikt(f"Im Repo ist der Zweig {zweig} ausgecheckt, gespeichert wird nur auf {self.zweig}")

    def _commit(self, pfade, nachricht, wer):
        """Nimmt genau diese Pfade auf und committet sie. wer: Claims des Tokens (E-Mail) oder None."""
        self._zweig_pruefen()
        rel = [self.rel(p) for p in pfade]
        self.git("add", "--", *rel)
        if not self.git("diff", "--cached", "--name-only", "--", *rel).strip():
            return None
        email = (wer or {}).get("email") if isinstance(wer, dict) else None
        name = email.split("@")[0] if email else self.autor_name
        mail = email or self.autor_email
        umg = {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": mail,
               "GIT_COMMITTER_NAME": "Sinelo-Editor", "GIT_COMMITTER_EMAIL": mail}
        self.git("commit", "-q", "--no-verify", "-m", nachricht[:200], "--", *rel, umgebung=umg)
        return self.git("rev-parse", "HEAD").strip()

    def _aendern(self, dateien, nachricht, wer):
        """Schreibt dateien {Pfad: Text oder Bytes} und committet sie als Einheit.
        Vorher: Zweig, keine fremden ungespeicherten Änderungen an diesen Pfaden. Schlägt etwas fehl,
        werden Dateien und Index auf den vorherigen Stand zurückgesetzt."""
        self._zweig_pruefen()
        pfade = list(dateien)
        rel = [self.rel(p) for p in pfade]
        if self.git("status", "--porcelain", "--untracked-files=all", "--", *rel).strip():
            raise Konflikt("An diesen Dateien gibt es Änderungen außerhalb des Editors. Bitte zuerst im Repo klären.")
        vorher = {p: (p.read_bytes() if p.is_file() else None) for p in pfade}
        neue_ordner = []
        try:
            for p, inhalt in dateien.items():
                q = p.parent
                while not q.exists():               # fehlende Ordner merken, um sie bei Fehlern zu entfernen
                    neue_ordner.append(q)
                    q = q.parent
                p.parent.mkdir(parents=True, exist_ok=True)
                if vorher[p] is None or vorher[p] != (inhalt if isinstance(inhalt, bytes) else inhalt.encode("utf-8")):
                    self._schreibe(p, inhalt)
            return self._commit(pfade, nachricht, wer)
        except BaseException:
            self.git("reset", "-q", "--", *rel, pruefen=False)
            for p, alt in vorher.items():
                try:
                    if alt is None:
                        if p.is_file() and not p.is_symlink():
                            p.unlink()
                    elif p.read_bytes() != alt:
                        self._schreibe(p, alt)
                except OSError:
                    pass
            for o in sorted(set(neue_ordner), key=lambda x: len(x.parts), reverse=True):
                try:
                    o.rmdir()
                except OSError:
                    pass
            raise

    # ---------- Seiten (feste und freie, Impressum-Angaben, Fuß) ----------

    def seiten_ordner(self):
        p = self.inhalt / "seiten"
        self._innerhalb(p, self.inhalt)
        return p

    def rechtliches_ordner(self):
        p = self.inhalt / "rechtliches"
        self._innerhalb(p, self.inhalt)
        return p

    def seiten_stand(self):
        """Kennung des letzten Commits an Seiten und Angaben (Konflikterkennung beim Speichern)."""
        return self.git("log", "-1", "--format=%H", "--", self.rel(self.seiten_ordner()),
                        self.rel(self.rechtliches_ordner())).strip()

    def _seiten_namen(self):
        return list(seiten.FEST) + seiten.freie_namen(self.wurzel)

    def seiten_lade(self):
        """Alles für den Bereich „Seiten“: Liste, Texte, Angaben, Fuß, Hinweise."""
        self.seiten_ordner()
        self.rechtliches_ordner()
        try:
            alle = seiten.lade_alle(self.wurzel)
            recht = rechtliches.lade(self.wurzel)
            allgemein = seiten.lade_allgemein(self.wurzel)
        except (seiten.Datenfehler, mini_md.UnsicheresHTML, ValueError, OSError) as e:
            raise Eingabefehler(str(e))
        liste = []
        for n, sd in alle.items():
            fest = seiten.ist_fest(n)
            liste.append({"name": n, "fest": fest, "label": seiten.FEST[n]["label"] if fest else sd["kopf"]["titel"],
                          "url": seiten.FEST[n]["url"] if fest else f"/de/{n}/", "kopf": sd["kopf"], "text": sd["text"]})
        return {"seiten": liste, "recht": recht, "allgemein": allgemein, "warnungen": seiten.warnungen(allgemein, alle),
                "stand": self.seiten_stand()}

    def seiten_pruefe(self, daten):
        """Prüft gesendete Teile {seiten: {name: {kopf, text}}, recht: {impressum, datenschutz}, allgemein: {...}} und
        gibt die bereinigte Kopie zurück (nur, was gesendet wurde)."""
        if not isinstance(daten, dict):
            raise Eingabefehler("Objekt erwartet")
        fremd = set(daten) - {"seiten", "recht", "allgemein", "stand", "nachricht", "seite"}
        if fremd:
            raise Eingabefehler(f"Unbekannte Felder: {', '.join(sorted(fremd))}")
        aus = {}
        try:
            roh = daten.get("seiten", {})
            if not isinstance(roh, dict) or len(roh) > 40:
                raise Eingabefehler("Seiten: Objekt erwartet")
            vorhanden = self._seiten_namen()
            res = seiten.reservierte(self.wurzel)
            aus["seiten"] = {}
            for name, sd in roh.items():
                if name not in vorhanden:
                    raise Eingabefehler("Unbekannte Seite")
                aus["seiten"][name] = seiten.pruefe_seite(name, sd, res)
            if "recht" in daten:
                aus["recht"] = rechtliches.pruefe(daten["recht"])
            if "allgemein" in daten:
                aus["allgemein"] = seiten.pruefe_allgemein(daten["allgemein"])
        except (seiten.Datenfehler, mini_md.UnsicheresHTML) as e:
            raise Eingabefehler(str(e))
        return aus

    def speichere_seiten(self, daten, wer):
        with self.gesperrt():
            self._zweig_pruefen()
            stand = daten.get("stand") if isinstance(daten, dict) else None
            if stand is not None and stand != self.seiten_stand():
                raise Konflikt("Seiten wurden inzwischen anders geändert. Bitte neu laden.")
            nachricht = daten.get("nachricht") if isinstance(daten, dict) else None
            if nachricht is not None and (not isinstance(nachricht, str) or len(nachricht) > 200):
                raise Eingabefehler("Beschreibung der Änderung: Text bis 200 Zeichen")
            neu = self.seiten_pruefe(daten)
            dateien = {}
            so, ro = self.seiten_ordner(), self.rechtliches_ordner()
            for name, sd in neu.get("seiten", {}).items():
                dateien[so / f"{name}.md"] = seiten.dateitext(sd)
            if "recht" in neu:
                for n, text in rechtliches.dateitexte(neu["recht"]).items():
                    dateien[ro / n] = text
            if "allgemein" in neu:
                dateien[so / "allgemein.json"] = seiten.allgemein_text(neu["allgemein"])
            if not dateien:
                raise Eingabefehler("Nichts zu speichern")
            for p in dateien:
                self._innerhalb(p, self.inhalt)
            text = re.sub(r"[\x00-\x1f]+", " ", nachricht or "").strip() or "Editor: Seiten bearbeitet"
            commit = self._aendern(dateien, text, wer)
            return {"commit": commit, "stand": self.seiten_stand()}

    def neue_freie_seite(self, felder, wer):
        with self.gesperrt():
            self._zweig_pruefen()
            if not isinstance(felder, dict) or set(felder) - {"name", "titel", "fussmenue"}:
                raise Eingabefehler("Felder name, titel und fussmenue erwartet")
            try:
                name = seiten.pruefe_neuer_name(felder.get("name"), seiten.reservierte(self.wurzel))
                text = ("Hier steht der Text der Seite. Überschriften mit `##` teilen sie in Abschnitte.\n")
                sd = seiten.pruefe_seite(name, {"kopf": {"titel": felder.get("titel"),
                                                         "fussmenue": "ja" if felder.get("fussmenue") else ""},
                                                "text": text})
            except (seiten.Datenfehler, mini_md.UnsicheresHTML) as e:
                raise Eingabefehler(str(e))
            p = self.seiten_ordner() / f"{name}.md"
            self._innerhalb(p, self.inhalt)
            if p.exists() or p.is_symlink():
                raise Eingabefehler("Seite gibt es schon")
            commit = self._aendern({p: seiten.dateitext(sd)}, f"Editor: Seite {name} angelegt", wer)
            return {"commit": commit, "name": name, "stand": self.seiten_stand()}

    def stand(self, modul, thema):
        """Kennung des letzten Commits der Seite (für die Konflikterkennung beim Speichern)."""
        o = self.ordner(modul, thema)
        return self.git("log", "-1", "--format=%H", "--", self.rel(o)).strip()

    # ---------- Lesen ----------

    def module(self):
        return json.loads((self.inhalt / "module.json").read_text(encoding="utf-8"))

    def uebersicht(self):
        """Module mit Themen, je Thema: vorhanden (Artefakt da), Status."""
        daten = self.module()
        for m in daten["module"]:
            for t in m["themen"]:
                p = self.artefakte / m["id"] / t["id"] / "artefakt.json"
                t["artefakt"] = p.is_file()
                if t["artefakt"]:
                    meta = json.loads(p.read_text(encoding="utf-8"))
                    t["council"] = meta.get("council", {}).get("status", "nicht geprueft")
        return daten

    def lade(self, modul, thema):
        o = self.ordner(modul, thema)
        d = artefakt_daten.lade(o)
        d["widget"] = (o / "widget.js").is_file()
        d["stand"] = self.stand(modul, thema)
        return d

    # ---------- Prüfen ----------

    @staticmethod
    def _meta_aendern(meta, neu):
        """Übernimmt nur die im Editor bearbeitbaren Felder aus neu in meta (Kopie)."""
        if not isinstance(neu, dict):
            raise Eingabefehler("Einstellungen: Objekt erwartet")
        m = copy.deepcopy(meta)

        def text(wert, feld, max_len, leer_ok=False):
            try:
                return artefakt_daten._text(wert, feld, max_len, leer_ok)
            except artefakt_daten.Datenfehler as e:
                raise Eingabefehler(str(e))

        def textliste(wert, feld, max_n):
            if not isinstance(wert, list) or len(wert) > max_n:
                raise Eingabefehler(f"{feld}: Liste mit höchstens {max_n} Einträgen")
            return [text(x, feld, 400) for x in wert]

        if "titel" in neu:
            m["titel"] = {**m.get("titel", {}), "de": text(neu["titel"], "Titel", 160)}
        if "kurzbeschreibung" in neu:
            m["kurzbeschreibung"] = {**m.get("kurzbeschreibung", {}), "de": text(neu["kurzbeschreibung"], "Kurzbeschreibung", 400)}
        if "modulbezug" in neu:
            m["modulbezug"] = {**m.get("modulbezug", {}), "de": text(neu["modulbezug"], "Modulbezug", 400, True)}
        if "lernziele" in neu:
            m["lernziele"] = {**m.get("lernziele", {}), "de": textliste(neu["lernziele"], "Lernziele", 12)}
        if "pfad" in neu:
            m["pfad"] = textliste(neu["pfad"], "Pfad", 6)
        if "aufwand_min" in neu:
            a = neu["aufwand_min"]
            if isinstance(a, bool) or not isinstance(a, int) or not 1 <= a <= 600:
                raise Eingabefehler("Aufwand: ganze Minuten von 1 bis 600")
            m["aufwand_min"] = a
        if "version" in neu:
            v = text(neu["version"], "Version", 20)
            if not re.fullmatch(r"\d+\.\d+\.\d+", v):
                raise Eingabefehler("Version: Form 1.2.3")
            m["version"] = v
        if "status" in neu:
            alt = m.get("council", {}).get("status", "nicht geprueft")
            if neu["status"] != alt:
                if neu["status"] not in EDITIERBAR_STATUS:
                    raise Eingabefehler("Status: Entwurf oder im Council (freigeben kann nur der Council)")
            m.setdefault("council", {})["status"] = neu["status"]
        fremd = set(neu) - {"titel", "kurzbeschreibung", "modulbezug", "lernziele", "pfad", "aufwand_min",
                            "version", "status"}
        if fremd:
            raise Eingabefehler(f"Einstellungen: unbekannte Felder {', '.join(sorted(fremd))}")
        return m

    def pruefe_teile(self, modul, thema, teile):
        """Prüft gesendete Teile (inhalt, aufgaben, kurzfragen, meta) und gibt die vollständigen Daten zurück."""
        o = self.ordner(modul, thema)
        alt = artefakt_daten.lade(o)
        if not isinstance(teile, dict):
            raise Eingabefehler("Objekt erwartet")
        fremd = set(teile) - {"inhalt", "aufgaben", "kurzfragen", "meta", "stand", "nachricht"}
        if fremd:
            raise Eingabefehler(f"Unbekannte Felder: {', '.join(sorted(fremd))}")
        neu = {
            "inhalt": teile.get("inhalt", alt["inhalt"]),
            "aufgaben": teile.get("aufgaben", alt["aufgaben"]),
            "kurzfragen": teile.get("kurzfragen", alt["kurzfragen"]),
            "meta": self._meta_aendern(alt["meta"], teile["meta"]) if "meta" in teile else alt["meta"],
        }
        try:
            artefakt_daten._text(neu["inhalt"], "Text", 200_000, leer_ok=False)
            artefakt_daten.abschnitte_html(neu["inhalt"], neu["aufgaben"], neu["kurzfragen"])
        except (artefakt_daten.Datenfehler, mini_md.UnsicheresHTML) as e:
            raise Eingabefehler(str(e))
        neu["meta"]["_ordner"] = o
        return neu

    # ---------- Schreiben ----------

    def _schreibe(self, pfad, text):
        """Atomar schreiben: neue temporäre Datei mit Zufallsnamen (exklusiv angelegt) im selben Ordner,
        dann umbenennen. Ein vorhandener Symlink am Ziel wird ersetzt, nie verfolgt."""
        daten = text if isinstance(text, bytes) else text.encode("utf-8")
        fd, tmp = tempfile.mkstemp(prefix=f".{pfad.name}.", suffix=".editor-tmp", dir=pfad.parent)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(daten)
            os.chmod(tmp, 0o644 if pfad.suffix != ".py" else 0o755)
            os.replace(tmp, pfad)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    def speichere(self, modul, thema, teile, wer):
        with self.gesperrt():
            self._zweig_pruefen()
            o = self.ordner(modul, thema)
            stand = teile.get("stand") if isinstance(teile, dict) else None
            if stand is not None and stand != self.stand(modul, thema):
                raise Konflikt("Die Seite wurde inzwischen anders geändert. Bitte neu laden.")
            nachricht = teile.get("nachricht") if isinstance(teile, dict) else None
            if nachricht is not None and (not isinstance(nachricht, str) or len(nachricht) > 200):
                raise Eingabefehler("Beschreibung der Änderung: Text bis 200 Zeichen")
            neu = self.pruefe_teile(modul, thema, teile)
            meta = {k: v for k, v in neu["meta"].items() if not k.startswith("_")}
            alt_meta = json.loads((o / "artefakt.json").read_text(encoding="utf-8"))
            if alt_meta.get("council", {}).get("status") == "freigegeben":
                # jede Änderung an einer freigegebenen Seite macht sie wieder zum Entwurf
                meta.setdefault("council", {})["status"] = "nicht geprueft"
            dateien = {
                o / "inhalt.de.md": neu["inhalt"],
                o / "aufgaben.json": _json_text(neu["aufgaben"]),
                o / "kurzfragen.json": _json_text(neu["kurzfragen"]),
                o / "artefakt.json": _json_text(meta),
            }
            for p in dateien:
                self._innerhalb(p, self.artefakte)
            text = re.sub(r"[\x00-\x1f]+", " ", nachricht or "").strip() or f"Editor: {meta['titel']['de']} bearbeitet"
            commit = self._aendern(dateien, text, wer)
            return {"commit": commit, "stand": self.stand(modul, thema)}

    def verlauf(self, modul, thema, anzahl=50):
        o = self.ordner(modul, thema)
        aus = self.git("log", f"-n{int(anzahl)}", "--format=%H%x1f%an%x1f%aI%x1f%s", "--", self.rel(o))
        eintraege = []
        for zeile in aus.splitlines():
            h, name, zeit, betreff = zeile.split("\x1f", 3)
            eintraege.append({"commit": h, "autor": name, "zeit": zeit, "nachricht": betreff})
        return eintraege

    def stand_von(self, modul, thema, commit):
        """Inhalt der Seite zu einem früheren Commit (zum Ansehen vor dem Zurücksetzen)."""
        if not isinstance(commit, str) or not HASH.match(commit):
            raise Eingabefehler("Ungültige Commit-Kennung")
        o = self.ordner(modul, thema)
        if commit not in {e["commit"] for e in self.verlauf(modul, thema, 500)}:
            raise Eingabefehler("Commit gehört nicht zum Verlauf dieser Seite")
        teile = {}
        for datei, schluessel, leer in (("inhalt.de.md", "inhalt", ""), ("aufgaben.json", "aufgaben", None),
                                        ("kurzfragen.json", "kurzfragen", None), ("artefakt.json", "meta", None)):
            r = self.git("show", f"{commit}:{self.rel(o / datei)}", pruefen=False)
            teile[schluessel] = r if schluessel == "inhalt" else (json.loads(r) if r else leer)
        return teile

    def zuruecksetzen(self, modul, thema, commit, wer):
        """Stellt die Seite auf den Stand eines früheren Commits und committet das als neue Änderung.
        Der Freigabestatus wird dabei nie übernommen: eine zurückgesetzte Seite ist wieder Entwurf."""
        with self.gesperrt():
            self._zweig_pruefen()
            alt = self.stand_von(modul, thema, commit)
            o = self.ordner(modul, thema)
            jetzt = artefakt_daten.lade(o)
            ziel = {k: (alt[k] if alt[k] not in (None, "") else jetzt[k]) for k in ("inhalt", "aufgaben", "kurzfragen", "meta")}
            ziel["meta"] = copy.deepcopy(ziel["meta"])
            if ziel["meta"].get("council", {}).get("status") == "freigegeben":
                ziel["meta"]["council"]["status"] = "nicht geprueft"
            try:
                artefakt_daten.abschnitte_html(ziel["inhalt"], ziel["aufgaben"], ziel["kurzfragen"])
            except (artefakt_daten.Datenfehler, mini_md.UnsicheresHTML, ValueError, KeyError, TypeError) as e:
                raise Eingabefehler(f"Dieser Stand passt nicht mehr zum heutigen Format: {e}")
            dateien = {
                o / "inhalt.de.md": ziel["inhalt"],
                o / "aufgaben.json": _json_text(ziel["aufgaben"]),
                o / "kurzfragen.json": _json_text(ziel["kurzfragen"]),
                o / "artefakt.json": _json_text(ziel["meta"]),
            }
            for p in dateien:
                self._innerhalb(p, self.artefakte)
            return {"commit": self._aendern(dateien, f"Editor: Seite {modul}/{thema} auf Stand {commit[:9]} zurückgesetzt", wer),
                    "stand": self.stand(modul, thema)}

    # ---------- Module, Landkarte, neue Seiten ----------

    def _pruefe_module(self, daten):
        if not isinstance(daten, dict) or set(daten) != {"module"} or not isinstance(daten["module"], list):
            raise Eingabefehler("Modulliste: {\"module\": [...]} erwartet")
        if len(daten["module"]) > 50:
            raise Eingabefehler("Höchstens 50 Module")
        ids = set()
        for m in daten["module"]:
            if not isinstance(m, dict) or set(m) - {"id", "titel", "kurz", "status", "themen"}:
                raise Eingabefehler("Modul: Felder id, titel, kurz, status, themen")
            _name(m.get("id"), "Modul-Kennung")
            if m["id"] in ids:
                raise Eingabefehler(f"Modul {m['id']} doppelt")
            ids.add(m["id"])
            for feld, n in (("titel", 160), ("kurz", 600)):
                try:
                    artefakt_daten._text(m.get(feld), f"Modul {m['id']}: {feld}", n, leer_ok=(feld == "kurz"))
                except artefakt_daten.Datenfehler as e:
                    raise Eingabefehler(str(e))
            if m.get("status") not in MODUL_STATUS:
                raise Eingabefehler(f"Modul {m['id']}: Status verfuegbar oder in Vorbereitung")
            if not isinstance(m.get("themen"), list) or len(m["themen"]) > 80:
                raise Eingabefehler(f"Modul {m['id']}: Themenliste fehlt oder zu lang")
            tids = set()
            for t in m["themen"]:
                if not isinstance(t, dict) or set(t) != {"id", "titel", "status"}:
                    raise Eingabefehler("Thema: Felder id, titel, status")
                _name(t["id"], "Thema-Kennung")
                if t["id"] in tids:
                    raise Eingabefehler(f"Thema {t['id']} doppelt in {m['id']}")
                tids.add(t["id"])
                try:
                    artefakt_daten._text(t["titel"], f"Thema {t['id']}: Titel", 200, leer_ok=False)
                except artefakt_daten.Datenfehler as e:
                    raise Eingabefehler(str(e))
                if t["status"] not in MODUL_STATUS:
                    raise Eingabefehler(f"Thema {t['id']}: Status verfuegbar oder in Vorbereitung")
                if t["status"] == "verfuegbar" and not (self.artefakte / m["id"] / t["id"] / "artefakt.json").is_file():
                    raise Eingabefehler(f"Thema {t['id']} kann erst verfügbar sein, wenn die Seite angelegt ist")
        # Artefakte ohne Modul würden den Build brechen
        for p in self.artefakte.glob("*/*/artefakt.json"):
            if p.parent.parent.name not in ids:
                raise Eingabefehler(f"Modul {p.parent.parent.name} hat Seiten und kann nicht fehlen")
        return daten

    def speichere_module(self, daten, wer, stand=None):
        with self.gesperrt():
            self._zweig_pruefen()
            pfad = self.inhalt / "module.json"
            self._innerhalb(pfad, self.inhalt)
            jetzt = self.git("log", "-1", "--format=%H", "--", self.rel(pfad)).strip()
            if stand is not None and stand != jetzt:
                raise Konflikt("Die Landkarte wurde inzwischen geändert. Bitte neu laden.")
            # Hilfsfelder aus uebersicht() entfernen
            sauber = {"module": [{k: v for k, v in m.items()} for m in daten.get("module", [])]} if isinstance(daten, dict) else daten
            if isinstance(sauber, dict):
                for m in sauber["module"]:
                    if isinstance(m, dict) and isinstance(m.get("themen"), list):
                        m["themen"] = [{k: t.get(k) for k in ("id", "titel", "status")} if isinstance(t, dict) else t
                                       for t in m["themen"]]
            self._pruefe_module(sauber)
            commit = self._aendern({pfad: _json_text(sauber)}, "Editor: Landkarte der Module geändert", wer)
            return {"commit": commit,
                    "stand": self.git("log", "-1", "--format=%H", "--", self.rel(pfad)).strip()}

    def module_stand(self):
        return self.git("log", "-1", "--format=%H", "--", "inhalt/module.json").strip()

    def neues_modul(self, felder, wer):
        with self.gesperrt():
            self._zweig_pruefen()
            mid = _name(felder.get("id"), "Modul-Kennung")
            daten = self.module()
            if any(m["id"] == mid for m in daten["module"]):
                raise Eingabefehler("Modul gibt es schon")
            daten["module"].append({"id": mid, "titel": felder.get("titel", ""), "kurz": felder.get("kurz", ""),
                                    "status": "in Vorbereitung", "themen": []})
            self._pruefe_module(daten)
            pfad = self.inhalt / "module.json"
            self._innerhalb(pfad, self.inhalt)
            return {"commit": self._aendern({pfad: _json_text(daten)}, f"Editor: Modul {mid} angelegt", wer)}

    def neue_seite(self, felder, wer):
        with self.gesperrt():
            self._zweig_pruefen()
            mid = _name(felder.get("modul"), "Modul")
            tid = _name(felder.get("thema"), "Thema")
            titel = felder.get("titel")
            try:
                artefakt_daten._text(titel, "Titel", 160, leer_ok=False)
            except artefakt_daten.Datenfehler as e:
                raise Eingabefehler(str(e))
            daten = self.module()
            modul = next((m for m in daten["module"] if m["id"] == mid), None)
            if modul is None:
                raise Eingabefehler("Modul gibt es nicht")
            o = self.ordner(mid, tid, muss_existieren=False)
            if o.exists():
                raise Eingabefehler("Seite gibt es schon")
            vorlagen = Path(__file__).resolve().parent / "vorlagen"
            meta = json.loads((vorlagen / "artefakt.json").read_text(encoding="utf-8"))
            meta.update(id=f"{mid}-{tid}", modul=mid, thema=tid, titel={"de": titel},
                        pfad=[modul["titel"].split(" – ")[0], titel])
            dateien = {
                o / "artefakt.json": _json_text(meta),
                o / "inhalt.de.md": (vorlagen / "inhalt.de.md").read_text(encoding="utf-8"),
                o / "aufgaben.json": _json_text(artefakt_daten.LEER_AUFGABEN),
                o / "kurzfragen.json": _json_text(artefakt_daten.LEER_KURZFRAGEN),
                o / "pruefung.py": (vorlagen / "pruefung.py").read_text(encoding="utf-8"),
            }
            eintrag = next((t for t in modul["themen"] if t["id"] == tid), None)
            if eintrag is None:
                modul["themen"].append({"id": tid, "titel": titel, "status": "in Vorbereitung"})
            mpfad = self.inhalt / "module.json"
            self._innerhalb(mpfad, self.inhalt)
            dateien[mpfad] = _json_text(daten)
            return {"commit": self._aendern(dateien, f"Editor: Seite {mid}/{tid} angelegt", wer)}

    # ---------- Bilder ----------

    def bilder(self):
        if not self.uploads.is_dir():
            return []
        return sorted(p.name for p in self.uploads.iterdir() if p.is_file() and UPLOAD_NAME.match(p.name))

    def bild_hochladen(self, name, daten, wer):
        endung, inhalt = bilder.pruefe_bild(daten, self.max_bild)
        basis = bilder.bereinige_namen(name)
        with self.gesperrt():
            self._zweig_pruefen()
            self.uploads.mkdir(parents=True, exist_ok=True)
            self._innerhalb(self.uploads, self.wurzel / "static/img")
            for i in range(1, 1000):
                datei = f"{basis}{'' if i == 1 else f'-{i}'}{endung}"
                ziel = self.uploads / datei
                if not ziel.exists():
                    break
            else:
                raise Eingabefehler("Zu viele Bilder mit diesem Namen")
            if not UPLOAD_NAME.match(datei):
                raise Eingabefehler("Ungültiger Dateiname")
            self._innerhalb(ziel, self.uploads)
            if ziel.exists() or ziel.is_symlink():          # nie eine vorhandene Datei überschreiben
                raise Konflikt("Bild gibt es schon")
            commit = self._aendern({ziel: inhalt}, f"Editor: Bild {datei} hochgeladen", wer)
            return {"name": datei, "pfad": f"/static/img/uploads/{datei}", "commit": commit}

    def bild_datei(self, name):
        if not isinstance(name, str) or not UPLOAD_NAME.match(name):
            raise Eingabefehler("Ungültiger Bildname")
        p = self.uploads / name
        self._innerhalb(p, self.uploads)
        if not p.is_file():
            raise Eingabefehler("Bild nicht gefunden")
        return p
