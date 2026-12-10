# Sinelo

Ruhige, werbefreie Lernplattform für Elektrotechnik-Grundlagen (Domain sinelo.org).
Erste Fassung: statische Seite, ein vollständiges Thema (Regelungstechnik, PT1-Sprungantwort).
Stand: Entwurf, nichts veröffentlicht. Kein Angebot der TU Braunschweig.

## Aufbau

```
build.py                  Python-Build (Jinja2): Vorlagen + Inhalte -> dist/
mini_md.py                kleiner Markdown-Umsetzer für Artefakt-Texte
artefakt_daten.py         Aufgaben/Kurzfragen als Daten: Schema, Prüfung, HTML der Bausteine
rechtliches.py            Angaben für Impressum und Datenschutz: Felder, Prüfung, Variablen
seiten.py                 feste und freie Seiten als Markdown-Daten: Kopf, Variablen, Abschnitte, Fuß, Hinweise
editor/                   Web-Editor (Abschnitt „Editor“), Dienst sinelo-editor
tokens.json               Design System „Lehrbuch Dunkelgrün“ (verbindlich)
tools/tokens_css.py       erzeugt tokens.css aus tokens.json
tools/pruefcode_lauf.py   führt alle pruefung.py aus (Council-Stufe 2), Zeitlimit je Artefakt (--zeitlimit, Standard 300 s)
tools/logo_verkleinern.py verkleinert die Logos für das Web (reines Python, nur Skalieren; nicht mehr im Einsatz, seit das Logo als SVG vorliegt)
tools/logo_svg_erzeugen.py erzeugt die Logo-SVGs aus den Messwerten (tools/logo_masse.py, logo_welle_*.json); braucht fontTools (nur dort)
tools/symbol_png_erzeugen.py erzeugt die PNG-Symbole für das Manifest in reinem Python (kein Rasterizer)
tools/logo_vergleich_bauen.py baut tools/logo-vergleich/index.html (PNG und SVG im Sichtvergleich)
templates/                Seitenvorlagen (Basis, Seite (Start, Impressum, Datenschutz, Lizenzen, EN und freie Seiten), Module, Thema)
static/css/site.css       Seitenstil, nur Tokens
static/js/                Bausteine <lp-…> (Vanilla Web Components), Reiter, Pomodoro, Lernplan, Service-Worker-Start
static/sw.template.js     Service Worker, Version und Dateiliste setzt build.py
static/img/               Logo als SVG (sinelo-logo.svg für die Kopfleiste, sinelo-logo-gruen.svg, sinelo-symbol.svg), PNG-Symbole 192/512,
                          die älteren verkleinerten PNGs (sinelo-logo-kopf.png, sinelo-logo-gruen.png) werden nicht mehr verwendet
vendor/                   KaTeX 0.16.11 und Schriften (Nunito Sans, Source Code Pro) lokal, mit Lizenzen
inhalt/module.json        Modulübersicht (Landkarte)
inhalt/rechtliches/       impressum.json, datenschutz.json (Angaben, als Variablen {{name}} usw. in den Seitentexten nutzbar)
inhalt/seiten/            startseite.md, module.md, impressum.md, datenschutz.md, lizenzen.md, en-start.md, freie Seiten <name>.md,
                          allgemein.json (Fußtext, Fußlinks, Entwurfs-Hinweis); seiten.py prüft und rendert
artefakte/<modul>/<thema>/  Artefakt-Format: artefakt.json, inhalt.de.md, aufgaben.json, kurzfragen.json,
                          pruefung.py, widget.js (nur bei Simulationen)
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
python3 tools/pruefcode_lauf.py   # alle pruefung.py: je Artefakt ok/FEHLER/OHNE, Exit-Code != 0 bei Fehlern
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

Am einfachsten im Editor („Neue Seite“). Von Hand: Ordner `artefakte/<modul>/<thema>/` mit `artefakt.json`, `inhalt.de.md`,
`aufgaben.json`, `kurzfragen.json` und `pruefung.py` anlegen (Vorlagen in `editor/vorlagen/`), `widget.js` nur für
Simulationen, das Thema in `inhalt/module.json` auf „verfuegbar“ setzen, `python3 build.py`.
Im Markdown: `## Reitername` teilt in Reiter, `$…$` und `$$…$$` sind Formeln, `[[aufgaben]]` und `[[kurzfragen]]` setzen
Aufgaben und Kurzfragen ein, Bilder mit `![Alt](/static/img/uploads/name.png)`. HTML-Blöcke (z. B. `<div class="sim">` mit
`<lp-regler>`, `<lp-plot>`, Tabellen) sind nur mit erlaubten Elementen und Attributen möglich (Liste in `mini_md.py`);
`<script>`, `style`, `on…`-Attribute, `javascript:`-Links, Kommentare und `<lp-schritt>`/`<lp-eingabe>`/`<lp-kurzfrage>`
direkt im Text brechen den Build mit einer Meldung ab. Links nur http(s), relativ oder Anker.
Artefakte nutzen nur Tokens (Test `test_keine_festen_farben_in_stil_und_skripten`).

