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

[[aufgaben]]

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
