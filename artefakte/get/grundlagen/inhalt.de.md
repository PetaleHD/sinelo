## Verstehen

Bevor Netzwerke berechnet werden, brauchst du ein paar Werkzeuge: eindeutige Zählpfeile, ein Modell für Quellen, die Teiler und die Frage, wie Messgeräte das Messobjekt verändern. Alles hier ist die Grundlage für die weiteren Seiten im Modul.

#### Zählpfeile sind Vereinbarungen

Spannungs- und Strompfeile legen nur fest, in welche Richtung ein Ergebnis positiv gezählt wird. Zeigen beide Pfeile an einem Bauteil in dieselbe Richtung, spricht man vom **Verbraucherzählpfeilsystem** (VZS): Dann bedeutet $P = U \cdot I > 0$, dass das Bauteil Leistung aufnimmt. Zeigen sie entgegengesetzt, gilt das **Erzeugerzählpfeilsystem** (EZS): $P = U \cdot I > 0$ heißt dann, dass das Bauteil Leistung abgibt.

Ein negatives Ergebnis ist kein Fehler, es sagt nur, dass die tatsächliche Richtung dem Pfeil entgegenläuft. Eine Spannungsquelle, die geladen wird, hat im EZS deshalb ein negatives $P$.

#### Ideale Quellen

<table class="daten">
<caption>Eigenschaften idealer Quellen</caption>
<thead><tr><th scope="col"></th><th scope="col">Spannungsquelle</th><th scope="col">Stromquelle</th></tr></thead>
<tbody>
<tr><td>legt fest</td><td>$U = U_q$</td><td>$I = I_q$</td></tr>
<tr><td>Innenwiderstand</td><td>0</td><td>unendlich</td></tr>
<tr><td>beim Abschalten ersetzen durch</td><td>Kurzschluss</td><td>Leerlauf</td></tr>
<tr><td>verboten</td><td>kurzschließen</td><td>offen lassen</td></tr>
<tr><td>ohne Wirkung auf den Rest</td><td>alles parallel dazu</td><td>alles in Reihe dazu</td></tr>
</tbody>
</table>

Die letzte Zeile ist ein Werkzeug: Ein Widerstand parallel zu einer idealen Spannungsquelle ändert keine Spannung im übrigen Netz, er erhöht nur den Quellenstrom.

#### Reale Quellen und Quellenumwandlung

Eine echte Quelle verliert intern etwas. Bei der Spannungsquelle sinkt die Klemmenspannung mit dem Strom, das modelliert $R_i$ **in Reihe**, weil der ganze Laststrom hindurch muss:

$$U = U_q - R_i\,I$$

Bei der Stromquelle fließt mit steigender Spannung intern mehr Strom ab, das modelliert $R_i$ **parallel**, weil er an derselben Spannung wie die Last liegt:

$$I = I_q - \frac{U}{R_i}$$

Beide Modelle haben dieselbe Kennlinie nach außen, wenn $U_q = I_q R_i$ gilt. Leerlaufspannung und Kurzschlussstrom sind $U_{LL} = U_q$ und $I_K = U_q / R_i$, immer gilt $R_i = U_{LL}/I_K$. Die Umwandlung ist nur nach außen gleichwertig: Die Verlustleistung im $R_i$ selbst unterscheidet sich in den beiden Modellen.

#### Spannungs- und Stromteiler

Fließt durch $R_1$ und $R_2$ derselbe Strom, teilt sich die Spannung im Verhältnis der Widerstände:

$$U_2 = U\,\frac{R_2}{R_1 + R_2}$$

Beim Stromteiler liegen beide Widerstände an derselben Spannung, im Zähler steht der jeweils **andere** Widerstand:

$$I_2 = I\,\frac{R_1}{R_1 + R_2}$$

Der häufigste Fehler beim Spannungsteiler: Sobald am Abgriff eine Last $R_L$ hängt, liegt sie parallel zu $R_2$, und im Nenner steht $R_2 \parallel R_L$. Die einfache Formel gilt nur unbelastet oder für $R_L \gg R_2$.

