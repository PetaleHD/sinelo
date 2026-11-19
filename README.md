# Sinelo

Ruhige, werbefreie Lernplattform für Elektrotechnik-Grundlagen (Domain sinelo.org).
Erste Fassung: statische Seite, ein vollständiges Thema (Regelungstechnik, PT1-Sprungantwort).
Stand: Entwurf, nichts veröffentlicht. Kein Angebot der TU Braunschweig.

## Aufbau

```
build.py                  Python-Build (Jinja2): Vorlagen + Inhalte -> dist/
mini_md.py                kleiner Markdown-Umsetzer für Artefakt-Texte
tokens.json               Design System „Lehrbuch Dunkelgrün“ (verbindlich)
tools/tokens_css.py       erzeugt tokens.css aus tokens.json
tools/logo_verkleinern.py verkleinert die Logos für das Web (reines Python, nur Skalieren)
templates/                Seitenvorlagen (Basis, Start, Module, Thema, Impressum, Datenschutz, Lizenzen, EN)
static/css/site.css       Seitenstil, nur Tokens
static/js/                Bausteine <lp-…> (Vanilla Web Components), Reiter, Pomodoro, Lernplan, Service-Worker-Start
static/sw.template.js     Service Worker, Version und Dateiliste setzt build.py
static/img/               verkleinerte Logos (Kopfleiste, grüne Fassung)
vendor/                   KaTeX 0.16.11 und Schriften (Nunito Sans, Source Code Pro) lokal, mit Lizenzen
inhalt/module.json        Modulübersicht (Landkarte)
artefakte/<modul>/<thema>/  Artefakt-Format: artefakt.json, inhalt.de.md, widget.js, pruefung.py
tests/                    pytest für Build, tokens.css, CSP-Tauglichkeit, Kontraste
```

Sprachpfade: `/de/` (vollständig), `/en/` (nur Hinweis „folgt“). Es gibt keine Cookies, keinen Tracker und keine
Fremdserver zur Laufzeit; Schriften und KaTeX kommen von der eigenen Domain. Die Seiten kommen ohne Inline-Skripte
und ohne `style`-Attribute aus (CSP-tauglich, siehe `dist/_headers`).

## Bauen

```
python3 build.py          # schreibt dist/ (in .gitignore)
python3 -m pytest -q      # Tests
python3 artefakte/regelungstechnik/pt1-sprungantwort/pruefung.py   # Council-Stufe 2 für das Artefakt
```

Benötigt nur Python 3 und Jinja2. Keine Node-Abhängigkeit. Logos neu verkleinern (nur bei neuem Original nötig):
`python3 tools/logo_verkleinern.py ~/sinelo-quellen static/img`.

## Lokale Vorschau (nur zum Testen)

```
cd dist && python3 -m http.server 8765 --bind 127.0.0.1
# im Browser http://127.0.0.1:8765/ , danach mit Strg+C beenden
```

Die Seite erwartet die Wurzel einer Domain (absolute Pfade wie `/static/...`), daher nicht in einem Unterordner ausliefern.

## Neues Artefakt anlegen

Ordner `artefakte/<modul>/<thema>/` mit `artefakt.json`, `inhalt.de.md`, `widget.js`, `pruefung.py` anlegen,
das Thema in `inhalt/module.json` auf „verfuegbar“ setzen, `python3 build.py`. Im Markdown: `## Reitername` teilt in Reiter,
`$…$` und `$$…$$` sind Formeln, Bausteine `<lp-…>` stehen als eigene Blöcke (durch Leerzeile getrennt).
Artefakte nutzen nur Tokens (Test `test_keine_festen_farben_in_stil_und_skripten`).

## Abweichungen vom Konzept (bewusst)

- Kein Astro/Node: statischer Python-Build mit Jinja2, kein Playwright-Test (`tests.spec.ts` fehlt).
- Nur ein Design (hell); Dunkelvariante und Designwechsel stehen noch aus.
- Suche und Formelsammlung in der Kopfleiste sind nicht gebaut (Formelsammlung als „in Vorbereitung“ markiert, Suche fehlt).
- `pruefung.py` rechnet mit reinem Python, weil NumPy/SymPy auf dem Pi nicht installiert sind.

## Offene Punkte

- **Hosting:** noch nicht entschieden (Cloudflare Pages, Hetzner o. a.). `dist/_headers` enthält CSP und Sicherheits-Header
  als Vorlage; `frame-ancestors` geht nur als HTTP-Header. Domain sinelo.org, DNS und HTTPS offen.
- **Council-Pipeline:** Stufe 1 (Playwright, axe-core, Screenshots), Stufe 3 (Gutachter), Stufe 4 (Freigabe), CI-Runner. Das Artefakt
  steht auf „nicht geprueft“ und ist auf der Seite als Entwurf gekennzeichnet.
- **Englisch:** nur Hinweisseite; Übersetzung und Sprach-Gutachter fehlen.
- **KI-Tutor:** zurückgestellt, nur Platzhalter-Karte ohne Aufruf. Backend, Konten, Kontingent, Bezahlung fehlen.
- **Rechtliches:** Impressum und Datenschutz sind Gerüste mit `[AUSFÜLLEN]`; Lizenz der eigenen Inhalte festlegen.
- **Logo:** Grün im Logo (#375F4B) weicht von `brand` (#1F6B4F) ab; SVG-Fassung und quadratisches App-Symbol fehlen
  (das Manifest nutzt vorläufig die 3:2-Fassung).
- **Funktionen laut Konzept, noch nicht gebaut:** Fokusmodus, Fortschritt pro Thema, Spaced Repetition, automatischer Lernplan,
  Pomodoro-Statistik, PDF-Export, Fehler-melden-Knopf, `lp-schaltbild` (nur Stub).
- **Mobil:** Layout ist auf schmale Bildschirme ausgelegt (Seitenleiste unter dem Inhalt), aber ohne Browser-Test auf dem Pi
  nur per Code geprüft.
