## Verstehen

Im stationären Strömungsfeld fließt ein zeitlich konstanter Strom durch ausgedehnte Leiter. Statt eines einzelnen Stroms $I$ betrachtet man, wie sich der Strom im Material verteilt. Daraus folgt der Widerstand eines Körpers aus seiner Form und seinem Material.

#### Stromdichte, Feldstärke, Leitfähigkeit

Die Stromdichte $\vec J$ gibt an, wie viel Strom pro Fläche fließt. Durch eine Fläche $A$ geht der Strom $I = \int \vec J \cdot d\vec A$. Im Material hängt sie mit der Feldstärke über die Leitfähigkeit $\kappa$ zusammen:

$$\vec J = \kappa\,\vec E, \qquad \rho = \frac{1}{\kappa}$$

Die Spannung zwischen zwei Punkten ist $U_{12} = \int_1^2 \vec E \cdot d\vec s$, und der Widerstand ist $R = U/I$.

#### Widerstand eines homogenen Leiters

Bei konstantem Querschnitt $A$ und gleichmäßiger Stromdichte gilt $J = I/A$, $E = J/\kappa$ und

$$R = \frac{l}{\kappa A} = \frac{\rho\,l}{A}$$

Praktisch rechnet man oft mit $\kappa$ in $\mathrm{m/(\Omega\,mm^2)}$, $A$ in $\mathrm{mm^2}$ und $l$ in m. Dann kommt $R$ direkt in $\Omega$ heraus. Kupfer hat etwa $56\,\mathrm{m/(\Omega\,mm^2)}$, Aluminium etwa $36$.

#### Schichten: Reihe und parallel

- **Strom senkrecht durch eine Grenzfläche** (Schichten hintereinander): Die Normalkomponente von $\vec J$ ist stetig, also $J_1 = J_2$. $\vec E$ springt im Verhältnis $E_2 / E_1 = \kappa_1 / \kappa_2$. Die Widerstände liegen in **Reihe**, $R = R_1 + R_2$.
- **Strom entlang der Grenzfläche** (Schichten nebeneinander, etwa Kern und Mantel eines Drahts): Beide haben dieselbe Spannung. Die Widerstände liegen **parallel**, die Leitwerte addieren sich.

Die Leistungsdichte ist $p = \vec J \cdot \vec E = J^2/\kappa$. Bei gleicher Stromdichte wird der schlechter leitende Bereich wärmer.

#### Temperaturabhängigkeit

In einem begrenzten Bereich um 20 °C gilt die lineare Näherung

$$R(\vartheta) = R_{20}\,\bigl[1 + \alpha\,(\vartheta - 20\,^\circ\mathrm{C})\bigr]$$

mit dem Temperaturkoeffizienten $\alpha$ (Kupfer etwa $3{,}9 \cdot 10^{-3}\,\mathrm{K^{-1}}$). Ein Wicklungswiderstand verrät so die Temperatur der Wicklung, ohne dass man sie berühren muss.

#### Inhomogener Leiter

Ändert sich das Material entlang des Stroms, zerlegt man den Leiter in dünne Scheiben der Dicke $dx$, die in Reihe liegen:

$$R = \int_0^l \frac{\rho(x)}{A}\,dx$$

Bei konstantem Querschnitt ist $J$ überall gleich, nur $E(x) = \rho(x)\,J$ ändert sich.

#### Halbkugelerder

Ein Halbkugelerder im homogenen Boden gibt den Strom $I$ radial ab. Die Stromdichte verteilt sich auf Halbkugelschalen der Fläche $2\pi r^2$ (nach oben ist Luft ohne Leitfähigkeit, deshalb nicht $4\pi r^2$):

$$J = \frac{I}{2\pi r^2}, \qquad E = \frac{I}{2\pi\kappa r^2}, \qquad \varphi(r) = \frac{I}{2\pi\kappa r}$$

Eine Person mit den Füßen bei $c - s/2$ und $c + s/2$ vom Erder steht an der Schrittspannung

$$U_s = \frac{I}{2\pi\kappa}\left(\frac{1}{c - s/2} - \frac{1}{c + s/2}\right)$$

Beispiel: $I = 500\,\mathrm{A}$, $\kappa = 0{,}01\,\mathrm{S/m}$ (feuchter Boden), $c = 5\,\mathrm{m}$, $s = 0{,}7\,\mathrm{m}$ ergibt $U_s \approx 224\,\mathrm{V}$. Weiter weg vom Erder oder mit zusammengestellten Füßen wird sie kleiner.

## Ausprobieren

### Zwei Schichten hintereinander

Ein Quader von 10 cm Länge hat zwei Bereiche mit den Leitfähigkeiten $\kappa_1$ und $\kappa_2$. Der Strom fließt längs durch beide. Das Diagramm zeigt die Feldstärke entlang des Leiters, bezogen auf $E_1$.

