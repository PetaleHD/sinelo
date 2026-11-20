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

Wenn du sinelo.org online aufrufst, verbindet sich dein Browser zunächst mit Cloudflare. Cloudflare verarbeitet dabei unter anderem deine öffentliche IP-Adresse, die angeforderte Internetadresse und technische Verbindungsdaten. Anfragen an meinen Webserver leitet Cloudflare über einen verschlüsselten Tunnel weiter.

Rechtsgrundlage ist Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse besteht darin, die Lernplattform zuverlässig bereitzustellen und meinen Server vor direkten Zugriffen aus dem Internet zu schützen.

### Zugangskontrolle und Cookies

Die deutsche Startseite ist derzeit durch Cloudflare Access geschützt. Wenn du sie ohne gültige Anmeldung öffnest, wirst du zur Zugangskontrolle von Cloudflare weitergeleitet. Dabei setzt Cloudflare den Cookie `CF_AppSession`. Er schützt den Anmeldevorgang vor gefälschten Anfragen. Cloudflare gibt seine Laufzeit mit 24 Stunden an.

Bei einer erfolgreichen Anmeldung nutzt Cloudflare außerdem den Cookie `CF_Authorization`, um deine Zugangsberechtigung bei weiteren Anfragen zu prüfen. Die Laufzeit richtet sich nach den Sitzungseinstellungen. Der Apache-Webserver, der die Lernseiten ausliefert, setzt selbst keine Cookies.

Die Zugangskontrolle dient dazu, den geschützten Bereich nur berechtigten Personen zugänglich zu machen. Darin liegt mein berechtigtes Interesse gemäß Art. 6 Abs. 1 Buchst. f DSGVO. Für das Speichern und Auslesen der Cookies, die für den von dir angeforderten geschützten Zugang unbedingt erforderlich sind, gilt § 25 Abs. 2 Nr. 2 TDDDG.

[OFFEN] Hier die tatsächliche Anmeldemethode, einen gegebenenfalls beteiligten Identitätsanbieter, die dabei verarbeiteten Anmeldedaten, die eingestellte Sitzungsdauer sowie die Speicherfristen oder Löschkriterien für Cloudflares Zugriffs- und Sicherheitsprotokolle ergänzen. Weitere tatsächlich aktive Funktionen wie Web Analytics oder Bot Fight Mode mit ihren Auswirkungen ergänzen.

[Informationen von Cloudflare zu Access-Cookies](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/)

### Zugriffs- und Fehlerprotokolle auf meinem Server

Für Anfragen, die meinen Apache-Webserver erreichen, enthält das Zugriffsprotokoll den Zeitpunkt, die HTTP-Anfrage einschließlich des angeforderten Pfads, den Antwortstatus und die Größe der Antwort. Wenn dein Browser sie mitsendet, werden auch die verweisende Seite und die Browserkennung erfasst.

Als Verbindungsadresse zeichnet Apache in diesem Protokoll die lokale Adresse des Tunnelprogramms auf. Deine öffentliche IP-Adresse wird im Apache-Zugriffsprotokoll nicht gespeichert. Cloudflare verarbeitet sie beim Verbindungsaufbau und kann sie in einem HTTP-Header an meinen Server weitergeben.

Ich verwende die Zugriffs- und Fehlerprotokolle, um Störungen und auffällige Anfragen zu untersuchen. Rechtsgrundlage ist Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse ist der sichere und zuverlässige Betrieb des Servers. Die lokalen Apache-Protokolle werden täglich rotiert und ungefähr 14 Tage aufbewahrt.

### Berichte über Netzwerkfehler

Cloudflare sendet bei Aufrufen der geschützten Seite einen sogenannten NEL-Header. Er ermöglicht unterstützten Browsern, Diagnoseberichte über die Erreichbarkeit der Website an Cloudflare zu senden. Damit lassen sich auch Verbindungsprobleme erkennen, bei denen eine Anfrage meinen Server gar nicht erreicht.

Zweck ist die Diagnose von Verbindungsstörungen. Soweit dafür personenbezogene Daten verarbeitet werden, ist mein berechtigtes Interesse an der zuverlässigen Erreichbarkeit der Website die Grundlage gemäß Art. 6 Abs. 1 Buchst. f DSGVO. Laut Cloudflare wird die IP-Adresse beim Empfang eines solchen Berichts nur für die Dauer der Anfrage im Arbeitsspeicher verarbeitet und im System für Netzwerkfehlerberichte nicht protokolliert.