**Aufgaben und Kurzfragen als Daten** (`artefakt_daten.py`):
`aufgaben.json` = `{"aufgaben": [{"titel", "text" (Markdown), "schritte": [{"titel", "hinweis", "offen", "formeln": [TeX],
"erklaerung" (Markdown)}], "antworten": [{"beschriftung" (<i>, <sub>, <sup>, $…$), "richtig", "toleranz" (%), "einheit",
"hinweis_falsch"}]}]}`, `kurzfragen.json` = `{"fragen": [{"frage", "optionen": [...], "richtig" (Index), "erklaerung"}]}`.
Daraus entstehen `<lp-schritt>`, `<lp-eingabe>` und `<lp-kurzfrage>`; die Auswertung der Kurzfragen macht `static/js/kurzfragen.js`.
Die `pruefung.py` lesen die Sollwerte aus `aufgaben.json` und gleichen Zahlen gegen den gebauten Seitentext ab
(`artefakt_daten.seitentext()`). Der Bestand (PT1 und fünf GET-Seiten) wurde mit `tools/aufgaben_migrieren.py`
umgestellt; die Seiten sind byte-gleich bis auf das zusätzliche Skript (Test `test_migration_gibt_gleiche_seiten`).

## GET-Modul

Modul „GET – Grundlagen der Elektrotechnik“ steht in der Modulübersicht vor der Regelungstechnik. Fünf Seiten unter `artefakte/get/`:
`grundlagen`, `gleichstromnetzwerke` (Kapitel 1), `elektrostatik` (Kapitel 2), `stroemungsfeld` (Kapitel 3), `spannungsteiler` (Übung 1.1).
Die Seiten sind **1:1-Übernahmen** der privaten Lernvorlagen (`~/sinelo-quellen/get`, nur gelesen): Aufbau, Reihenfolge, Texte, Formeln,
Aufgaben mit Originalzahlen, Lösungen (Rechenwege zum Aufklappen), Simulationen und Schaltbilder, nur im Sinelo-Design (Kopfleiste, Schriften,
Tokens). Jeder Abschnitt der Vorlage ist ein Reiter. Die Formeln laufen über das lokale KaTeX (`tools/formeln_pruefen.js` prüft jede Formel
mit `node`). Vier Fachfehler der Vorlagen sind korrigiert, dazu zwei Rundungsfehler (siehe `aenderungsvermerk`/Commit). Alle Seiten tragen
`"originalitaet": "ungeprüft"`; die Originalität wird später gesondert geprüft.

- `inhalt.de.md`: Text und Aufgaben als Markdown mit HTML-Blöcken (`<div class="lab">`, `<details class="steps">`, `<svg data-id=…>` als leere
  Zeichenfläche); `$…$` sind KaTeX-Formeln. Im Editor bearbeitbar. Kurzfragen stehen als nummerierte Markdown-Liste plus `<ol class="ans">`.
