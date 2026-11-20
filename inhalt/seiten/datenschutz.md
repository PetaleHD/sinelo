---
titel: Datenschutzerklärung
pfad: Rechtliches
---
## Deutsch – Datenschutzerklärung für sinelo.org

### Wer ist verantwortlich?

Verantwortlich für die Verarbeitung personenbezogener Daten auf sinelo.org ist:

{{name}}
{{anschrift}}

E-Mail für Datenschutzfragen: {{email}}

### Hosting und Aufruf der Website

Ich betreibe Sinelo als privates, nichtkommerzielles Lernprojekt auf einem eigenen Raspberry Pi. Ein Apache-Webserver liefert die Lernseiten als statische Dateien aus. Damit sie über das Internet erreichbar sind, nutze ich den Dienst Cloudflare Tunnel.

Wenn du sinelo.org online aufrufst, verbindet sich dein Browser zunächst mit Cloudflare. Cloudflare verarbeitet dabei unter anderem deine öffentliche IP-Adresse, die angeforderte Internetadresse und technische Verbindungsdaten. Anfragen an meinen Webserver leitet Cloudflare über einen verschlüsselten Tunnel weiter. Außerdem prüft Cloudflare eingehende Anfragen mit Schutzregeln gegen Angriffe und automatisierte Zugriffe (Cloudflare Managed Ruleset, Einstellungen zum Zugriff von KI-Crawlern). Bot Fight Mode und AI Labyrinth sind ausgeschaltet. Cloudflare Web Analytics ist für sinelo.org nicht eingerichtet.

Rechtsgrundlage ist Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse besteht darin, die Lernplattform zuverlässig bereitzustellen und meinen Server vor direkten Zugriffen aus dem Internet zu schützen.

### Zugangskontrolle und Cookies

Die gesamte Website sinelo.org ist derzeit durch Cloudflare Access geschützt. Wenn du eine Seite ohne gültige Anmeldung öffnest, wirst du zur Zugangskontrolle von Cloudflare weitergeleitet. Dabei setzt Cloudflare den Cookie `CF_AppSession`. Er schützt den Anmeldevorgang vor gefälschten Anfragen. Cloudflare gibt seine Laufzeit mit 24 Stunden an.

Bei einer erfolgreichen Anmeldung nutzt Cloudflare außerdem den Cookie `CF_Authorization`, um deine Zugangsberechtigung bei weiteren Anfragen zu prüfen. Die Laufzeit richtet sich nach den Sitzungseinstellungen. Der Apache-Webserver, der die Lernseiten ausliefert, setzt selbst keine Cookies.

Die Zugangskontrolle dient dazu, den geschützten Bereich nur berechtigten Personen zugänglich zu machen. Darin liegt mein berechtigtes Interesse gemäß Art. 6 Abs. 1 Buchst. f DSGVO. Für das Speichern und Auslesen der Cookies, die für den von dir angeforderten geschützten Zugang unbedingt erforderlich sind, gilt § 25 Abs. 2 Nr. 2 TDDDG.

Die Anmeldung erfolgt mit einem Einmalcode: Auf der Anmeldeseite von Cloudflare gibst du eine E-Mail-Adresse ein, und Cloudflare sendet dir einen Code. Dabei verarbeitet Cloudflare die eingegebene E-Mail-Adresse, den Code und technische Verbindungsdaten. Wer sich anmelden darf, bestimmt eine Zugriffsregel, die ich festlege.

Laut Cloudflare werden die Zugriffsprotokolle von Cloudflare Access im Tarif „Free“ 24 Stunden gespeichert, in anderen Tarifen bis zu 180 Tage.

[OFFEN] Prüfen, welchen Zero-Trust-Tarif ich nutze (Cloudflare One, Einstellungen), und die Angabe oben entsprechend anpassen.

Cloudflare zur Aufbewahrung von Zero-Trust-Protokollen: developers.cloudflare.com/cloudflare-one/insights/logs/#log-retention

Informationen von Cloudflare zu Access-Cookies: developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/

### Zugriffs- und Fehlerprotokolle auf meinem Server

Für Anfragen, die meinen Apache-Webserver erreichen, enthält das Zugriffsprotokoll den Zeitpunkt, die HTTP-Anfrage einschließlich des angeforderten Pfads, den Antwortstatus und die Größe der Antwort. Wenn dein Browser sie mitsendet, werden auch die verweisende Seite und die Browserkennung erfasst.

