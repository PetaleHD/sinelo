## Verstehen

Ein PT1-Glied ist ein Übertragungsglied mit Verzögerung erster Ordnung: Der Ausgang folgt dem Eingang, aber nicht sofort. Ein RC-Tiefpass, ein Thermometer im Wasserbad oder ein Messfilter verhalten sich so. Die Zeitkonstante $T$ sagt, wie träge das Glied ist, die Verstärkung $K$ legt fest, wo der Ausgang am Ende landet.

#### Beschreibung

Im Zeitbereich gehorcht das Glied der Differentialgleichung

$$T\,\dot y(t) + y(t) = K\,u(t)$$

und im Bildbereich hat es die Übertragungsfunktion

$$G(s) = \frac{K}{1 + Ts}$$

#### Sprungantwort

Springt der Eingang zum Zeitpunkt $t=0$ von 0 auf die Höhe $u_0$ und war der Ausgang vorher 0, dann gilt für $t \ge 0$

$$y(t) = K\,u_0\left(1 - e^{-t/T}\right)$$

Drei Eigenschaften helfen beim Skizzieren:

- **Endwert:** $y_\infty = K\,u_0$. Er hängt nur von $K$ und $u_0$ ab, nicht von $T$.
- **Anfangssteigung:** $\dot y(0) = K\,u_0 / T$. Die Tangente im Ursprung erreicht den Endwert genau bei $t = T$.
- **Nach einer Zeitkonstante** ist der Ausgang bei etwa 63 % des Endwerts, weil $1 - e^{-1} \approx 0{,}632$ gilt.

#### Merkwerte

<table class="daten">
<caption>Anteil des Endwerts nach ganzzahligen Vielfachen von T</caption>
<thead><tr><th scope="col">Zeit</th><th scope="col">Anteil des Endwerts</th></tr></thead>
<tbody>
<tr><td>1 T</td><td>63,2 %</td></tr>
<tr><td>2 T</td><td>86,5 %</td></tr>
<tr><td>3 T</td><td>95,0 %</td></tr>
<tr><td>4 T</td><td>98,2 %</td></tr>
<tr><td>5 T</td><td>99,3 %</td></tr>
</tbody>
</table>

Nach etwa $3T$ gilt ein PT1-Glied deshalb oft als „eingeschwungen“, nach $5T$ ist die Abweichung kleiner als ein Prozent. Probiere es im nächsten Reiter selbst aus.

## Ausprobieren

### Simulation

Ein Spannungssprung der Höhe 2 V liegt am Eingang. Verändere $K$ und $T$ und beobachte Kurve, Endwert und Tangente. Die Startwerte sind die der Aufgabe im Reiter „Üben“.

<div class="sim">
<div class="regler-zeile">
<lp-regler name="K" min="0.5" max="4" step="0.1" wert="2.5" nachkomma="1">Verstärkung <i>K</i></lp-regler>
<lp-regler name="T" min="0.2" max="2" step="0.1" wert="0.8" nachkomma="1" einheit="s">Zeitkonstante <i>T</i></lp-regler>
<button type="button" class="knopf sekundaer" data-sim-zuruecksetzen>Auf Aufgabenwerte</button>
</div>
<p class="messwerte" data-sim-werte></p>
<lp-plot class="sim-plot" x-label="t / s" y-label="y / V" beschriftung="Sprungantwort eines PT1-Glieds"></lp-plot>
<p class="legende" data-sim-legende></p>
</div>

#### Beobachte

- Verdopple $T$ bei gleichem $K$: Was passiert mit dem Endwert, was mit der Steigung am Anfang?
- Verdopple $K$ bei gleichem $T$: Wo liegt die Tangente jetzt, und wann trifft sie den Endwert?
- Bei welchem Zeitpunkt liegt der Ausgang immer bei etwa 63 % des Endwerts?

## Üben

[[aufgaben]]

## Kurzfragen

Fünf Fragen zum Wiederholen. Wähle eine Antwort und prüfe sie. Die Erklärung kommt erst danach.

[[kurzfragen]]
