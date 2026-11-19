## Verstehen

Ein PT1-Glied ist ein Übertragungsglied mit Verzögerung erster Ordnung: Der Ausgang folgt dem Eingang, aber nicht sofort. Ein RC-Tiefpass, ein Thermometer im Wasserbad oder ein Messfilter verhalten sich so. Die Zeitkonstante $T$ sagt, wie träge das Glied ist, die Verstärkung $K$ legt fest, wo der Ausgang am Ende landet.

#### Beschreibung

Im Zeitbereich gehorcht das Glied der Differentialgleichung

$$T\,\dot y(t) + y(t) = K\,u(t)$$

und im Bildbereich hat es die Übertragungsfunktion

$$G(s) = \frac{K}{1 + Ts}$$

#### Sprungantwort

Springt der Eingang zum Zeitpunkt $t=0$ von 0 auf die Höhe $u_0$ und war der Ausgang vorher 0, dann gilt für $t \ge 0$

$$y(t) = K\,u_0\left(1 - e^{-t/T}\right)$$

Drei Eigenschaften helfen beim Skizzieren:

- **Endwert:** $y_\infty = K\,u_0$. Er hängt nur von $K$ und $u_0$ ab, nicht von $T$.
- **Anfangssteigung:** $\dot y(0) = K\,u_0 / T$. Die Tangente im Ursprung erreicht den Endwert genau bei $t = T$.
- **Nach einer Zeitkonstante** ist der Ausgang bei etwa 63 % des Endwerts, weil $1 - e^{-1} \approx 0{,}632$ gilt.

#### Merkwerte

<table class="daten">
<caption>Anteil des Endwerts nach ganzzahligen Vielfachen von T</caption>
<thead><tr><th scope="col">Zeit</th><th scope="col">Anteil des Endwerts</th></tr></thead>
<tbody>
<tr><td>1 T</td><td>63,2 %</td></tr>
<tr><td>2 T</td><td>86,5 %</td></tr>
<tr><td>3 T</td><td>95,0 %</td></tr>
<tr><td>4 T</td><td>98,2 %</td></tr>
<tr><td>5 T</td><td>99,3 %</td></tr>
</tbody>
</table>

Nach etwa $3T$ gilt ein PT1-Glied deshalb oft als „eingeschwungen“, nach $5T$ ist die Abweichung kleiner als ein Prozent. Probiere es im nächsten Reiter selbst aus.

## Ausprobieren

### Simulation

Ein Spannungssprung der Höhe 2 V liegt am Eingang. Verändere $K$ und $T$ und beobachte Kurve, Endwert und Tangente. Die Startwerte sind die der Aufgabe im Reiter „Üben“.

<div class="sim">
<div class="regler-zeile">
<lp-regler name="K" min="0.5" max="4" step="0.1" wert="2.5" nachkomma="1">Verstärkung <i>K</i></lp-regler>
<lp-regler name="T" min="0.2" max="2" step="0.1" wert="0.8" nachkomma="1" einheit="s">Zeitkonstante <i>T</i></lp-regler>
<button type="button" class="knopf sekundaer" data-sim-zuruecksetzen>Auf Aufgabenwerte</button>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="t / s" y-label="y / V" beschriftung="Sprungantwort eines PT1-Glieds"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Verdopple $T$ bei gleichem $K$: Was passiert mit dem Endwert, was mit der Steigung am Anfang?
- Verdopple $K$ bei gleichem $T$: Wo liegt die Tangente jetzt, und wann trifft sie den Endwert?
- Bei welchem Zeitpunkt liegt der Ausgang immer bei etwa 63 % des Endwerts?

## Üben

<section class="aufgabe">

### Aufgabe

Ein Messverstärker mit Tiefpassverhalten wird als PT1-Glied beschrieben:

$$G(s) = \frac{K}{1 + Ts}$$

mit $K = 2{,}5$ und $T = 0{,}8\,\mathrm{s}$. Zum Zeitpunkt $t = 0$ springt die Eingangsspannung von 0 auf $u_0 = 2\,\mathrm{V}$, der Ausgang ist vorher 0. Bestimme

- **(a)** die Ausgangsspannung $y(T)$ nach einer Zeitkonstante,
- **(b)** die Zeit $t_{95}$, nach der der Ausgang 95 % seines Endwerts erreicht hat.

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Bildbereich aufstellen" offen>

$$Y(s) = G(s)\cdot\frac{u_0}{s} = \frac{K\,u_0}{s\,(1+Ts)} = \frac{5\,\mathrm{V}}{s\,(1+0{,}8\,s)}$$

Ein Sprung der Höhe $u_0$ hat im Bildbereich die Form $u_0/s$. Er wird mit $G(s)$ multipliziert. Mit $K\,u_0 = 2{,}5 \cdot 2\,\mathrm{V} = 5\,\mathrm{V}$ stehen die Zahlen schon drin.

</lp-schritt>

<lp-schritt nr="2" titel="Partialbruchzerlegung" offen>

$$Y(s) = K\,u_0\left(\frac{1}{s} - \frac{T}{1+Ts}\right)$$

Zwei einfache Brüche lassen sich einzeln mit der Korrespondenztabelle zurücktransformieren. Probe: Auf den Hauptnenner gebracht ergibt sich $\frac{(1+Ts) - Ts}{s(1+Ts)} = \frac{1}{s(1+Ts)}$.