Als Verbindungsadresse zeichnet Apache in diesem Protokoll die lokale Adresse des Tunnelprogramms auf. Deine öffentliche IP-Adresse wird im Apache-Zugriffsprotokoll nicht gespeichert. Cloudflare verarbeitet sie beim Verbindungsaufbau und kann sie in einem HTTP-Header an meinen Server weitergeben.

Ich verwende die Zugriffs- und Fehlerprotokolle, um Störungen und auffällige Anfragen zu untersuchen. Rechtsgrundlage ist Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse ist der sichere und zuverlässige Betrieb des Servers. Die lokalen Apache-Protokolle werden täglich rotiert und ungefähr 14 Tage aufbewahrt.

### Berichte über Netzwerkfehler

Cloudflare sendet bei Aufrufen der geschützten Seite einen sogenannten NEL-Header. Er ermöglicht unterstützten Browsern, Diagnoseberichte über die Erreichbarkeit der Website an Cloudflare zu senden. Damit lassen sich auch Verbindungsprobleme erkennen, bei denen eine Anfrage meinen Server gar nicht erreicht.

Zweck ist die Diagnose von Verbindungsstörungen. Soweit dafür personenbezogene Daten verarbeitet werden, ist mein berechtigtes Interesse an der zuverlässigen Erreichbarkeit der Website die Grundlage gemäß Art. 6 Abs. 1 Buchst. f DSGVO. Laut Cloudflare wird die IP-Adresse beim Empfang eines solchen Berichts nur für die Dauer der Anfrage im Arbeitsspeicher verarbeitet und im System für Netzwerkfehlerberichte nicht protokolliert.

Informationen von Cloudflare zum Network Error Logging: developers.cloudflare.com/network-error-logging/

### Lernplan, Lernzeit und Pomodoro-Einstellungen

Wenn du die Lernfunktionen verwendest, speichert Sinelo deine Pomodoro-Einstellungen, deine Lernzeit, deine Aufgaben im Lernplan und dein Klausurdatum im lokalen Speicher deines Browsers. So kannst du später mit demselben Browser weiterarbeiten. Sinelo sendet diese Lerndaten weder an meinen Webserver noch an einen KI-Anbieter. Der KI-Tutor ist derzeit deaktiviert.

Schriften und die Dateien für die Darstellung mathematischer Formeln lädt die Lernseite von sinelo.org.

Gespeichert wird nur, wenn du die jeweilige Funktion benutzt:

- Die Pomodoro-Einstellungen (Dauer von Fokus und Pause, Ton) werden gespeichert, wenn du einen dieser Werte änderst.
- Lernzeit wird pro Thema gespeichert, wenn eine Fokus-Phase des Pomodoro-Timers vollständig abgelaufen ist. Dann wird die Dauer dieser Phase dem Thema gutgeschrieben. Der bloße Aufruf einer Seite erfasst keine Lernzeit. Wenn du eine Fokus-Phase überspringst, wird nichts gutgeschrieben.
- Die Aufgaben im Lernplan werden gespeichert, sobald du sie änderst. Das Klausurdatum wird gespeichert, wenn du es einträgst oder änderst.

Beim Aufruf einer Seite liest Sinelo bereits gespeicherte Werte aus, um sie anzuzeigen. Die Daten bleiben in deinem Browser, bis du sie dort löschst. Sinelo löscht sie nicht von selbst und legt keine Frist fest. Für das Speichern und Auslesen dieser Angaben, die für die von dir genutzten Lernfunktionen unbedingt erforderlich sind, gilt § 25 Abs. 2 Nr. 2 TDDDG. Eine Einwilligung hole ich dafür nicht ein.

### Offline-Nutzung und Löschen der Daten

Der Offline-Speicher ist standardmäßig ausgeschaltet. Er beginnt nur, wenn du am Ende einer Seite auf „Offline verfügbar machen“ klickst. Dann richtet dein Browser einen Service Worker ein. Er lädt alle Seiten und Dateien der Lernplattform von sinelo.org in einen Cache deines Browsers, nicht nur die Seite, die du gerade geöffnet hast. Danach liefert er Dateien zuerst aus diesem Cache und nur dann aus dem Netz, wenn sie dort fehlen. Zwischengespeichert werden ausschließlich Dateien von sinelo.org, keine Angaben von dir. Bereits gespeicherte Lerninhalte kannst du dadurch auch ohne Internetverbindung öffnen.

