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

[[aufgaben]]

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