</lp-schritt>

<lp-schritt nr="3" titel="Zurücktransformieren" hinweis="Welche Zeitfunktion gehört zu T/(1 + Ts)?">

$$\frac{T}{1+Ts} = \frac{1}{s + 1/T} \;\circ\!\!-\!\!\bullet\; e^{-t/T}$$

$$y(t) = K\,u_0\left(1 - e^{-t/T}\right) = 5\,\mathrm{V}\left(1 - e^{-t/0{,}8\,\mathrm{s}}\right)$$

Der Bruch $1/s$ wird zum Sprung 1, der zweite Bruch zur abklingenden e-Funktion.

</lp-schritt>

<lp-schritt nr="4" titel="t = T einsetzen (Teil a)" hinweis="Was bleibt von der e-Funktion nach genau einer Zeitkonstante übrig?">

$$y(T) = 5\,\mathrm{V}\,\left(1 - e^{-1}\right) = 5\,\mathrm{V}\cdot 0{,}632 \approx 3{,}16\,\mathrm{V}$$

Der Exponent ist genau $-1$, die Zeit selbst kürzt sich heraus. Deshalb sind es bei jedem PT1-Glied etwa 63 % des Endwerts.

</lp-schritt>

<lp-schritt nr="5" titel="Zeit bis 95 % des Endwerts (Teil b)" hinweis="Setze y(t) = 0,95 · 5 V und löse nach t auf.">

$$1 - e^{-t/T} = 0{,}95 \;\Rightarrow\; e^{-t/T} = 0{,}05 \;\Rightarrow\; t_{95} = -T\,\ln 0{,}05 \approx 3{,}00\,T$$

$$t_{95} = 0{,}8\,\mathrm{s}\cdot 2{,}996 \approx 2{,}40\,\mathrm{s}$$

Die Faustregel „drei Zeitkonstanten“ passt also gut: $3T = 2{,}4\,\mathrm{s}$.

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="3.1606" toleranz="1" einheit="V" hinweis-falsch="Schau dir Schritt 4 an: Wie groß ist 1 − e⁻¹?">Deine Antwort (a) für <i>y</i>(<i>T</i>)</lp-eingabe>

<lp-eingabe richtig="2.3966" toleranz="1" einheit="s" hinweis-falsch="Schau dir Schritt 5 an: Löse 1 − e^(−t/T) = 0,95 nach t auf.">Deine Antwort (b) für <i>t</i><sub>95</sub></lp-eingabe>

</section>

## Kurzfragen

Fünf Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Ein PT1-Glied wird mit einem Sprung angeregt. Wie viel Prozent des Endwerts hat der Ausgang nach genau einer Zeitkonstante erreicht?</p>
<ol>
<li>etwa 37 %</li>
<li data-richtig>etwa 63 %</li>
<li>etwa 86 %</li>
<li>etwa 95 %</li>
</ol>
<p data-erklaerung>Der Ausdruck 1 − e⁻¹ ist etwa 0,632. Etwa 37 % (e⁻¹) fehlen dann noch zum Endwert.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>Bei gleichem K wird die Zeitkonstante T verdoppelt. Was ändert sich an der Sprungantwort?</p>
<ol>
<li>Der Endwert verdoppelt sich.</li>
<li>Der Endwert halbiert sich.</li>
<li data-richtig>Der Endwert bleibt gleich, die Kurve steigt langsamer.</li>
<li>Es ändert sich nichts.</li>
</ol>
<p data-erklaerung>Der Endwert ist K · u₀ und hängt nicht von T ab. T bestimmt nur die Geschwindigkeit: Die Anfangssteigung K · u₀ / T halbiert sich.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Die Tangente an die Sprungantwort im Ursprung erreicht den Endwert bei welcher Zeit?</p>
<ol>
<li>bei t = T / 2</li>
<li data-richtig>bei t = T</li>
<li>bei t = 2 T</li>
<li>gar nicht, sie ist parallel zur Zeitachse</li>
</ol>
<p data-erklaerung>Die Anfangssteigung ist K · u₀ / T. Nach der Zeit T hat die Tangente damit genau den Wert K · u₀ erreicht.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Nach welcher Zeit hat ein PT1-Glied etwa 95 % seines Endwerts erreicht?</p>
<ol>
<li>nach etwa 1 T</li>
<li>nach etwa 2 T</li>
<li data-richtig>nach etwa 3 T</li>
<li>nach etwa 10 T</li>
</ol>
<p data-erklaerung>Aus e^(−t/T) = 0,05 folgt t = T · ln 20, also etwa 3 T. Nach 5 T sind es schon über 99 %.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Ein PT1-Glied hat K = 2 und bekommt einen Spannungssprung von 3 V. Welchen Wert nimmt der Ausgang nach langer Zeit an?</p>
<ol>
<li>1,5 V</li>
<li>3 V</li>
<li data-richtig>6 V</li>
<li>Das lässt sich ohne T nicht sagen.</li>
</ol>
<p data-erklaerung>Endwert = K · u₀ = 2 · 3 V = 6 V. T wird für den Endwert nicht gebraucht, nur für den zeitlichen Verlauf.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