Deine Entscheidung merkt sich Sinelo im lokalen Speicher deines Browsers (Eintrag „offline“). Mit „Offline-Speicher löschen“ entfernst du den Service Worker und den Cache wieder. Hast du Sinelo früher besucht, räumt die Seite bei einem Aufruf ohne ausdrückliche Wahl einen alten Service Worker und seinen Cache automatisch auf.

Veröffentliche ich eine neue Fassung der Website, ersetzt der Service Worker den Cache durch die neue Fassung und löscht die älteren Sinelo-Caches.

Da die Speicherung auf deine ausdrückliche Anforderung hin erfolgt, gilt für das Speichern und Auslesen § 25 Abs. 2 Nr. 2 TDDDG.

Du kannst die lokal gespeicherten Lerndaten und Offline-Dateien auch entfernen, indem du in den Einstellungen deines Browsers die Website-Daten für **sinelo.org** löschst. Dabei werden auch dein Lernplan, dein Klausurdatum und deine Pomodoro-Einstellungen aus diesem Browser entfernt.

### Kontakt per E-Mail

Wenn du an {{email}} schreibst, verwende ich deine Absenderadresse, den Inhalt deiner Nachricht und die Angaben, die du freiwillig mitsendest, um dir zu antworten. Bei allgemeinen Anfragen ist die Rechtsgrundlage Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse besteht darin, dein Anliegen zu bearbeiten.

Die Adresse {{email}} ist derzeit eine reine Weiterleitung. Sie hat kein eigenes Postfach. Cloudflare Email Routing nimmt Nachrichten an diese Adresse entgegen und leitet sie an ein privates Postfach von mir bei WEB.DE weiter. Dabei verarbeitet Cloudflare die Nachricht, bei WEB.DE liegt sie anschließend in meinem Postfach.

[OFFEN] Die tatsächliche Löschfrist oder das Löschkriterium für erledigte Korrespondenz eintragen, zum Beispiel „Ich lösche Nachrichten spätestens sechs Monate nach Abschluss der Anfrage“.

### Empfänger und internationale Datenübermittlungen

Cloudflare erhält im Rahmen der oben beschriebenen Dienste Verbindungs-, Zugriffs- und Diagnosedaten. Dabei können personenbezogene Daten auch außerhalb des Europäischen Wirtschaftsraums verarbeitet werden, insbesondere in den USA.

Für Übermittlungen an Cloudflare, Inc., die unter das EU-US Data Privacy Framework fallen, gilt der zugehörige Angemessenheitsbeschluss der Europäischen Kommission. Für Übermittlungen, für die kein Angemessenheitsbeschluss gilt, sehen Cloudflares Datenschutzbedingungen EU-Standardvertragsklauseln und zusätzliche Schutzmaßnahmen vor.

Die Weiterleitung von E-Mails und die Anmeldung bei Cloudflare Access laufen ebenfalls über Cloudflare; hierfür gelten dieselben Grundlagen. Das Zielpostfach liegt bei WEB.DE, einem Anbieter mit Sitz in Deutschland. WEB.DE verarbeitet die dort eingegangenen Nachrichten nach seinen eigenen Datenschutzhinweisen.

Datenschutzhinweise von Cloudflare: www.cloudflare.com/privacypolicy/

Cloudflares Datenverarbeitungszusatz mit den Übermittlungsregeln in Abschnitt 6: www.cloudflare.com/cloudflare-customer-dpa/

### Deine Rechte

Du kannst Auskunft über deine personenbezogenen Daten verlangen. Unter den gesetzlichen Voraussetzungen kannst du ihre Berichtigung oder Löschung verlangen, die Verarbeitung einschränken lassen oder dein Recht auf Datenübertragbarkeit ausüben. Wende dich dazu an {{email}}.

**Widerspruch:** Wenn ich Daten aufgrund eines berechtigten Interesses verarbeite, kannst du aus Gründen, die sich aus deiner besonderen Situation ergeben, jederzeit widersprechen. Ich stelle diese Verarbeitung dann ein, es sei denn, ich kann zwingende schutzwürdige Gründe nachweisen, die deine Interessen, Rechte und Freiheiten überwiegen, oder ich benötige die Daten zur Geltendmachung, Ausübung oder Verteidigung von Rechtsansprüchen.

