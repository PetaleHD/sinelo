## Verstehen

Ruhende Ladungen erzeugen ein elektrisches Feld. Aus dem Feld folgen Kräfte, Spannungen und die Kapazität von Kondensatoren. Dieses Kapitel baut von der Punktladung bis zu Kondensatornetzen auf.

#### Coulomb-Gesetz und Feldstärke

Zwei Punktladungen $Q_1$ und $Q_2$ im Abstand $r$ üben die Kraft

$$F = \frac{Q_1 Q_2}{4\pi\varepsilon\,r^2}$$

aufeinander aus, gleichnamige Ladungen stoßen sich ab. Mit der Feldkonstante $\varepsilon_0 = 8{,}854 \cdot 10^{-12}\,\mathrm{As/(Vm)}$ ist $\tfrac{1}{4\pi\varepsilon_0} \approx 9 \cdot 10^9\,\mathrm{Vm/(As)}$. In einem Stoff gilt $\varepsilon = \varepsilon_0\varepsilon_r$. Die Feldstärke ist die Kraft pro Ladung, $\vec E = \vec F / Q$, und die Flussdichte ist $\vec D = \varepsilon \vec E$. Eine positive Ladung erzeugt ein Feld, das von ihr wegzeigt, eine negative eines, das zu ihr hinzeigt.

#### Überlagerung der Felder

Die Felder mehrerer Ladungen addieren sich **vektoriell**, also komponentenweise, nie nur die Beträge. Vorgehen für einen Punkt $P$:

- Für jede Ladung den Vektor von der Ladung zum Punkt und seinen Betrag $r$ bestimmen.
- Die Feldstärke dieser Ladung hat den Betrag $\dfrac{|Q|}{4\pi\varepsilon r^2}$ und zeigt vom Punkt weg (für $Q > 0$) oder zur Ladung hin (für $Q < 0$).
- Komponenten getrennt addieren und am Ende den Betrag $\sqrt{E_x^2 + E_y^2}$ bilden.

Das Potential ist dagegen eine Zahl, kein Vektor: $\varphi = \sum Q_i / (4\pi\varepsilon r_i)$ mit $\varphi(\infty) = 0$. Es lässt sich einfach addieren.

#### Plattenkondensator

Zwischen zwei Platten der Fläche $A$ im Abstand $d$ ist das Feld homogen, wenn die Ränder vernachlässigt werden dürfen:

$$C = \varepsilon\,\frac{A}{d}, \qquad Q = C\,U, \qquad W = \tfrac12 C U^2$$

#### Geschichtete Dielektrika

- **Längsschichtung** (Grenzfläche parallel zu $\vec E$): Die Spannung über dem Abstand $d$ ist in beiden Bereichen gleich, also ist $E = U/d$ überall gleich. $D = \varepsilon E$ springt. Die Teilkapazitäten liegen **parallel**.
- **Querschichtung** (Grenzfläche senkrecht zu $\vec E$): $D$ ist überall gleich, $E$ springt. Die Teilkapazitäten liegen in **Reihe**.

#### Kapazitäten zusammenfassen

Kondensatoren verhalten sich umgekehrt zu Widerständen: Parallel addieren sich die Kapazitäten, $C = C_1 + C_2$. In Reihe addieren sich die Kehrwerte, $\dfrac{1}{C} = \dfrac{1}{C_1} + \dfrac{1}{C_2}$.

Bei Reihenschaltung trägt jeder Kondensator dieselbe Ladung, der **kleinere** bekommt die **größere** Spannung (kapazitiver Teiler):

$$\frac{U_1}{U_2} = \frac{C_2}{C_1}, \qquad U_1 = U\,\frac{C_2}{C_1 + C_2}$$

Das gilt für anfangs ungeladene Kondensatoren.

## Ausprobieren

### Kondensator mit Flüssigkeit (Längsschichtung)

Ein Plattenkondensator steht senkrecht. Die Platten sind 4 cm breit und 10 cm hoch, ihr Abstand ist 1 mm, die Spannung 10 V. Eine Flüssigkeit mit der Zahl $\varepsilon_r$ füllt ihn bis zur Höhe $h$. Der Aufbau dient als Füllstandsmesser.

<div class="sim" data-sim="fuellstand">
<div class="regler-zeile">
<lp-regler name="h" min="0" max="10" step="0.5" wert="4" nachkomma="1" einheit="cm">Füllhöhe <i>h</i></lp-regler>
<lp-regler name="er" min="1" max="80" step="0.1" wert="2.3" nachkomma="1">Zahl <i>ε</i><sub>r</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="h / cm" y-label="C / pF" beschriftung="Kapazität über der Füllhöhe"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Wie hängt $C$ von $h$ ab, und warum ist die Kurve eine Gerade?
- Was ändert sich an $E$ und was an $D$, wenn die Grenzfläche zwischen den Platten wandert?