- `widget.js`: Simulationen und Schaltbilder (Code, nicht im Editor). Nutzt `static/js/get-bausteine.js` (Schaltzeichen `SC.*`, `controls`,
  `tiles`, `rows`, `plot`, `stepper`, `solve`); `artefakt.json` → `"skripte": ["get-bausteine"]` bindet sie ein. Container werden über
  `data-id` gefunden. Farben der Grafiken nur über die Tokens `illu-*` (siehe `tokens.json`).
- `aufgaben.json`/`kurzfragen.json` sind leer, weil die Vorlagen keine Antwortfelder oder Auswahlfragen haben.
- `pruefung.py` rechnet jede Übung mit den Originalzahlen auf einem zweiten Weg nach (Hilfen: `tools/pruefhilfe.py`).

## Editor

Web-Editor „wie bei WordPress“ unter `https://sinelo-editor.board-doctor.dev` (nur mit Cloudflare Access).
Dienst `sinelo-editor` (`deploy/sinelo-editor.service`), läuft als admin auf `127.0.0.1:8096`, Python-Standardbibliothek
plus Jinja2 und PyJWT.

- **Bearbeiten:** links Module und Seiten, rechts Reiter Text (Markdown mit LaTeX), Aufgaben (Lösungsschritte mit Hinweis,
  Formeln, Erklärung; Antwortfelder mit Sollwert, Toleranz, Einheit), Kurzfragen (Frage, Optionen, richtige, Erklärung),
  Einstellungen (Titel, Lernziele, Status Entwurf/im Council), Verlauf. Vorschau im echten Design (gleiche Vorlagen, CSS, Bausteine).
- **Seiten:** links Liste aller festen Seiten (Startseite, Modulübersicht, Impressum, Datenschutz, Lizenzen, englische
  Startseite), der freien Info-Seiten und „Fuß und Hinweise“. Je Seite Titel, Tab-Titel, Meta-Beschreibung, Beschriftung
  und der Text als Markdown (gleiche Abdichtung wie Thementexte, `## Abschnitt`, kein rohes HTML, Links nur http(s),
  mailto, relativ). Datei `inhalt/seiten/<name>.md` mit Kopf (`---` / `titel: …`). Variablen `{{name}}`, `{{anschrift}}`,
  `{{email}}`, `{{telefon}}`, `{{ust_hinweis}}`, `{{aufsicht_register}}`, `{{verantwortlich_abweichend}}`,
  `{{verantwortlicher}}`, `{{kontakt}}` (Werte escaped; leere Pflichtangabe = `[AUSFÜLLEN]`, leere optionale Angabe lässt
  ihre Zeile weg, leere Abschnitte entfallen). Impressum und Datenschutz zeigen zusätzlich das Feld-Formular der Angaben.
  `[[liste]]` auf der Lizenzseite setzt die Bibliotheksliste ein. „Neue Info-Seite“ legt `/de/<name>/` an (optional
  Link im Fuß). Fuß und Hinweise: Fußtext (u. a. Hinweis zur TU Braunschweig), Fußlinks (Impressum, Datenschutz, Lizenzen),
  Entwurfs-Hinweis auf Themenseiten. **Nichts ist gesperrt**; der Editor zeigt nur einen dezenten Hinweis, wenn z. B. der
  Impressum-Link oder eine Pflichtangabe fehlt. Speichern als ein Git-Commit, gleiche Zugangs-, CSRF- und Pfadprüfungen
  wie bei Themenseiten. Neues Modul `seiten.py` steht in der Unit unter `ReadOnlyPaths` (nach `git pull`
  `editor-einrichten.sh` erneut ausführen).
