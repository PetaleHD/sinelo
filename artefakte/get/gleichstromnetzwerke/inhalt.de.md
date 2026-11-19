## Verstehen

Ein Gleichstromnetzwerk besteht aus Quellen und Widerständen. Gesucht sind Ströme, Spannungen und Leistungen. Es gibt mehrere Verfahren. Entscheidend ist, dass du für jede Schaltung das passende wählst, statt immer das größte Gleichungssystem aufzustellen.

#### Knoten, Maschen, Gleichungen

Ein Netz mit $k$ Knoten und $z$ Zweigen hat $z$ unbekannte Zweigströme. Die Knotenregel $\sum I = 0$ liefert $k - 1$ unabhängige Gleichungen, die Maschenregel $\sum U = 0$ liefert $m = z - (k - 1)$ unabhängige Gleichungen. Zusammen sind das genau $z$ Gleichungen. Das gilt immer, ist aber das größte System. Meist geht es kürzer:

- **Reihe und Parallel zusammenfassen:** Reihe heißt gleicher Strom, Widerstände addieren sich. Parallel heißt gleiche Spannung, Leitwerte addieren sich. Erst vorwärts bis $R_\text{ges}$, dann rückwärts Ströme und Spannungen aufteilen. Das geht nur bei einer Quelle und wenn sich das Netz so zerlegen lässt.
- **Knotenpotentialverfahren:** nur $k - 1$ Unbekannte, die Potentiale gegen einen Bezugsknoten. Es braucht Stromquellen, reale Spannungsquellen werden vorher umgewandelt. Günstig bei wenigen Knoten.
- **Maschenstromverfahren:** nur $m$ Unbekannte, die Maschenströme. Es braucht Spannungsquellen, reale Stromquellen werden vorher umgewandelt. Günstig bei wenigen Maschen.
- **Überlagerung:** Quelle für Quelle einzeln betrachten, die anderen abschalten, die Ergebnisse addieren.

#### Überlagerung (Superposition)

In einem **linearen** Netz ist jede Spannung und jeder Strom die Summe der Beiträge der einzelnen Quellen. Beim Abschalten werden ideale Spannungsquellen durch einen Kurzschluss und ideale Stromquellen durch einen Leerlauf ersetzt. Zwei Grenzen gehören dazu: Es gilt für Ströme und Spannungen, **nicht für Leistungen**, weil $P$ quadratisch von $U$ und $I$ abhängt. Die Leistung rechnest du erst am Ende aus der Gesamtspannung.

#### Ersatzquelle und Leistungsanpassung

Von zwei Klemmen A und B aus sieht jedes lineare Netz wie eine reale Quelle aus. Die Leerlaufspannung $U_{LL}$ und der Innenwiderstand $R_i$ legen sie fest. Eine Last $R_L$ bekommt dann

$$P_L = \frac{U_{LL}^2\,R_L}{(R_i + R_L)^2}$$

Das Maximum liegt bei $R_L = R_i$ mit $P_\text{max} = U_{LL}^2 / (4 R_i)$. Leitet man $P_L$ nach $R_L$ ab und setzt die Ableitung null, kommt genau das heraus. Der Wirkungsgrad ist dort nur 50 %, denn im Innenwiderstand wird dieselbe Leistung wie in der Last umgesetzt.

#### Strom- oder spannungsrichtig messen

Ein Widerstand $R$ wird aus einer Spannungs- und einer Strommessung bestimmt, $R_\text{mess} = U / I$. Beide Messgeräte belasten die Schaltung, und es gibt zwei Möglichkeiten, sie anzuordnen:

- **Spannungsrichtig:** Das Voltmeter liegt direkt am Widerstand, das Amperemeter sieht auch den Voltmeterstrom. Gemessen wird $R \parallel R_V$. Gut bei kleinem $R$.
- **Stromrichtig:** Das Amperemeter liegt in Reihe mit $R$, das Voltmeter sieht auch die Spannung am Amperemeter. Gemessen wird $R + R_A$. Gut bei großem $R$.