#### Messgeräte und Bereichserweiterung

Ein Voltmeter misst eine Spannung zwischen zwei Punkten und wird deshalb **parallel** angeschlossen. Es zweigt einen Strom $U/R_V$ ab, ideal wäre $R_V \to \infty$. Ein Amperemeter misst den Strom durch eine Leitung und liegt **in Reihe**. An ihm fällt $I \cdot R_A$ ab, ideal wäre $R_A \to 0$.

Ein Messwerk hat einen Innenwiderstand $R_i$ und einen Vollausschlag $U_M = R_i I_M$. Den Bereich erweitert man so:

- **Spannungsbereich erweitern:** Vorwiderstand in Reihe zum Messwerk, damit sich die Spannung aufteilt: $R_\text{vor} = R_i\left(\dfrac{U_\text{max}}{U_M} - 1\right)$.
- **Strombereich erweitern:** Nebenwiderstand (Shunt) parallel zum Messwerk, damit sich der Strom aufteilt: $R_\text{sh} = R_i\,\dfrac{I_M}{I_\text{max} - I_M}$.

#### Kondensator und Spule bei Gleichstrom

Im eingeschwungenen Zustand fließt durch einen Kondensator kein Strom, er wirkt wie ein **Leerlauf** und speichert die Energie $W = \tfrac12 C U^2$. An einer Spule fällt keine Gleichspannung ab, sie wirkt wie ein **Kurzschluss** und speichert $W = \tfrac12 L I^2$.

#### Rezept: Ersatzspannungsquelle

- Klemmen A und B festlegen, Last abtrennen.
- $R_i$ bestimmen: ideale Spannungsquellen kurzschließen, ideale Stromquellen öffnen, Widerstand zwischen A und B ausrechnen.
- $U_{LL}$ bestimmen: Leerlaufspannung an A–B, zum Beispiel mit Teiler, Überlagerung oder Knotenpotential. Alternativ $I_K$ und die Kontrolle $R_i = U_{LL}/I_K$.
- Last anschließen: $U_L = U_{LL}\,\dfrac{R_L}{R_i + R_L}$. Die größte Leistung gibt die Quelle bei $R_L = R_i$ ab: $P_\text{max} = \dfrac{U_{LL}^2}{4R_i}$, der Wirkungsgrad ist dann 50 %.

## Ausprobieren

### Reale Quelle mit Last

Eine Spannungsquelle mit Innenwiderstand speist einen Lastwiderstand. Verändere $R_L$ und beobachte, wann die Leistung an der Last am größten wird.

<div class="sim" data-sim="quelle">
<div class="regler-zeile">
<lp-regler name="Uq" min="1" max="24" step="0.5" wert="12" nachkomma="1" einheit="V">Quellenspannung <i>U</i><sub>q</sub></lp-regler>
<lp-regler name="Ri" min="0.5" max="20" step="0.5" wert="4" nachkomma="1" einheit="Ω">Innenwiderstand <i>R</i><sub>i</sub></lp-regler>
<lp-regler name="RL" min="0.5" max="50" step="0.5" wert="10" nachkomma="1" einheit="Ω">Last <i>R</i><sub>L</sub></lp-regler>
<button type="button" class="knopf sekundaer" data-sim-zuruecksetzen>Anpassung R_L = R_i</button>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="R_L / Ω" y-label="P_L / W" beschriftung="Leistung an der Last über dem Lastwiderstand"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Bei welchem $R_L$ liegt das Maximum, und wie groß ist der Wirkungsgrad dort?
- Was passiert mit der Klemmenspannung, wenn $R_L$ sehr groß wird, und was, wenn $R_L$ sehr klein wird?

### Belasteter Spannungsteiler

Ein Teiler aus $R_1$ und $R_2$ liegt an 12 V. Am Abgriff hängt eine Last $R_L$. Die gestrichelte Linie ist die Spannung ohne Last.