[Informationen von Cloudflare zum Network Error Logging](https://developers.cloudflare.com/network-error-logging/)

### Lernplan, Lernzeit und Pomodoro-Einstellungen

Wenn du die Lernfunktionen verwendest, speichert Sinelo deine Pomodoro-Einstellungen, deine Lernzeit, deine Aufgaben im Lernplan und dein Klausurdatum im lokalen Speicher deines Browsers. So kannst du später mit demselben Browser weiterarbeiten. Sinelo sendet diese Lerndaten weder an meinen Webserver noch an einen KI-Anbieter. Der KI-Tutor ist derzeit deaktiviert.

Schriften und die Dateien für die Darstellung mathematischer Formeln lädt die Lernseite von sinelo.org.

[OFFEN] Hier angeben, welche Bedienhandlung die jeweilige Speicherung startet, ob Lernzeit bereits beim Seitenaufruf erfasst wird und wie lange die Daten gespeichert bleiben. Die zutreffende Grundlage für das Speichern und Auslesen ergänzen. Wird eine Einwilligung eingeholt, auch erklären, wo sie für die Zukunft widerrufen werden kann.

### Offline-Nutzung und Löschen der Daten

Für die Offline-Nutzung legt ein Service Worker Kopien von Seiten und zugehörigen Dateien im Browser-Cache ab. Bereits gespeicherte Lerninhalte kannst du dadurch auch ohne Internetverbindung öffnen.

[OFFEN] Hier angeben, ob das Offline-Speichern automatisch oder nach einer Auswahl beginnt, wann der Cache geleert oder ersetzt wird und auf welcher Grundlage die Speicherung erfolgt.

Du kannst die lokal gespeicherten Lerndaten und Offline-Dateien entfernen, indem du in den Einstellungen deines Browsers die Website-Daten für **sinelo.org** löschst. Dabei werden auch dein Lernplan, dein Klausurdatum und deine Pomodoro-Einstellungen aus diesem Browser entfernt.

### Kontakt per E-Mail

Wenn du an {{email}} schreibst, verwende ich deine Absenderadresse, den Inhalt deiner Nachricht und die Angaben, die du freiwillig mitsendest, um dir zu antworten. Bei allgemeinen Anfragen ist die Rechtsgrundlage Art. 6 Abs. 1 Buchst. f DSGVO. Mein berechtigtes Interesse besteht darin, dein Anliegen zu bearbeiten.

[OFFEN] Hier den Anbieter des Postfachs, gegebenenfalls den für die Weiterleitung eingesetzten Dienst und die tatsächliche Löschfrist oder das Löschkriterium für erledigte Korrespondenz eintragen.

### Empfänger und internationale Datenübermittlungen

Cloudflare erhält im Rahmen der oben beschriebenen Dienste Verbindungs-, Zugriffs- und Diagnosedaten. Dabei können personenbezogene Daten auch außerhalb des Europäischen Wirtschaftsraums verarbeitet werden, insbesondere in den USA.

Für Übermittlungen an Cloudflare, Inc., die unter das EU-US Data Privacy Framework fallen, gilt der zugehörige Angemessenheitsbeschluss der Europäischen Kommission. Für Übermittlungen, für die kein Angemessenheitsbeschluss gilt, sehen Cloudflares Datenschutzbedingungen EU-Standardvertragsklauseln und zusätzliche Schutzmaßnahmen vor.

[OFFEN] Falls der E-Mail-Dienst oder der Anmeldeanbieter ebenfalls Daten außerhalb des Europäischen Wirtschaftsraums verarbeitet, hier Empfänger, Zielländer, Übermittlungsgrundlage und gegebenenfalls die verfügbaren Garantien ergänzen.

[Datenschutzhinweise von Cloudflare](https://www.cloudflare.com/privacypolicy/)

[Cloudflares Datenverarbeitungszusatz mit den Übermittlungsregeln in Abschnitt 6](https://www.cloudflare.com/cloudflare-customer-dpa/)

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

When you visit sinelo.org online, your browser first connects to Cloudflare. Cloudflare processes information including your public IP address, the web address you request and technical connection data. Cloudflare forwards requests to my web server through an encrypted tunnel.

The legal basis is Article 6(1)(f) of the General Data Protection Regulation (GDPR). My legitimate interests are to keep the learning platform available and protect my server from direct access over the internet.

### Access controls and cookies

The German homepage is currently protected by Cloudflare Access. If you open it without a valid sign-in, Cloudflare redirects you to its access check. During this process, Cloudflare sets the `CF_AppSession` cookie to protect the sign-in process against forged requests. Cloudflare states that this cookie expires after 24 hours.

After a successful sign-in, Cloudflare also uses the `CF_Authorization` cookie to check your access permissions on subsequent requests. Its lifetime depends on the session settings. The Apache web server that serves the learning pages does not set cookies itself.

I use access controls to restrict the protected area to authorized users. This is my legitimate interest under Article 6(1)(f) GDPR. Storing and reading cookies that are strictly necessary to provide the protected access you request falls under section 25(2), point 2, of the German Telecommunications and Digital Services Data Protection Act (TDDDG).

[OFFEN] Specify the sign-in method, any identity provider involved, the sign-in data processed, the configured session duration, and the retention periods or deletion criteria for Cloudflare access and security logs. Describe any other enabled features, such as Web Analytics or Bot Fight Mode, and their effects.

[Cloudflare’s documentation on Access cookies](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/)

### Access and error logs on my server

For requests that reach my Apache web server, the access log records the time, the HTTP request including the requested path, the response status and the size of the response. If your browser supplies them, the log also records the referring page and the browser’s user-agent string.

The connection address recorded in this log is the local address of the tunnel software. Your public IP address is not stored in the Apache access log. Cloudflare processes it when you connect and may pass it to my server in an HTTP header.

I use the access and error logs to investigate faults and unusual requests. The legal basis is Article 6(1)(f) GDPR. My legitimate interest is to operate the server securely and reliably. Local Apache logs are rotated daily and retained for approximately 14 days.

### Network error reports

Cloudflare sends a Network Error Logging (NEL) header when the protected page is requested. This allows browsers that support the feature to send Cloudflare diagnostic reports about the site’s availability. These reports can reveal connection problems even when a request never reaches my server.

The purpose is to diagnose connection failures. Where this involves personal data, the legal basis is my legitimate interest in keeping the website available under Article 6(1)(f) GDPR. According to Cloudflare, when it receives such a report, the IP address is held in memory only for the duration of the request and is not logged in its Network Error Logging system.

[Cloudflare’s Network Error Logging documentation](https://developers.cloudflare.com/network-error-logging/)

### Study plan, study time and Pomodoro settings

When you use the learning features, Sinelo saves your Pomodoro timer settings, study time, study plan tasks and exam date in your browser’s local storage. This lets you continue where you left off using the same browser. Sinelo does not send this study data to my web server or to an AI provider. The AI tutor is currently disabled.

The learning pages load fonts and the files needed to display mathematical formulas from sinelo.org.

[OFFEN] Specify what action triggers each type of storage, whether study time starts being recorded as soon as a page opens, and how long the data is kept. State the applicable basis for storing and reading the data. If consent is requested, explain where it can be withdrawn.

### Offline use and deleting stored data

A service worker saves copies of pages and related files in your browser cache for offline use. This lets you open previously saved learning materials without an internet connection.

[OFFEN] Specify whether offline storage begins automatically or after you select it, when the cache is cleared or replaced, and the basis for storing the files.

To remove your locally stored study data and offline files, clear the site data for **sinelo.org** in your browser settings. This also removes your study plan, exam date and Pomodoro settings from that browser.

### Email enquiries

If you write to {{email}}, I use your email address, your message and any information you choose to include to reply to you. For general enquiries, the legal basis is Article 6(1)(f) GDPR. My legitimate interest is to respond to your request.

[OFFEN] Name the mailbox provider and any email forwarding service used. Specify the actual retention period or deletion criterion for correspondence after an enquiry has been resolved.

### Recipients and international data transfers

Cloudflare receives connection, access and diagnostic data to provide the services described above. Personal data may be processed outside the European Economic Area, particularly in the United States.

Transfers to Cloudflare, Inc. that fall within the scope of the EU-US Data Privacy Framework are covered by the European Commission’s corresponding adequacy decision. For transfers where no adequacy decision applies, Cloudflare’s data processing terms provide for EU Standard Contractual Clauses and additional safeguards.

[OFFEN] If the email provider or sign-in provider also processes data outside the European Economic Area, specify the recipients, destination countries, transfer mechanism and, where applicable, the safeguards available.

[Cloudflare’s privacy policy](https://www.cloudflare.com/privacypolicy/)

[Cloudflare’s Data Processing Addendum, including the transfer provisions in section 6](https://www.cloudflare.com/cloudflare-customer-dpa/)

### Your rights

You can request access to your personal data. Where the legal requirements are met, you can also ask for your data to be corrected or erased, request a restriction on processing, or exercise your right to data portability. You can contact me at {{email}}.

**Right to object:** If I process your data on the basis of a legitimate interest, you may object at any time on grounds relating to your particular situation. I will then stop that processing unless I can demonstrate compelling legitimate grounds that override your interests, rights and freedoms, or I need the data to establish, exercise or defend legal claims.

Where processing is based on your consent, you may withdraw it at any time. Withdrawal does not affect the lawfulness of processing that took place before you withdrew consent.

You may lodge a complaint with a data protection authority, particularly in the place where you usually live, where you work, or where you believe the infringement occurred.
