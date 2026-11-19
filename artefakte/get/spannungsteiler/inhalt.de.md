## Verstehen

Diese Übung hängt an einer einzigen Schaltung. Sie zeigt, warum Widerstände neben einer idealen Spannungsquelle keinen Einfluss haben, und was sich ändert, sobald die Quelle einen Innenwiderstand hat oder das Voltmeter nicht ideal ist.

#### Die Schaltung in Worten

Eine Spannungsquelle $U_q$ (zunächst ideal) liegt zwischen den Knoten 1 und 0. Vom Knoten 1 gehen drei Zweige zum Knoten 0:

- der Widerstand $R_1$,
- der Widerstand $R_3$,
- die Reihenschaltung aus $R_2$ und $R_4$. Der Knoten zwischen $R_2$ und $R_4$ heißt Knoten 2.

Gemessen wird die Spannung $U_2$ zwischen den Knoten 2 und 0, also an $R_4$. Dort liegt das Voltmeter mit dem Innenwiderstand $R_M$. Die Werte sind $U_q = 15\,\mathrm{V}$, $R_1 = 470\,\Omega$, $R_2 = 1{,}5\,\mathrm{k\Omega}$, $R_3 = 680\,\Omega$ und $R_4 = 3{,}3\,\mathrm{k\Omega}$.

#### Ideale Quelle, ideales Voltmeter

Die ideale Quelle erzwingt $U_{10} = U_q$, unabhängig vom Strom. $R_1$ und $R_3$ liegen direkt parallel zur Quelle. Sie ziehen zwar Strom, ändern aber die Spannung am Zweig $R_2$–$R_4$ nicht. Dieser Zweig ist ein unbelasteter Spannungsteiler:

$$U_2 = U_q\,\frac{R_4}{R_2 + R_4}$$

#### Reales Voltmeter

Das Voltmeter liegt parallel zu $R_4$. Dadurch sinkt der Widerstand zwischen 2 und 0, und der Messwert ist kleiner als der ideale:

$$U_2 = U_q\,\frac{R_4 \parallel R_M}{R_2 + R_4 \parallel R_M}$$

Als Ersatzquelle an den Klemmen 2 und 0 hat das Netz die Leerlaufspannung $U_0 = U_q R_4/(R_2 + R_4)$ und den Innenwiderstand $R_{20} = R_2 \parallel R_4$ (die ideale Quelle ist ein Kurzschluss, $R_1$ und $R_3$ fallen weg). Das Voltmeter zeigt dann

$$U_\text{mess} = U_0\,\frac{R_M}{R_{20} + R_M}$$

Der Fehler ist klein, wenn $R_M$ groß gegen $R_{20}$ ist. Bei $R_M = 100\,R_{20}$ liegt er bei fast genau 1 %.

#### Reale Quelle

Hat die Quelle einen Innenwiderstand $R_i$ in Reihe, ist die Klemmenspannung $U_{10} = U_q - R_i I_q$. Der Quellenstrom $I_q$ hängt von der gesamten Last ab, also auch von $R_1 \parallel R_3$. Damit spielen $R_1$ und $R_3$ jetzt eine Rolle:

$$R_L = (R_1 \parallel R_3) \parallel (R_2 + R_4), \qquad U_{10} = U_q\,\frac{R_L}{R_i + R_L}$$

Annahmen der einfachen Lösung: ideale Quelle ($R_i = 0$) und ideales Voltmeter ($R_M \to \infty$). Nur dann ist $U_2 = U_q R_4/(R_2 + R_4)$ exakt.

## Ausprobieren

### Quelle und Voltmeter verändern

Verändere den Innenwiderstand der Quelle, den des Voltmeters und $R_3$. Das Diagramm zeigt $U_2$ über $R_3$. Die gestrichelte Linie ist der ideale Wert.

<div class="sim" data-sim="teiler">
<div class="regler-zeile">
<lp-regler name="Ri" min="0" max="200" step="5" wert="0" nachkomma="0" einheit="Ω">Quelle <i>R</i><sub>i</sub></lp-regler>
<lp-regler name="RM" min="5" max="500" step="5" wert="100" nachkomma="0" einheit="kΩ">Voltmeter <i>R</i><sub>M</sub></lp-regler>
<lp-regler name="R3" min="50" max="2000" step="10" wert="680" nachkomma="0" einheit="Ω">Widerstand <i>R</i><sub>3</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="R_3 / Ω" y-label="U_2 / V" beschriftung="Spannung U2 über dem Widerstand R3"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Setze $R_i$ auf 0: Warum ist die Kurve eine waagerechte Linie?
- Mit $R_i > 0$ und kleinem $R_3$: Wie ändert sich $U_2$, und was passiert mit dem Quellenstrom?
- Wie groß muss $R_M$ sein, damit der Fehler unter 1 % bleibt?