Beide Fehler sind gleich groß bei etwa $R \approx \sqrt{R_A R_V}$.

#### Brücke und Abgleich

Eine Brückenschaltung aus zwei Spannungsteilern hat zwischen den Abgriffen die Spannung null, wenn beide Teiler dasselbe Verhältnis haben: $R_1 / R_2 = R_3 / R_4$. Das gilt unabhängig von der Speisespannung und ist die Grundlage vieler Messbrücken.

## Ausprobieren

### Strom- oder spannungsrichtig

Ein Widerstand soll gemessen werden. Das Amperemeter hat $R_A = 2\,\Omega$, das Voltmeter $R_V = 5\,\mathrm{k\Omega}$. Das Diagramm zeigt den Betrag des relativen Messfehlers über dem Widerstand $R$, für beide Schaltungen.

<div class="sim" data-sim="messung">
<div class="regler-zeile">
<lp-regler name="R" min="5" max="400" step="5" wert="100" nachkomma="0" einheit="Ω">Widerstand <i>R</i></lp-regler>
<lp-regler name="RA" min="0.5" max="20" step="0.5" wert="2" nachkomma="1" einheit="Ω">Amperemeter <i>R</i><sub>A</sub></lp-regler>
<lp-regler name="RV" min="500" max="10000" step="100" wert="5000" nachkomma="0" einheit="Ω">Voltmeter <i>R</i><sub>V</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="R / Ω" y-label="Fehler / %" beschriftung="Betrag des relativen Messfehlers über dem Widerstand"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Wo schneiden sich die beiden Kurven, und wie hängt die Stelle von $R_A$ und $R_V$ ab?
- Welche Schaltung nimmst du für einen Widerstand von 5 Ω, welche für 2 kΩ?

### Zwei Quellen und eine Last

Zwei Spannungsquellen mit Vorwiderständen $R_1 = 100\,\Omega$ und $R_2 = 200\,\Omega$ speisen über einen gemeinsamen Knoten die Last $R_3$. Du siehst die Gesamtspannung an der Last und ihre beiden Überlagerungsanteile.

<div class="sim" data-sim="ueberlagerung">
<div class="regler-zeile">
<lp-regler name="U1" min="0" max="24" step="0.5" wert="12" nachkomma="1" einheit="V">Quelle <i>U</i><sub>1</sub></lp-regler>
<lp-regler name="U2" min="0" max="24" step="0.5" wert="6" nachkomma="1" einheit="V">Quelle <i>U</i><sub>2</sub></lp-regler>
<lp-regler name="R3" min="50" max="1000" step="10" wert="300" nachkomma="0" einheit="Ω">Last <i>R</i><sub>3</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="R_3 / Ω" y-label="U_3 / V" beschriftung="Spannung an der Last über dem Lastwiderstand"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Setze $U_2$ auf null: Was bleibt von der Last übrig, und welcher Anteil ist das in den Messwerten?
- Wie ändert sich $U_3$, wenn $R_3$ sehr groß wird, und welcher Wert ist das (Leerlauf)?

## Üben

<section class="aufgabe">

### Aufgabe

Zwei Spannungsquellen $U_1 = 12\,\mathrm{V}$ mit $R_1 = 100\,\Omega$ und $U_2 = 6\,\mathrm{V}$ mit $R_2 = 200\,\Omega$ liegen mit ihren Minuspolen an einem gemeinsamen Bezugsknoten. Ihre Pluspole führen über $R_1$ und $R_2$ auf einen zweiten Knoten, an dem die Last $R_3 = 300\,\Omega$ gegen den Bezugsknoten liegt. Die Quellenströme $I_1$ und $I_2$ fließen im Erzeugerzählpfeilsystem aus den Pluspolen heraus. Bestimme