Soweit eine Verarbeitung auf deiner Einwilligung beruht, kannst du diese jederzeit mit Wirkung für die Zukunft widerrufen. Die bis zum Widerruf erfolgte Verarbeitung bleibt rechtmäßig.

Du kannst dich bei einer Datenschutzaufsichtsbehörde beschweren, insbesondere an deinem gewöhnlichen Aufenthaltsort, an deinem Arbeitsplatz oder am Ort des mutmaßlichen Verstoßes.

## English – Privacy notice for sinelo.org

### Who is responsible for your data?

The person responsible for processing personal data on sinelo.org is:

{{name}}
{{anschrift}}

Email for privacy enquiries: {{email}}

### Hosting and website access

I run Sinelo as a private, non-commercial learning project on my own Raspberry Pi. An Apache web server serves the learning pages as static files. I use Cloudflare Tunnel to make them accessible over the internet.

When you visit sinelo.org online, your browser first connects to Cloudflare. Cloudflare processes information including your public IP address, the web address you request and technical connection data. Cloudflare forwards requests to my web server through an encrypted tunnel. Cloudflare also checks incoming requests with protection rules against attacks and automated access (Cloudflare Managed Ruleset, settings for access by AI crawlers). Bot Fight Mode and AI Labyrinth are switched off. Cloudflare Web Analytics is not set up for sinelo.org.

The legal basis is Article 6(1)(f) of the General Data Protection Regulation (GDPR). My legitimate interests are to keep the learning platform available and protect my server from direct access over the internet.

### Access controls and cookies

The entire sinelo.org website is currently protected by Cloudflare Access. If you open any page without a valid sign-in, Cloudflare redirects you to its access check. During this process, Cloudflare sets the `CF_AppSession` cookie to protect the sign-in process against forged requests. Cloudflare states that this cookie expires after 24 hours.

After a successful sign-in, Cloudflare also uses the `CF_Authorization` cookie to check your access permissions on subsequent requests. Its lifetime depends on the session settings. The Apache web server that serves the learning pages does not set cookies itself.

I use access controls to restrict the protected area to authorized users. This is my legitimate interest under Article 6(1)(f) GDPR. Storing and reading cookies that are strictly necessary to provide the protected access you request falls under section 25(2), point 2, of the German Telecommunications and Digital Services Data Protection Act (TDDDG).

Sign-in uses a one-time code: on Cloudflare's sign-in page you enter an email address, and Cloudflare sends you a code. In doing so, Cloudflare processes the email address you enter, the code and technical connection data. An access rule that I define determines who may sign in.

According to Cloudflare, the access logs of Cloudflare Access are stored for 24 hours on the Free plan and for up to 180 days on other plans.

[OFFEN] Check which Zero Trust plan I use (Cloudflare One, settings) and adjust the statement above accordingly.

Cloudflare on the retention of Zero Trust logs: developers.cloudflare.com/cloudflare-one/insights/logs/#log-retention

Cloudflare’s documentation on Access cookies: developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/

### Access and error logs on my server

For requests that reach my Apache web server, the access log records the time, the HTTP request including the requested path, the response status and the size of the response. If your browser supplies them, the log also records the referring page and the browser’s user-agent string.

The connection address recorded in this log is the local address of the tunnel software. Your public IP address is not stored in the Apache access log. Cloudflare processes it when you connect and may pass it to my server in an HTTP header.

I use the access and error logs to investigate faults and unusual requests. The legal basis is Article 6(1)(f) GDPR. My legitimate interest is to operate the server securely and reliably. Local Apache logs are rotated daily and retained for approximately 14 days.

### Network error reports

Cloudflare sends a Network Error Logging (NEL) header when the protected page is requested. This allows browsers that support the feature to send Cloudflare diagnostic reports about the site’s availability. These reports can reveal connection problems even when a request never reaches my server.

The purpose is to diagnose connection failures. Where this involves personal data, the legal basis is my legitimate interest in keeping the website available under Article 6(1)(f) GDPR. According to Cloudflare, when it receives such a report, the IP address is held in memory only for the duration of the request and is not logged in its Network Error Logging system.

Cloudflare’s Network Error Logging documentation: developers.cloudflare.com/network-error-logging/