<div class="sim" data-sim="schichten">
<div class="regler-zeile">
<lp-regler name="q" min="0.2" max="5" step="0.1" wert="0.5" nachkomma="1">Verhältnis <i>κ</i><sub>2</sub> / <i>κ</i><sub>1</sub></lp-regler>
<lp-regler name="l1" min="1" max="9" step="0.5" wert="5" nachkomma="1" einheit="cm">Länge Bereich 1 <i>l</i><sub>1</sub></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="x / cm" y-label="E / E_1" beschriftung="Feldstärke entlang des zweiteiligen Leiters"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Was bleibt an der Grenzfläche gleich, was springt?
- In welchem Bereich fällt die größere Spannung ab, und wo wird mehr Leistung umgesetzt?

### Widerstand und Temperatur

Zwei Leitungen aus Kupfer und aus Aluminium, jeweils 100 m lang mit 1 mm² Querschnitt, werden erwärmt. Beide haben bei 20 °C einen anderen Widerstand und ändern ihn unterschiedlich stark.

<div class="sim" data-sim="temperatur">
<div class="regler-zeile">
<lp-regler name="theta" min="0" max="150" step="5" wert="60" nachkomma="0" einheit="°C">Temperatur <i>ϑ</i></lp-regler>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="ϑ / °C" y-label="R / Ω" beschriftung="Widerstand von Kupfer und Aluminium über der Temperatur"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Welcher Widerstand wächst absolut stärker, welcher relativ?
- Bei welcher Temperatur wäre der Kupferwiderstand rechnerisch doppelt so groß wie bei 20 °C? Das liegt außerhalb des Diagramms, rechne es mit der Formel nach.

## Üben

<section class="aufgabe">

### Aufgabe

Die Wicklung eines Motors besteht aus Kupferdraht mit dem Querschnitt $A = 0{,}5\,\mathrm{mm^2}$. Für Kupfer gelten $\kappa = 56\,\mathrm{m/(\Omega\,mm^2)}$ und $\alpha = 3{,}9 \cdot 10^{-3}\,\mathrm{K^{-1}}$. Kalt (20 °C) misst man $R_{20} = 2{,}40\,\Omega$, im Betrieb $R = 2{,}88\,\Omega$. Die Wicklung liegt an einer Gleichspannung von 12 V. Bestimme

- **(a)** die Temperatur $\vartheta$ der Wicklung im Betrieb,
- **(b)** die Drahtlänge $l$ der Wicklung,
- **(c)** die Leistung $P$ im Betrieb. Um wie viel Prozent ist sie kleiner als im kalten Zustand?

</section>

<section class="loesung">

### Lösung Schritt für Schritt

<lp-schritt nr="1" titel="Temperaturgleichung umstellen" offen>

$$R = R_{20}\,\bigl[1 + \alpha(\vartheta - 20\,^\circ\mathrm{C})\bigr] \;\Rightarrow\; \vartheta = 20\,^\circ\mathrm{C} + \frac{R/R_{20} - 1}{\alpha}$$

Das Verhältnis $R / R_{20} = 2{,}88 / 2{,}40 = 1{,}20$ ist schon der ganze Zahlenkern.

</lp-schritt>

<lp-schritt nr="2" titel="Temperatur (Teil a)" hinweis="Setze R/R_20 = 1,2 und α ein.">

$$\vartheta = 20\,^\circ\mathrm{C} + \frac{0{,}20}{3{,}9 \cdot 10^{-3}\,\mathrm{K^{-1}}} = 20\,^\circ\mathrm{C} + 51{,}28\,\mathrm{K} = 71{,}28\,^\circ\mathrm{C}$$

Der Draht ist also etwa 51 K wärmer als im kalten Zustand.

</lp-schritt>

<lp-schritt nr="3" titel="Drahtlänge (Teil b)" hinweis="Der Widerstand bei 20 °C gehört zu κ = 56. Welche Formel verbindet R, l, κ und A?">

$$l = R_{20}\,\kappa\,A = 2{,}40\,\Omega \cdot 56\,\frac{\mathrm{m}}{\Omega\,\mathrm{mm}^2} \cdot 0{,}5\,\mathrm{mm}^2 = 67{,}2\,\mathrm{m}$$

Mit den Einheiten m/(Ω mm²) und mm² kommt direkt eine Länge in m heraus.

</lp-schritt>

<lp-schritt nr="4" titel="Leistung (Teil c)" hinweis="Bei fester Spannung gilt P = U² / R.">

$$P_\text{heiß} = \frac{U^2}{R} = \frac{(12\,\mathrm{V})^2}{2{,}88\,\Omega} = 50\,\mathrm{W},\qquad P_\text{kalt} = \frac{(12\,\mathrm{V})^2}{2{,}40\,\Omega} = 60\,\mathrm{W}$$