- **Neue Seiten und Module**, Landkarte ordnen (Reihenfolge, Titel, verfügbar/in Vorbereitung), Bilder hochladen
  (PNG, JPEG, WebP, SVG bis 5 MB; Typ am Inhalt erkannt, SVG mit Skripten/Event-Handlern/externen Verweisen abgelehnt
  und bereinigt neu geschrieben, Dateinamen bereinigt, nie überschrieben).
- **Speichern** = Git-Commit nur der betroffenen Dateien, Autor = E-Mail aus dem Access-Token (sonst „Luis“). Gespeichert
  wird nur, wenn im Repo der eingestellte Zweig (`main`) ausgecheckt ist; Arbeitszweige (`claude/…`) bleiben unberührt.
  Verlauf je Seite aus `git log`, „Zurücksetzen“ legt den alten Stand als neuen Commit an.
- **Veröffentlichen:** `build.py`, `pytest` nur für Seiten und Inhalte (Konfig `pytest_dateien`, ohne `tests/test_editor.py`), alle `pruefung.py`, nur bei Grün `rsync` nach `/var/www/sinelo` (wie
  `deploy/veroeffentlichen.sh`). Nie parallel, Zeitlimit je Schritt, Protokoll in der Oberfläche. Vorher geprüft: richtiger
  Zweig, keine fremden Änderungen in der Arbeitskopie, Freigaberegel.
- **Council-Platzhalter:** Status je Seite in `artefakt.json` → `council.status`: `nicht geprueft` (Entwurf), `im council`,
  `freigegeben` (setzt nur der Council, nicht der Editor; jede Änderung macht eine freigegebene Seite wieder zum Entwurf).
  Schalter `entwuerfe_veroeffentlichen` (Standard `true`, solange die ganze Seite hinter Access liegt; vor dem öffentlichen
  Start auf `false`, dann wird nur veröffentlicht, wenn alle Seiten freigegeben sind).

**Sicherheit:** Jede Anfrage braucht ein gültiges `Cf-Access-Jwt-Assertion` (RS256, Schlüssel vom Team
`damp-math-808d.cloudflareaccess.com`, AUD aus `~/.config/sinelo-editor/access.aud`, optional E-Mail-Liste); ohne Token wird
nichts ausgeliefert, auch keine statischen Dateien. Host-Header-Prüfung. Schreiben nur per POST mit passendem `Origin`,
JSON, CSRF-Token (an die Person gebunden) und Größenlimit. Strenge Namensmuster und Auflösen der Pfade (keine Traversal,
keine Symlinks); geschrieben wird nur in `artefakte/`, `inhalt/module.json`, `inhalt/seiten/`, `inhalt/rechtliches/` und `static/img/uploads/`. Git ohne Shell mit
Argumentliste und Zeitlimit. Antworten mit CSP ohne Inline-Skripte, `frame-ancestors 'none'`, `nosniff`, `no-store`.
Die Vorschau ist eine eigene Route mit CSP `sandbox allow-scripts` (eigener, undurchsichtiger Ursprung, auch im neuen
Tab; der Rahmen im Editor hat `sandbox="allow-scripts"` ohne `allow-same-origin`): Skripte der Vorschau erreichen weder
das DOM noch die Schnittstellen des Editors. Weil ein solches Dokument hinter Cloudflare Access nichts nachladen kann,
ist die Vorschau in sich geschlossen (CSS, Schriften, Bilder, Skripte der Seite eingebettet, etwa 1 MB); die CSP erlaubt
genau diese Skripte und Stile über SHA-256-Prüfsummen, dazu `connect-src 'none'`, `worker-src 'none'`.
Dienst gehärtet: vom Home-Verzeichnis nur Repo und
`~/.config/sinelo-editor` sichtbar (`ProtectHome=tmpfs` mit Bind-Mounts), Programmcode, Git-Hooks und
Git-Konfiguration schreibgeschützt, Schreiben nur Repo-Inhalte und `/var/www/sinelo`, `NoNewPrivileges`, `PrivateTmp`,
Syscall-Filter, Speichergrenze. Git ohne Hooks (`core.hooksPath=/dev/null`). Schreibvorgänge sind Transaktionen:
schlägt der Commit fehl, werden Dateien und Index zurückgesetzt; Dateien mit fremden ungespeicherten Änderungen
werden nicht angefasst.