## Üben

<section class="aufgabe">

### Aufgabe

Für die beschriebene Schaltung gelten $U_q = 15\,\mathrm{V}$, $R_1 = 470\,\Omega$, $R_2 = 1{,}5\,\mathrm{k\Omega}$, $R_3 = 680\,\Omega$ und $R_4 = 3{,}3\,\mathrm{k\Omega}$. Bestimme

- **(a)** $U_2$ für ideale Quelle und ideales Voltmeter,
- **(b)** $U_2$, die ein Voltmeter mit $R_M = 100\,\mathrm{k\Omega}$ anzeigt (ideale Quelle). Ist der Fehler kleiner als 1 %?
- **(c)** $U_2$ bei einer Quelle mit $R_i = 50\,\Omega$ (ideales Voltmeter).

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Knoten erkennen" offen>

$R_1$, $R_3$ und die Reihenschaltung $R_2 + R_4$ liegen zwischen den Knoten 1 und 0, also alle parallel zur Quelle. $R_4$ liegt zwischen 2 und 0.

</lp-schritt>

<lp-schritt nr="2" titel="Ideale Werte (Teil a)" hinweis="R_1 und R_3 liegen parallel zur idealen Quelle. Spielen sie eine Rolle?">

$$U_2 = U_q\,\frac{R_4}{R_2 + R_4} = 15\,\mathrm{V} \cdot \frac{3{,}3}{4{,}8} = 10{,}3125\,\mathrm{V}$$

$R_1$ und $R_3$ erhöhen nur den Quellenstrom, die Spannung $U_{10} = 15\,\mathrm{V}$ bleibt gleich.

</lp-schritt>

<lp-schritt nr="3" titel="Reales Voltmeter (Teil b)" hinweis="R_M liegt parallel zu R_4.">

$$R_4 \parallel R_M = \frac{3300 \cdot 100\,000}{3300 + 100\,000}\,\Omega = 3194{,}6\,\Omega$$

$$U_2 = 15\,\mathrm{V} \cdot \frac{3194{,}6}{1500 + 3194{,}6} = 10{,}2072\,\mathrm{V}$$

Der Fehler ist $10{,}2072/10{,}3125 - 1 = -1{,}02\,\%$, also **nicht** kleiner als 1 %. Mit $R_{20} = R_2 \parallel R_4 = 1031{,}25\,\Omega$ ist der Fehler $R_{20}/(R_{20} + R_M)$, für unter 1 % braucht man also $R_M \geq 99\,R_{20} \approx 102{,}1\,\mathrm{k\Omega}$ (Faustregel: $100\,R_{20} \approx 103{,}1\,\mathrm{k\Omega}$).

</lp-schritt>

<lp-schritt nr="4" titel="Reale Quelle (Teil c)" hinweis="Jetzt zählen alle Zweige: Die Gesamtlast an der Quelle bestimmt die Klemmenspannung.">

$$R_1 \parallel R_3 = 277{,}91\,\Omega, \qquad R_L = 277{,}91\,\Omega \parallel 4800\,\Omega = 262{,}70\,\Omega$$

$$U_{10} = 15\,\mathrm{V} \cdot \frac{262{,}70}{50 + 262{,}70} = 12{,}602\,\mathrm{V}, \qquad U_2 = U_{10}\,\frac{R_4}{R_2 + R_4} = 8{,}664\,\mathrm{V}$$

Der Quellenstrom beträgt $12{,}602\,\mathrm{V} / 262{,}70\,\Omega = 47{,}97\,\mathrm{mA}$ und erzeugt an $R_i$ einen Spannungsabfall von $2{,}40\,\mathrm{V}$.

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="10.3125" toleranz="0.5" einheit="V" hinweis-falsch="Schau dir Schritt 2 an: unbelasteter Teiler R_4 / (R_2 + R_4).">Deine Antwort (a) für <i>U</i><sub>2</sub> ideal</lp-eingabe>

