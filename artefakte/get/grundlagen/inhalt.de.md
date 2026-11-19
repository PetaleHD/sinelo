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

[[aufgaben]]

## Kurzfragen

Sechs Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
