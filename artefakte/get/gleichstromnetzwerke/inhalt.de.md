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

[[aufgaben]]

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