### Kapazitiver Teiler

Zwei Kondensatoren liegen in Reihe an der Spannung $U$. Das Diagramm zeigt, wie sich $U$ auf beide verteilt, wenn $C_1$ verändert wird.

<div class="sim" data-sim="teiler">
<div class="regler-zeile">
<lp-regler name="U" min="1" max="24" step="0.5" wert="12" nachkomma="1" einheit="V">Spannung <i>U</i></lp-regler>
<lp-regler name="C1" min="1" max="50" step="1" wert="10" nachkomma="0" einheit="nF">Kapazität <i>C</i><sub>1</sub></lp-regler>
<lp-regler name="C2" min="1" max="50" step="1" wert="40" nachkomma="0" einheit="nF">Kapazität <i>C</i><sub>2</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="C_1 / nF" y-label="U / V" beschriftung="Teilspannungen über C1"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Welcher Kondensator bekommt die größere Spannung, und wie verhält sich die Ladung auf beiden?
- Was ist die Gesamtkapazität, wenn $C_1 = C_2$ gilt?

## Üben

<section class="aufgabe">

### Aufgabe

In der Ebene liegt die Punktladung $Q_1 = +4\,\mathrm{nC}$ im Ursprung und die Punktladung $Q_2 = -2\,\mathrm{nC}$ bei $(0{,}10\,\mathrm{m} \,|\, 0)$. Im Vakuum soll der Punkt $P = (0{,}05\,\mathrm{m} \,|\, 0{,}12\,\mathrm{m})$ untersucht werden. Bestimme

- **(a)** den Betrag der Feldstärke $E$ in $P$,
- **(b)** den Betrag der Kraft auf eine Probeladung $q_3 = -5\,\mathrm{nC}$ in $P$ und ihre Richtung,
- **(c)** das Potential $\varphi$ in $P$ mit $\varphi(\infty) = 0$.

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Abstände" offen>

$$r_1 = \sqrt{0{,}05^2 + 0{,}12^2}\,\mathrm{m} = 0{,}13\,\mathrm{m},\qquad r_2 = \sqrt{(0{,}05-0{,}10)^2 + 0{,}12^2}\,\mathrm{m} = 0{,}13\,\mathrm{m}$$

Beide Ladungen liegen gleich weit von $P$ entfernt. Die Richtungen sind $(5 \,|\, 12)/13$ von $Q_1$ weg und $(5 \,|\, -12)/13$ von $Q_2$ aus gesehen.

</lp-schritt>

<lp-schritt nr="2" titel="Beträge der Einzelfelder" hinweis="Positiv: weg von der Ladung. Negativ: zur Ladung hin.">

$$E_1 = \frac{Q_1}{4\pi\varepsilon_0 r_1^2} = 2127\,\frac{\mathrm{V}}{\mathrm{m}},\qquad E_2 = \frac{|Q_2|}{4\pi\varepsilon_0 r_2^2} = 1064\,\frac{\mathrm{V}}{\mathrm{m}}$$

$\vec E_1$ zeigt von $Q_1$ weg, also in Richtung $(5 \,|\, 12)/13$. $\vec E_2$ zeigt zu $Q_2$ hin, also von $P$ nach $(0{,}10 \,|\, 0)$, in Richtung $(5 \,|\, -12)/13$.

</lp-schritt>

<lp-schritt nr="3" titel="Komponentenweise addieren (Teil a)" hinweis="Nie die Beträge addieren. Erst x und y getrennt.">

$$\vec E_1 = (818{,}2 \,|\, 1963{,}6)\,\tfrac{\mathrm{V}}{\mathrm{m}},\qquad \vec E_2 = (409{,}1 \,|\, -981{,}8)\,\tfrac{\mathrm{V}}{\mathrm{m}}$$

$$\vec E = (1227{,}2 \,|\, 981{,}8)\,\tfrac{\mathrm{V}}{\mathrm{m}},\qquad |\vec E| = 1571{,}6\,\tfrac{\mathrm{V}}{\mathrm{m}}$$

Das Feld zeigt etwa unter $38{,}7^\circ$ gegen die x-Achse nach oben rechts.

</lp-schritt>

<lp-schritt nr="4" titel="Kraft auf die Probeladung (Teil b)" hinweis="F = q · E. Was bedeutet ein negatives q?">

$$F = |q_3|\,|\vec E| = 5\,\mathrm{nC} \cdot 1571{,}6\,\tfrac{\mathrm{V}}{\mathrm{m}} = 7{,}858\,\mu\mathrm{N}$$

Weil $q_3$ negativ ist, zeigt die Kraft **entgegen** $\vec E$, also nach unten links (etwa $-141^\circ$ gegen die x-Achse).