<div class="sim" data-sim="teiler">
<div class="regler-zeile">
<lp-regler name="R1" min="1" max="10" step="0.1" wert="4.7" nachkomma="1" einheit="kΩ">Widerstand <i>R</i><sub>1</sub></lp-regler>
<lp-regler name="R2" min="1" max="10" step="0.1" wert="4.7" nachkomma="1" einheit="kΩ">Widerstand <i>R</i><sub>2</sub></lp-regler>
<lp-regler name="RL" min="0.5" max="50" step="0.5" wert="4.7" nachkomma="1" einheit="kΩ">Last <i>R</i><sub>L</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="R_L / kΩ" y-label="U_2 / V" beschriftung="Teilerspannung über dem Lastwiderstand"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Ab welchem Verhältnis $R_L / R_2$ weicht die Spannung weniger als etwa 5 % vom unbelasteten Wert ab?
- Warum hilft es, $R_1$ und $R_2$ klein zu wählen, wenn der Teiler belastet wird? Was kostet das?

## Üben

<section class="aufgabe">

### Aufgabe

Ein Drehspulmesswerk hat den Innenwiderstand $R_i = 1{,}5\,\mathrm{k\Omega}$ und zeigt Vollausschlag bei $I_M = 100\,\mathrm{\mu A}$. Daraus sollen zwei Messgeräte werden. Bestimme

- **(a)** den Vorwiderstand für einen Spannungsbereich bis $U_\text{max} = 30\,\mathrm{V}$,
- **(b)** den Nebenwiderstand für einen Strombereich bis $I_\text{max} = 1\,\mathrm{A}$.

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Spannung am Messwerk" offen>

$$U_M = R_i\,I_M = 1500\,\Omega \cdot 100\,\mu\mathrm{A} = 0{,}15\,\mathrm{V}$$

Das Messwerk verträgt bei Vollausschlag nur 0,15 V. Alles darüber muss woanders abfallen.

</lp-schritt>

<lp-schritt nr="2" titel="Vorwiderstand (Teil a)" hinweis="In Reihe: Der Strom ist gleich, die Spannung teilt sich auf.">

$$R_\text{vor} = R_i\left(\frac{U_\text{max}}{U_M} - 1\right) = 1500\,\Omega \cdot \left(\frac{30\,\mathrm{V}}{0{,}15\,\mathrm{V}} - 1\right) = 298{,}5\,\mathrm{k\Omega}$$

Bei 30 V fließt $I_M = 30\,\mathrm{V} / 300\,\mathrm{k\Omega} = 100\,\mu\mathrm{A}$ durch die Reihenschaltung. Das Voltmeter hat damit insgesamt $300\,\mathrm{k\Omega}$ (10 kΩ pro Volt Bereich).

</lp-schritt>

<lp-schritt nr="3" titel="Nebenwiderstand (Teil b)" hinweis="Parallel: Die Spannung ist gleich, der Strom teilt sich auf.">

$$R_\text{sh} = R_i\,\frac{I_M}{I_\text{max} - I_M} = 1500\,\Omega \cdot \frac{100\,\mu\mathrm{A}}{1\,\mathrm{A} - 100\,\mu\mathrm{A}} \approx 0{,}1500\,\Omega$$

Durch das Messwerk gehen 100 µA, der Rest von 0,9999 A durch den Nebenwiderstand. An beiden liegt dieselbe Spannung von 0,15 V.

</lp-schritt>

<lp-schritt nr="4" titel="Kontrolle: Gesamtwiderstand des Amperemeters" hinweis="Wie groß ist R_i parallel zu R_sh?">

$$R_A = R_i \parallel R_\text{sh} = \frac{U_M}{I_\text{max}} = \frac{0{,}15\,\mathrm{V}}{1\,\mathrm{A}} = 0{,}15\,\Omega$$

Der Spannungsabfall des Amperemeters bei Vollausschlag ist immer $U_M$. Je größer der Bereich, desto kleiner wird der Gerätewiderstand.

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="298.5" toleranz="1" einheit="kΩ" hinweis-falsch="Schau dir Schritt 2 an: Vorwiderstand in Reihe, R_vor = R_i (U_max / U_M - 1).">Deine Antwort (a) für <i>R</i><sub>vor</sub></lp-eingabe>

