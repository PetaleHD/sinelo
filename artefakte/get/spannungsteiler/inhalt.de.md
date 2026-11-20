## Schaltung

<p>Warum R<sub>1</sub> und R<sub>3</sub> bei einer idealen Quelle keinen Einfluss auf U<sub>2</sub> haben und was sich mit realem Voltmeter (R<sub>M</sub>) oder realer Quelle (R<sub>i</sub>) ändert. Verändere die Werte und beobachte U<sub>2</sub>.</p>

### Schaltung

<div class="lab"><div class="fig"><svg class="sch" data-id="sv-sch" viewBox="0 0 560 400" role="img" aria-label="Schaltbild mit Quelle, Innenwiderstand, R1 bis R4 und Voltmeter"></svg><div data-id="sv-c"></div></div><div class="out"><h3>Messwerte</h3><div data-id="sv-t"></div><div data-id="sv-pill"></div><div data-id="sv-r"></div><div><h3>U<sub>2</sub> über R<sub>3</sub> (10 Ω … 100 kΩ, logarithmisch)</h3><svg class="spark" data-id="sv-spark" viewBox="0 0 320 130" preserveAspectRatio="none" role="img" aria-label="U2 in Abhängigkeit von R3"></svg><p class="note" data-id="sv-note"></p></div></div></div>

## Formeln

### Formeln

Ideale Quelle, ideales Voltmeter:

$$U_2 = U_q \cdot \frac{R_4}{R_2 + R_4}$$

Reales Voltmeter: $R_M$ liegt parallel zu $R_4$:

$$U_2 = U_q \cdot \frac{R_4 \parallel R_M}{R_2 + R_4 \parallel R_M}$$

Reale Quelle: die Klemmenspannung hängt von der Gesamtlast ab:

$$U_{10} = U_q - R_i I_q = U_q \cdot \frac{R_L}{R_i + R_L}$$

$$R_L = (R_1 \parallel R_3) \parallel (R_2 + R_4)$$

## Kurzfragen

### Kurzfragen

<p>Ein Kästchen pro Durchgang. Erst selbst beantworten, dann unten nachschlagen.</p>

1. Zwischen welchen Knoten liegen R₁, R₃ und R₄? Womit ist die rechte senkrechte Leitung identisch?
2. Welche Zweige liegen damit parallel zur Quelle?
3. Warum haben R₁ und R₃ bei idealer Quelle keinen Einfluss auf U₂?
4. Wie lautet U₂ für ideale Quelle und ideales Voltmeter?
5. Was ist der Unterschied zwischen Potential und Spannung?
6. Wie wird ein Voltmeter geschaltet, und welchen Innenwiderstand hat es im Idealfall? Wie ist es beim Amperemeter?
7. Was zeigt ein Voltmeter mit R_M → 0 an, das parallel zu R₄ hängt?
8. Wie lautet U₂ mit endlichem R_M? Ist der Messwert größer oder kleiner als ideal?
9. Wann ist der Belastungsfehler durch das Voltmeter vernachlässigbar?
10. Warum spielen R₁ und R₃ bei einer Quelle mit Innenwiderstand R_i doch eine Rolle?
11. Was passiert mit U₂, wenn du bei R_i > 0 den Widerstand R₃ verkleinerst?
12. Welche Annahmen stecken also in der einfachen Musterlösung?

<details class="steps"><summary>Antworten</summary><ol class="ans">
    <li>Die rechte Leitung ist direkt mit Klemme 0 verbunden, sie ist also Knoten 0. R₁ und R₃ liegen beide zwischen Knoten 1 und 0, R₄ zwischen 2 und 0, R₂ zwischen 1 und 2.</li>
    <li>Drei Zweige: R₁, R₃ und die Reihenschaltung R₂ + R₄. Alle drei hängen an den Klemmen 1–0.</li>
    <li>Die ideale Spannungsquelle prägt U₁₀ = U_q ein, unabhängig vom Strom. Ein zusätzlicher Parallelzweig zieht zwar mehr Strom, ändert aber nicht die Spannung, die am Zweig R₂–R₄ anliegt.</li>
    <li>U₂ = U_q · R₄ / (R₂ + R₄), unbelasteter Spannungsteiler. Gleiche Zählpfeilrichtung von U_q und U₂ (jeweils nach Knoten 0), also positives Vorzeichen.</li>
    <li>Ein Potential gehört zu einem Knoten (bezogen auf einen Bezugsknoten). Eine Spannung ist die Differenz zweier Potentiale, z. B. U₁₀ = φ₁ − φ₀. Über einem Zweig fällt eine Spannung ab, kein Potential.</li>
    <li>Voltmeter: parallel zum Messobjekt, ideal R_M → ∞, damit kein Strom abgezweigt wird. Amperemeter: in Reihe, ideal R_M → 0, damit keine Spannung abfällt.</li>
    <li>Es schließt R₄ kurz. Knoten 2 liegt dann auf Potential 0, also U₂ = 0. Die Messung zerstört genau die Größe, die gemessen werden soll.</li>
    <li>R_M liegt parallel zu R₄: U₂ = U_q · (R₄ ∥ R_M) / (R₂ + R₄ ∥ R_M). Da R₄ ∥ R_M &lt; R₄, ist der Messwert kleiner als ideal.</li>
    <li>Wenn R_M groß gegen den Innenwiderstand ist, den das Voltmeter an den Klemmen 2–0 sieht. Bei idealer Quelle ist das R₂ ∥ R₄ =: R₂₀. Der Fehler ist genau −R₂₀/(R₂₀ + R_M). Faustregel: Bei R_M = 99·R₂₀ beträgt er genau 1 %, bei R_M = 100·R₂₀ liegt er knapp darunter (0,99 %).</li>
    <li>Die Klemmenspannung ist dann U₁₀ = U_q − R_i · I_q. Der Strom I_q hängt von der Gesamtlast ab, also auch von R₁ ∥ R₃. Damit hängt U₁₀ und folglich U₂ = U₁₀ · R₄/(R₂ + R₄) von R₁ und R₃ ab.</li>
    <li>Die Gesamtlast sinkt, I_q steigt, der Spannungsabfall an R_i wächst, U₁₀ sinkt und damit auch U₂. Bei R_i = 0 bleibt U₂ dagegen konstant (flache Kurve im Diagramm).</li>
    <li>Ideale Spannungsquelle (R_i = 0) und ideales, rückwirkungsfreies Voltmeter (R_M → ∞). Nur unter beiden Annahmen ist U₂ = U_q · R₄/(R₂ + R₄) exakt.</li>
  </ol></details>
