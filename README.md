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
tools/logo_verkleinern.py verkleinert die Logos für das Web (reines Python, nur Skalieren; nicht mehr im Einsatz, seit das Logo als SVG vorliegt)
tools/logo_svg_erzeugen.py erzeugt die Logo-SVGs aus den Messwerten (tools/logo_masse.py, logo_welle_*.json); braucht fontTools (nur dort)
tools/symbol_png_erzeugen.py erzeugt die PNG-Symbole für das Manifest in reinem Python (kein Rasterizer)
tools/logo_vergleich_bauen.py baut tools/logo-vergleich/index.html (PNG und SVG im Sichtvergleich)
templates/                Seitenvorlagen (Basis, Start, Module, Thema, Impressum, Datenschutz, Lizenzen, EN)
static/css/site.css       Seitenstil, nur Tokens
static/js/                Bausteine <lp-…> (Vanilla Web Components), Reiter, Pomodoro, Lernplan, Service-Worker-Start
static/sw.template.js     Service Worker, Version und Dateiliste setzt build.py
static/img/               Logo als SVG (sinelo-logo.svg für die Kopfleiste, sinelo-logo-gruen.svg, sinelo-symbol.svg), PNG-Symbole 192/512,
                          die älteren verkleinerten PNGs (sinelo-logo-kopf.png, sinelo-logo-gruen.png) werden nicht mehr verwendet
vendor/                   KaTeX 0.16.11 und Schriften (Nunito Sans, Source Code Pro) lokal, mit Lizenzen
inhalt/module.json        Modulübersicht (Landkarte)
artefakte/<modul>/<thema>/  Artefakt-Format: artefakt.json, inhalt.de.md, widget.js, pruefung.py
                          Module: regelungstechnik (1 Thema), get (5 Seiten, siehe „GET-Modul“)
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

Benötigt nur Python 3 und Jinja2. Keine Node-Abhängigkeit.

## Logo

Das Logo ist nach den PNG-Vorlagen (`~/sinelo-quellen`) als SVG neu gezeichnet, ohne `<text>`-Elemente. Quadrat, Welle und
Buchstaben sind aus den Pixeln der Vorlagen vermessen (Kanten auf Teilpixel genau, Welle als Sinus per Flächenvergleich angepasst);
die Wortmarke besteht aus Nunito-Sans-ExtraBold-Pfaden, jeder Buchstabe ist auf die gemessene Hülle skaliert. Das „i“ (Stamm plus Kreis)
und das „l“ (schlichter Strich) sind aus einfachen Formen gebaut, weil die Vorlage sie so zeigt. Die grüne und die transparente PNG haben
unterschiedliche Proportionen und sind getrennt vermessen. Die Farbe ist **brand (#1F6B4F)** statt des Grüns der PNGs (#375F4B), wie im
Konzept vorgesehen (Logo-Grün und Markenfarbe angleichen); die Kopfleiste und das Logo sind damit gleich grün.
Näherung an die Vorlage (Flächenvergleich, Deckung 0 bis 1): Quadrat mit Welle etwa 0,97 bis 0,98, Wortmarke etwa 0,91, Welle allein etwa 0,85
(die Vorlage hat an den Wellenenden kleine Verdickungen und leicht unsymmetrische Formen; beim S, e und den Enden gibt es sichtbare
Unterschiede zur Vorlagenschrift). Sichtvergleich: `python3 tools/logo_vergleich_bauen.py`, dann siehe Kopf der Datei.
Neu erzeugen (nur nötig, wenn sich Maße oder Farbe ändern; fontTools und brotli nur in einer temporären venv):
`python3 -m venv /tmp/venv && /tmp/venv/bin/pip install fonttools brotli && /tmp/venv/bin/python tools/logo_svg_erzeugen.py`
und `python3 tools/symbol_png_erzeugen.py` für die Manifest-PNGs.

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

## GET-Modul

Modul „GET – Grundlagen der Elektrotechnik“ steht in der Modulübersicht vor der Regelungstechnik. Fünf Seiten unter `artefakte/get/`:
`grundlagen`, `gleichstromnetzwerke`, `elektrostatik`, `stroemungsfeld`, `spannungsteiler`. Jede Seite zeigt unten die Landkarte des Moduls
(`templates/thema.html`). Die Seiten sind aus privaten Lernvorlagen (`~/sinelo-quellen/get`, nur gelesen) neu geschrieben: Methoden und Fachwissen
sind übernommen, Aufgaben, Zahlen und Texte sind neu. Alle Seiten tragen `"originalitaet": "ungeprüft"` in `artefakt.json` (mit Notiz zur eigenen
Einschätzung) und sind als Entwurf gekennzeichnet. Ihre `pruefung.py` rechnet jede Zahl auf einem zweiten Weg nach (Knotenpotential mit
Gauß-Verfahren, numerische Integration, Abtastung), `python3 -m pytest -q` führt sie alle aus. Schaltbilder fehlen, solange `lp-schaltbild`
nur ein Stub ist; die Schaltungen sind im Text beschrieben.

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
- **Logo:** SVG-Fassungen und quadratisches Symbol sind da (Abschnitt „Logo“), mit brand-Grün. Offen: Luis prüft den Sichtvergleich
  (`tools/logo-vergleich/`), ob die Näherung als „identisch“ genügt; die alten PNGs in `static/img/` sind unbenutzt und könnten entfernt werden.
- **Funktionen laut Konzept, noch nicht gebaut:** Fokusmodus, Fortschritt pro Thema, Spaced Repetition, automatischer Lernplan,
  Pomodoro-Statistik, PDF-Export, Fehler-melden-Knopf, `lp-schaltbild` (nur Stub).
- **Mobil:** Layout ist auf schmale Bildschirme ausgelegt (Seitenleiste unter dem Inhalt), aber ohne Browser-Test auf dem Pi
  nur per Code geprüft.