Einstellungen (optional) in `~/.config/sinelo-editor/konfig.json`, Schlüssel und Standardwerte in `editor/konfig.py`
(z. B. `"erlaubte_emails": ["…"]`, `"zweig": "main"`, `"entwuerfe_veroeffentlichen": true`).

### Einrichten (einmalig)

1. **Cloudflare (Luis, Dashboard):**
   - Zero Trust → Networks → Tunnels → der bestehende Tunnel des Pi → Public Hostname hinzufügen:
     `sinelo-editor.board-doctor.dev` → Service `HTTP` → `localhost:8096`.
   - Zero Trust → Access → Applications → Add → Self-hosted: Domain `sinelo-editor.board-doctor.dev`,
     Policy „Allow“ mit Include → Emails → deine E-Mail-Adresse. Sitzungsdauer nach Wunsch (z. B. 24 h).
   - In der Anwendung unter Overview den **Application Audience (AUD) Tag** kopieren.
2. **Als admin:** AUD eintragen und die eigene E-Mail freigeben:
   `mkdir -p ~/.config/sinelo-editor && echo 'AUD-WERT' > ~/.config/sinelo-editor/access.aud && chmod 600 ~/.config/sinelo-editor/access.aud`
   und `~/.config/sinelo-editor/konfig.json` mit `{"erlaubte_emails": ["deine@adresse"]}`.
3. **Als verwalter:** `ssh verwalter@192.168.178.69`, dann `sudo bash /home/admin/sinelo/deploy/einrichten.sh`
   (falls noch nicht geschehen, legt `/var/www/sinelo` an) und `sudo bash /home/admin/sinelo/deploy/editor-einrichten.sh`
   (installiert die Unit, `systemd-analyze verify`, aktiviert und startet den Dienst).
4. Prüfen: `https://sinelo-editor.board-doctor.dev` öffnen, mit der E-Mail anmelden. Ohne Anmeldung muss Cloudflare den
   Zugang verweigern; direkt auf dem Pi liefert `curl -s 127.0.0.1:8096/` ohne Token 421/401.

Änderungen an der Unit: nach `git pull` erneut `editor-einrichten.sh` (kopiert die Unit). Neustart des Dienstes nach
Code-Änderungen: `sudo systemctl restart sinelo-editor` (als verwalter).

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
- **Rechtliches:** Impressum und Datenschutz stehen als Texte in `inhalt/seiten/` und Angaben in `inhalt/rechtliches/` und werden im Editor (Bereich „Seiten“)
  gepflegt. Leere Pflichtfelder (Name, Anschrift, E-Mail) erscheinen als `[AUSFÜLLEN]` mit Hinweis „Gerüst“, leere optionale
  Felder entfallen. Rechtliche Prüfung steht aus; Lizenz der eigenen Inhalte festlegen.
- **Logo:** SVG-Fassungen und quadratisches Symbol sind da (Abschnitt „Logo“), mit brand-Grün. Offen: Luis prüft den Sichtvergleich
  (`tools/logo-vergleich/`), ob die Näherung als „identisch“ genügt; die alten PNGs in `static/img/` sind unbenutzt und könnten entfernt werden.
- **Funktionen laut Konzept, noch nicht gebaut:** Fokusmodus, Fortschritt pro Thema, Spaced Repetition, automatischer Lernplan,
  Pomodoro-Statistik, PDF-Export, Fehler-melden-Knopf, `lp-schaltbild` (nur Stub).
- **Mobil:** Layout ist auf schmale Bildschirme ausgelegt (Seitenleiste unter dem Inhalt), aber ohne Browser-Test auf dem Pi
  nur per Code geprüft.
