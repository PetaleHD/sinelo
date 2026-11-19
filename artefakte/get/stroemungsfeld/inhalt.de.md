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

[[aufgaben]]

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