Die Leistung sinkt um $(60 - 50)/60 = 16{,}7\,\%$, weil der Widerstand mit der Temperatur steigt und die Spannung gleich bleibt.

</lp-schritt>

</section>

<section class="antwortfeld">

<lp-eingabe richtig="71.282" toleranz="1" einheit="°C" hinweis-falsch="Schau dir Schritt 2 an: erst R/R_20 − 1, dann durch α teilen, dann 20 °C addieren.">Deine Antwort (a) für <i>ϑ</i></lp-eingabe>

<lp-eingabe richtig="67.2" toleranz="1" einheit="m" hinweis-falsch="Schau dir Schritt 3 an: l = R_20 · κ · A.">Deine Antwort (b) für <i>l</i></lp-eingabe>

<lp-eingabe richtig="50" toleranz="1" einheit="W" hinweis-falsch="Schau dir Schritt 4 an: Spannung zum Quadrat durch den heißen Widerstand.">Deine Antwort (c) für <i>P</i></lp-eingabe>

</section>

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

<div class="kurzfragen" data-kurzfragen>

<lp-kurzfrage nr="1">
<p>Der Strom fließt senkrecht durch die Grenzfläche zweier Materialien mit unterschiedlicher Leitfähigkeit. Welche Größe bleibt dabei gleich?</p>
<ol>
<li>Die Feldstärke E.</li>
<li data-richtig>Die Stromdichte J.</li>
<li>Die Leitfähigkeit κ.</li>
<li>Die Leistungsdichte p.</li>
</ol>
<p data-erklaerung>Der Strom kann sich an der Grenzfläche nicht stauen, also ist die Normalkomponente von J stetig. E springt dagegen im Verhältnis der Leitfähigkeiten.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="2">
<p>Ein Draht wird doppelt so lang und hat den doppelten Durchmesser. Wie ändert sich sein Widerstand?</p>
<ol>
<li>Er verdoppelt sich.</li>
<li>Er bleibt gleich.</li>
<li data-richtig>Er halbiert sich.</li>
<li>Er sinkt auf ein Achtel.</li>
</ol>
<p data-erklaerung>R = l / (κ A). Die Länge verdoppelt (Faktor 2), die Fläche wächst mit dem Quadrat des Durchmessers (Faktor 4). Zusammen 2 / 4 = 1/2.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="3">
<p>Ein Kupferleiter hat bei 20 °C den Widerstand 10 Ω (α = 3,9 · 10⁻³ pro K). Wie groß ist sein Widerstand bei 70 °C?</p>
<ol>
<li>10,0 Ω</li>
<li>11,0 Ω</li>
<li data-richtig>11,95 Ω</li>
<li>13,9 Ω</li>
</ol>
<p data-erklaerung>R = 10 Ω · (1 + 3,9 · 10⁻³ · 50) = 10 Ω · 1,195 = 11,95 Ω.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="4">
<p>Zwei Bereiche liegen hintereinander im Strompfad, κ₂ = 4 κ₁. Wie verhalten sich die Feldstärken?</p>
<ol>
<li>E₂ = 4 E₁</li>
<li data-richtig>E₂ = E₁ / 4</li>
<li>E₂ = E₁</li>
<li>E₂ = E₁ / 2</li>
</ol>
<p data-erklaerung>J ist gleich, E = J / κ. Der besser leitende Bereich braucht für dieselbe Stromdichte nur ein Viertel der Feldstärke.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="5">
<p>Ein Strom fließt durch zwei hintereinanderliegende Bereiche mit gleichem Querschnitt. In welchem wird mehr Wärme erzeugt?</p>
<ol>
<li>Im Bereich mit der größeren Leitfähigkeit.</li>
<li data-richtig>Im Bereich mit der kleineren Leitfähigkeit.</li>
<li>In beiden gleich viel.</li>
<li>Das hängt nur von der Spannung ab.</li>
</ol>
<p data-erklaerung>Die Leistungsdichte ist p = J² / κ. Bei gleichem J ist sie dort größer, wo κ klein ist.</p>
</lp-kurzfrage>

<lp-kurzfrage nr="6">
<p>Beim Halbkugelerder wird der Abstand r vom Erder verdoppelt. Was passiert mit der Feldstärke im Boden?</p>
<ol>
<li>Sie halbiert sich.</li>
<li data-richtig>Sie sinkt auf ein Viertel.</li>
<li>Sie bleibt gleich.</li>
<li>Sie verdoppelt sich.</li>
</ol>
<p data-erklaerung>E = I / (2π κ r²) fällt mit 1/r². Deshalb ist der Potentialtrichter nahe am Erder steil und die Schrittspannung dort groß.</p>
</lp-kurzfrage>

<p class="ergebnis" data-kurzfragen-ergebnis aria-live="polite"></p>

</div>