- **(a)** die Spannung $U_3$ an der Last,
- **(b)** die Leistung $P_2$ der Quelle 2 (Vorzeichen deuten),
- **(c)** den Lastwiderstand, bei dem die Last die größte Leistung bekommt.

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Knotenpotential" offen>

$$U_3\left(\frac{1}{R_1} + \frac{1}{R_2} + \frac{1}{R_3}\right) = \frac{U_1}{R_1} + \frac{U_2}{R_2}$$

$$U_3 = \frac{0{,}12\,\mathrm{A} + 0{,}03\,\mathrm{A}}{0{,}018333\,\mathrm{S}} = 8{,}182\,\mathrm{V}$$

Ein einziger Knoten genügt. Die Quellen mit Vorwiderstand liefern in der Knotengleichung ihre Kurzschlussströme $U/R$.

</lp-schritt>

<lp-schritt nr="2" titel="Kontrolle durch Überlagerung (Teil a)" hinweis="Eine Quelle abschalten heißt: kurzschließen. Wie teilt sich dann die andere Spannung?">

$$U_3' = U_1\,\frac{R_2 \parallel R_3}{R_1 + R_2 \parallel R_3} = 12\,\mathrm{V}\cdot\frac{120}{220} = 6{,}545\,\mathrm{V}$$

$$U_3'' = U_2\,\frac{R_1 \parallel R_3}{R_2 + R_1 \parallel R_3} = 6\,\mathrm{V}\cdot\frac{75}{275} = 1{,}636\,\mathrm{V}$$

Die Summe $6{,}545\,\mathrm{V} + 1{,}636\,\mathrm{V} = 8{,}182\,\mathrm{V}$ stimmt mit Schritt 1 überein.

</lp-schritt>

<lp-schritt nr="3" titel="Strom und Leistung der Quelle 2 (Teil b)" hinweis="Der Strom fließt aus dem Pluspol, wenn U_2 größer als U_3 ist. Ist es so?">

$$I_2 = \frac{U_2 - U_3}{R_2} = \frac{6\,\mathrm{V} - 8{,}182\,\mathrm{V}}{200\,\Omega} = -10{,}91\,\mathrm{mA}$$

$$P_2 = U_2\,I_2 = 6\,\mathrm{V}\cdot(-10{,}91\,\mathrm{mA}) = -65{,}45\,\mathrm{mW}$$

Im EZS ist ein negatives $P$ Aufnahme: Quelle 2 wird von Quelle 1 geladen, weil $U_3$ über $U_2$ liegt.

</lp-schritt>

<lp-schritt nr="4" titel="Ersatzquelle und Anpassung (Teil c)" hinweis="Von der Last aus gesehen: Leerlaufspannung und Innenwiderstand bestimmen.">

$$U_{LL} = \frac{U_1 R_2 + U_2 R_1}{R_1 + R_2} = \frac{2400 + 600}{300}\,\mathrm{V} = 10\,\mathrm{V},\qquad R_i = R_1 \parallel R_2 = 66{,}67\,\Omega$$

$$R_3 = R_i = 66{,}67\,\Omega,\qquad P_\text{max} = \frac{U_{LL}^2}{4R_i} = 0{,}375\,\mathrm{W}$$

Probe mit der Last aus der Aufgabe: $U_3 = 10\,\mathrm{V}\cdot 300 / (66{,}67 + 300) = 8{,}182\,\mathrm{V}$.

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="8.1818" toleranz="1" einheit="V" hinweis-falsch="Schau dir Schritt 1 an: Knotengleichung für den Knoten an der Last.">Deine Antwort (a) für <i>U</i><sub>3</sub></lp-eingabe>

<lp-eingabe richtig="-65.4545" toleranz="1" einheit="mW" hinweis-falsch="Schau dir Schritt 3 an: P_2 = U_2 · I_2, und I_2 kann negativ sein.">Deine Antwort (b) für <i>P</i><sub>2</sub></lp-eingabe>