<lp-eingabe richtig="0.150015" toleranz="1" einheit="Ω" hinweis-falsch="Schau dir Schritt 3 an: Nebenwiderstand parallel, R_sh = R_i I_M / (I_max - I_M).">Deine Antwort (b) für <i>R</i><sub>sh</sub></lp-eingabe>

</section>

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Im Erzeugerzählpfeilsystem ist $P = U \cdot I$ an einer Spannungsquelle negativ. Was bedeutet das?</p>
<ol>
<li>Die Quelle ist defekt.</li>
<li data-richtig>Die Quelle nimmt Leistung auf, sie wird zum Beispiel geladen.</li>
<li>Die Quelle gibt Leistung ab.</li>
<li>Der Strom ist null.</li>
</ol>
<p data-erklaerung>Im EZS bedeutet ein positives P Abgabe. Ein negatives P heißt Aufnahme, etwa bei einem Akku, der geladen wird.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>Warum liegt der Innenwiderstand einer realen Spannungsquelle in Reihe?</p>
<ol>
<li>Weil die Quelle eine Spannung von null hat.</li>
<li data-richtig>Weil der ganze Laststrom hindurch muss und dort Spannung abfällt.</li>
<li>Weil er an der Klemmenspannung liegt.</li>
<li>Weil sonst die Leerlaufspannung sinkt.</li>
</ol>
<p data-erklaerung>Das Modell U = U_q − R_i · I beschreibt, dass die Klemmenspannung mit dem Strom sinkt. Das passt nur zu einem Widerstand, den der gesamte Strom durchfließt.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Eine reale Stromquelle mit I_q = 2 A und R_i = 5 Ω soll als Spannungsquelle modelliert werden. Welche Werte gelten?</p>
<ol>
<li>U_q = 0,4 V, R_i = 5 Ω in Reihe</li>
<li data-richtig>U_q = 10 V, R_i = 5 Ω in Reihe</li>
<li>U_q = 10 V, R_i = 5 Ω parallel</li>
<li>U_q = 2,5 V, R_i = 0,2 Ω in Reihe</li>
</ol>
<p data-erklaerung>U_q = I_q · R_i = 10 V, der Innenwiderstand bleibt gleich und wandert von parallel nach in Reihe.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Wie wird ein Voltmeter angeschlossen, und welchen Innenwiderstand sollte es idealerweise haben?</p>
<ol>
<li>In Reihe, möglichst klein.</li>
<li>In Reihe, möglichst groß.</li>
<li>Parallel, möglichst klein.</li>
<li data-richtig>Parallel, möglichst groß.</li>
</ol>
<p data-erklaerung>Das Voltmeter misst zwischen zwei Punkten. Es soll dabei möglichst keinen Strom abzweigen, also einen sehr großen Innenwiderstand haben.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Zwei Widerstände R₁ = 1 kΩ und R₂ = 3 kΩ liegen parallel an einem Strom I. Welchen Anteil von I führt R₁?</p>
<ol>
<li>25 %</li>
<li>33 %</li>
<li>67 %</li>
<li data-richtig>75 %</li>
</ol>
<p data-erklaerung>Stromteiler: I₁ = I · R₂ / (R₁ + R₂) = I · 3 / 4. Der kleinere Widerstand führt den größeren Strom.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="6">
<p>Bei welchem Lastwiderstand gibt eine reale Quelle mit festem Innenwiderstand die größte Leistung ab, und wie groß ist dann der Wirkungsgrad?</p>
<ol>
<li>R_L = 0, Wirkungsgrad 0 %</li>
<li>R_L sehr groß, Wirkungsgrad 100 %</li>
<li data-richtig>R_L = R_i, Wirkungsgrad 50 %</li>
<li>R_L = 2 R_i, Wirkungsgrad 67 %</li>
</ol>
<p data-erklaerung>Die Leistung an der Last wird bei R_L = R_i maximal. Dann fällt an R_i genauso viel Leistung ab wie an der Last, der Wirkungsgrad ist 50 %.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