<lp-eingabe richtig="10.2072" toleranz="0.5" einheit="V" hinweis-falsch="Schau dir Schritt 3 an: R_M parallel zu R_4 im Teiler.">Deine Antwort (b) für <i>U</i><sub>2</sub> mit Voltmeter</lp-eingabe>

<lp-eingabe richtig="8.6636" toleranz="0.5" einheit="V" hinweis-falsch="Schau dir Schritt 4 an: erst die Klemmenspannung U_10 aus der Gesamtlast, dann den Teiler.">Deine Antwort (c) für <i>U</i><sub>2</sub> mit realer Quelle</lp-eingabe>

</section>

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Wie viele Zweige liegen in der beschriebenen Schaltung zwischen den Knoten 1 und 0, also parallel zur Quelle?</p>
<ol>
<li>Zwei</li>
<li data-richtig>Drei</li>
<li>Vier</li>
<li>Einer</li>
</ol>
<p data-erklaerung>R₁, R₃ und die Reihenschaltung R₂ + R₄. Das sind drei Zweige.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>Warum haben R₁ und R₃ bei einer idealen Quelle keinen Einfluss auf U₂?</p>
<ol>
<li>Weil durch sie kein Strom fließt.</li>
<li data-richtig>Weil die Quelle die Spannung U₁₀ festlegt, egal wie viel Strom sie liefern muss.</li>
<li>Weil sie in Reihe mit R₄ liegen.</li>
<li>Weil R₁ und R₃ nur Spannungsteiler sind.</li>
</ol>
<p data-erklaerung>Durch R₁ und R₃ fließt durchaus Strom. Sie vergrößern nur den Quellenstrom. Die Spannung am Zweig R₂–R₄ bleibt U_q.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Was zeigt ein Voltmeter mit R_M gegen null an, das parallel zu R₄ liegt?</p>
<ol>
<li>Die ideale Spannung U₂.</li>
<li>Die Quellenspannung U_q.</li>
<li data-richtig>Etwa null, weil es R₄ kurzschließt.</li>
<li>Es zeigt etwas Unbestimmtes an.</li>
</ol>
<p data-erklaerung>Ein sehr kleiner Innenwiderstand schließt R₄ kurz. Knoten 2 liegt dann auf dem Potential von Knoten 0. Die Messung zerstört genau die Größe, die gemessen werden soll.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Ein reales Voltmeter liegt parallel zu R₄. Zeigt es einen größeren oder kleineren Wert als den idealen?</p>
<ol>
<li>Einen größeren, weil mehr Strom fließt.</li>
<li data-richtig>Einen kleineren, weil R₄ ∥ R_M kleiner als R₄ ist.</li>
<li>Denselben Wert, weil die Quelle ideal ist.</li>
<li>Das hängt nur von R₁ ab.</li>
</ol>
<p data-erklaerung>Der Widerstand zwischen 2 und 0 sinkt, der untere Teil des Teilers bekommt weniger Spannung. Auch bei idealer Quelle verfälscht das Voltmeter das Ergebnis.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Ein Messkreis hat an den Klemmen 2 und 0 den Innenwiderstand R₂₀ = 2 kΩ. Welcher Voltmeter-Innenwiderstand ergibt höchstens etwa 1 % Fehler?</p>
<ol>
<li>R_M ≥ 2 kΩ</li>
<li>R_M ≥ 20 kΩ</li>
<li data-richtig>R_M ≥ 200 kΩ</li>
<li>R_M ≥ 2 MΩ ist zwingend nötig</li>
</ol>
<p data-erklaerung>Der Fehler ist R₂₀ / (R₂₀ + R_M). Bei R_M = 100 · R₂₀ = 200 kΩ sind das 0,99 %.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="6">
<p>Was ist der Unterschied zwischen einem Potential und einer Spannung?</p>
<ol>
<li>Es gibt keinen Unterschied.</li>
<li data-richtig>Ein Potential gehört zu einem Knoten (gegen einen Bezugsknoten), eine Spannung ist die Differenz zweier Potentiale.</li>
<li>Ein Potential gehört zu einem Zweig, eine Spannung zu einem Knoten.</li>
<li>Ein Potential ist immer positiv.</li>
</ol>
<p data-erklaerung>Zum Beispiel U₁₀ = φ₁ − φ₀. Über einem Zweig fällt eine Spannung ab, ein Potential hat nur ein Knoten.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