<lp-eingabe richtig="66.6667" toleranz="1" einheit="Ω" hinweis-falsch="Schau dir Schritt 4 an: Anpassung bedeutet R_3 gleich dem Innenwiderstand der Ersatzquelle.">Deine Antwort (c) für <i>R</i><sub>3</sub></lp-eingabe>

</section>

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Ein Netz hat 5 Knoten und 8 Zweige. Wie viele unabhängige Maschengleichungen gibt es?</p>
<ol>
<li>3</li>
<li data-richtig>4</li>
<li>5</li>
<li>8</li>
</ol>
<p data-erklaerung>Es gibt k − 1 = 4 Knotengleichungen und m = z − (k − 1) = 8 − 4 = 4 Maschengleichungen. Zusammen sind es 8 Gleichungen für 8 Zweigströme.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>Wofür gilt die Überlagerung nicht?</p>
<ol>
<li>für Spannungen</li>
<li>für Ströme</li>
<li data-richtig>für Leistungen</li>
<li>für Netze mit zwei Quellen</li>
</ol>
<p data-erklaerung>Die Leistung ist quadratisch in Strom und Spannung. Aus den Beiträgen der Quellen lässt sich P nicht einfach addieren, man rechnet es aus der Gesamtspannung.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Eine Ersatzquelle hat U_LL = 20 V und R_i = 5 Ω. Welche Leistung gibt sie höchstens an eine Last ab?</p>
<ol>
<li>5 W</li>
<li>10 W</li>
<li data-richtig>20 W</li>
<li>80 W</li>
</ol>
<p data-erklaerung>P_max = U_LL² / (4 R_i) = 400 V² / 20 Ω = 20 W, bei R_L = R_i = 5 Ω.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Ein Widerstand von etwa 2 kΩ wird mit einem Amperemeter (R_A = 2 Ω) und einem Voltmeter (R_V = 5 kΩ) gemessen. Welche Schaltung macht den kleineren Fehler?</p>
<ol>
<li>Die spannungsrichtige, weil R groß ist.</li>
<li data-richtig>Die stromrichtige, weil R viel größer als R_A ist.</li>
<li>Beide gleich, weil R_A und R_V angegeben sind.</li>
<li>Keine, der Fehler ist immer größer als 10 %.</li>
</ol>
<p data-erklaerung>Stromrichtig misst man R + R_A, der Fehler ist R_A / R = 0,1 %. Spannungsrichtig misst man R ∥ R_V, der Fehler liegt bei fast 29 %. Die Grenze liegt bei etwa √(R_A · R_V) = 100 Ω.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Eine Brücke aus zwei Teilern ist abgeglichen, wenn R₁ / R₂ = R₃ / R₄ gilt. Mit R₁ = 100 Ω, R₂ = 200 Ω und R₃ = 150 Ω: Wie groß muss R₄ sein?</p>
<ol>
<li>75 Ω</li>
<li>150 Ω</li>
<li data-richtig>300 Ω</li>
<li>600 Ω</li>
</ol>
<p data-erklaerung>R₄ = R₃ · R₂ / R₁ = 150 Ω · 200 / 100 = 300 Ω. Beide Teiler haben dann das Verhältnis 1 : 2.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="6">
<p>Ein Netz hat viele Maschen, aber nur drei Knoten. Welches Verfahren führt auf die wenigsten Unbekannten?</p>
<ol>
<li>Zweigstromverfahren</li>
<li>Maschenstromverfahren</li>
<li data-richtig>Knotenpotentialverfahren</li>
<li>Überlagerung mit allen Quellen gleichzeitig</li>
</ol>
<p data-erklaerung>Das Knotenpotentialverfahren hat k − 1 Unbekannte, hier also nur 2. Das Maschenstromverfahren hätte so viele Unbekannte wie Maschen.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