### Study plan, study time and Pomodoro settings

When you use the learning features, Sinelo saves your Pomodoro timer settings, study time, study plan tasks and exam date in your browser’s local storage. This lets you continue where you left off using the same browser. Sinelo does not send this study data to my web server or to an AI provider. The AI tutor is currently disabled.

The learning pages load fonts and the files needed to display mathematical formulas from sinelo.org.

Data is stored only when you use the relevant feature:

- Pomodoro settings (focus and break length, sound) are saved when you change one of these values.
- Study time is saved per topic when a Pomodoro focus period has run to the end. The length of that period is then added to the topic. Opening a page does not record any study time. If you skip a focus period, nothing is added.
- Study plan tasks are saved as soon as you change them. The exam date is saved when you enter or change it.

When you open a page, Sinelo reads previously saved values in order to display them. The data stays in your browser until you delete it there. Sinelo does not delete it automatically and sets no retention period. Section 25(2), point 2, TDDDG applies to storing and reading this information, which is strictly necessary for the learning features you use. I do not ask for consent for this.

### Offline use and deleting stored data

Offline storage is off by default. It starts only when you click "Make available offline" at the bottom of a page. Your browser then sets up a service worker. It downloads all pages and files of the learning platform from sinelo.org into a cache in your browser, not only the page you have open. Afterwards it serves files from this cache first and from the network only if they are missing from the cache. Only files from sinelo.org are cached, never information that you enter. This lets you open previously saved learning materials without an internet connection.

Sinelo remembers your choice in your browser's local storage (an entry called "offline"). With "Delete offline storage" you remove the service worker and the cache again. If you visited Sinelo earlier, the page automatically cleans up an old service worker and its cache whenever you open it without having made that choice.

When I publish a new version of the website, the service worker replaces the cache with the new version and deletes older Sinelo caches.

Because the storage takes place at your express request, section 25(2), point 2, TDDDG applies to storing and reading this information.

You can also remove locally stored study data and offline files by clearing the site data for **sinelo.org** in your browser settings. This also removes your study plan, exam date and Pomodoro settings from that browser.

### Email enquiries

If you write to {{email}}, I use your email address, your message and any information you choose to include to reply to you. For general enquiries, the legal basis is Article 6(1)(f) GDPR. My legitimate interest is to respond to your request.

The address {{email}} is currently a forwarding address only. It has no mailbox of its own. Cloudflare Email Routing receives messages sent to this address and forwards them to a private mailbox of mine at WEB.DE. Cloudflare processes the message in the process, and afterwards it sits in my mailbox at WEB.DE.

[OFFEN] Enter the actual retention period or deletion criterion for correspondence once a request has been dealt with, for example "I delete messages at the latest six months after the request is closed".

### Recipients and international data transfers

Cloudflare receives connection, access and diagnostic data to provide the services described above. Personal data may be processed outside the European Economic Area, particularly in the United States.

Transfers to Cloudflare, Inc. that fall within the scope of the EU-US Data Privacy Framework are covered by the European Commission’s corresponding adequacy decision. For transfers where no adequacy decision applies, Cloudflare’s data processing terms provide for EU Standard Contractual Clauses and additional safeguards.

Email forwarding and the Cloudflare Access sign-in also run through Cloudflare, so the same legal bases apply. The destination mailbox is with WEB.DE, a provider based in Germany. WEB.DE processes the messages that arrive there according to its own privacy information.

Cloudflare’s privacy policy: www.cloudflare.com/privacypolicy/

Cloudflare’s Data Processing Addendum, including the transfer provisions in section 6: www.cloudflare.com/cloudflare-customer-dpa/

### Your rights

You can request access to your personal data. Where the legal requirements are met, you can also ask for your data to be corrected or erased, request a restriction on processing, or exercise your right to data portability. You can contact me at {{email}}.

**Right to object:** If I process your data on the basis of a legitimate interest, you may object at any time on grounds relating to your particular situation. I will then stop that processing unless I can demonstrate compelling legitimate grounds that override your interests, rights and freedoms, or I need the data to establish, exercise or defend legal claims.

Where processing is based on your consent, you may withdraw it at any time. Withdrawal does not affect the lawfulness of processing that took place before you withdrew consent.

You may lodge a complaint with a data protection authority, particularly in the place where you usually live, where you work, or where you believe the infringement occurred.