</lp-schritt>

<lp-schritt nr="5" titel="Potential (Teil c)" hinweis="Das Potential ist ein Skalar: einfach die Beiträge mit Vorzeichen addieren.">

$$\varphi = \frac{1}{4\pi\varepsilon_0}\left(\frac{Q_1}{r_1} + \frac{Q_2}{r_2}\right) = 8{,}988 \cdot 10^{9}\,\tfrac{\mathrm{Vm}}{\mathrm{As}} \cdot \frac{(4 - 2) \cdot 10^{-9}\,\mathrm{As}}{0{,}13\,\mathrm{m}} = 138{,}3\,\mathrm{V}$$

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="1571.645" toleranz="1" einheit="V/m" hinweis-falsch="Schau dir Schritt 3 an: erst die Komponenten addieren, dann den Betrag bilden.">Deine Antwort (a) für |<i>E</i>|</lp-eingabe>

<lp-eingabe richtig="7.8582" toleranz="1" einheit="µN" hinweis-falsch="Schau dir Schritt 4 an: Betrag der Kraft ist |q| mal E.">Deine Antwort (b) für <i>F</i></lp-eingabe>

<lp-eingabe richtig="138.27" toleranz="1" einheit="V" hinweis-falsch="Schau dir Schritt 5 an: Potentiale addieren, Vorzeichen der Ladungen mitnehmen.">Deine Antwort (c) für <i>φ</i></lp-eingabe>

</section>

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Der Abstand zwischen zwei Punktladungen wird verdoppelt. Was passiert mit dem Betrag der Coulomb-Kraft?</p>
<ol>
<li>Er halbiert sich.</li>
<li data-richtig>Er sinkt auf ein Viertel.</li>
<li>Er verdoppelt sich.</li>
<li>Er bleibt gleich.</li>
</ol>
<p data-erklaerung>Die Kraft ist proportional zu 1/r². Doppelter Abstand heißt 1/4 der Kraft.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>In welche Richtung zeigt das Feld einer negativen Punktladung?</p>
<ol>
<li>Von der Ladung weg.</li>
<li data-richtig>Zur Ladung hin.</li>
<li>Tangential um die Ladung herum.</li>
<li>Es hat keine Richtung.</li>
</ol>
<p data-erklaerung>Die Feldrichtung ist die Richtung der Kraft auf eine positive Probeladung. Die wird von einer negativen Ladung angezogen.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Die Felder zweier Ladungen in P haben die Beträge 3 V/m und 4 V/m und stehen senkrecht aufeinander. Wie groß ist das resultierende Feld?</p>
<ol>
<li>1 V/m</li>
<li>3,5 V/m</li>
<li data-richtig>5 V/m</li>
<li>7 V/m</li>
</ol>
<p data-erklaerung>Stehen die Felder senkrecht aufeinander, gilt Pythagoras: √(3² + 4²) = 5. Die Beträge addiert man nur, wenn die Felder in dieselbe Richtung zeigen.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Ein Plattenkondensator wird mit einer Flüssigkeit (ε_r = 3) gefüllt, die zur Hälfte der Plattenfläche zwischen den Platten steht (Längsschichtung). Um welchen Faktor wächst die Kapazität gegenüber Luft?</p>
<ol>
<li>1,5</li>
<li data-richtig>2</li>
<li>3</li>
<li>6</li>
</ol>
<p data-erklaerung>Die Kapazität ist C = C_L · (0,5 · 3 + 0,5 · 1) = 2 C_L. Beide Hälften liegen parallel, die Kapazitäten addieren sich.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Zwei Kondensatoren mit C₁ = 3 µF und C₂ = 6 µF liegen in Reihe. Wie groß ist die Gesamtkapazität?</p>
<ol>
<li>9 µF</li>
<li>4,5 µF</li>
<li data-richtig>2 µF</li>
<li>18 µF</li>
</ol>
<p data-erklaerung>1/C = 1/3 µF⁻¹ + 1/6 µF⁻¹ = 1/2 µF⁻¹, also C = 2 µF. In Reihe ist die Gesamtkapazität immer kleiner als die kleinste Einzelkapazität.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="6">
<p>Dieselben Kondensatoren (3 µF und 6 µF) liegen in Reihe an 18 V und sind anfangs ungeladen. Welche Spannung liegt an dem 3-µF-Kondensator?</p>
<ol>
<li>6 V</li>
<li>9 V</li>
<li data-richtig>12 V</li>
<li>18 V</li>
</ol>
<p data-erklaerung>Beide tragen dieselbe Ladung Q = 2 µF · 18 V = 36 µC. U₁ = Q / C₁ = 36 µC / 3 µF = 12 V. Der kleinere Kondensator bekommt die größere Spannung.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
