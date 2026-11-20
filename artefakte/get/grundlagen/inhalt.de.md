## Wegweiser zu den Übungsseiten

<p>Der Einstieg vor den Kapitel-Seiten. Hier stehen Schaltzeichen, Zählpfeile, die realen Quellen mit ihrem Innenwiderstand, Teiler, Messschaltungen und die wichtigsten Formeln. Am Ende kannst du dich mit Kurzfragen prüfen. Alles mit Reglern lässt sich ausprobieren.</p>

### Wegweiser zu den Übungsseiten

<p>Diese Grundlagen brauchst du dort an diesen Stellen.</p>

<div class="links">
    <a href="/de/get/gleichstromnetzwerke/"><b>Kapitel 1 – Gleichstromnetzwerke</b><span>braucht: reale Quellen, Teiler, Messschaltungen (1.3), Ersatzquelle (1.6, 1.7), Quellenumwandlung (1.8)</span></a>
    <a href="/de/get/elektrostatik/"><b>Kapitel 2 – Elektrostatik</b><span>braucht: Kondensator, C in Reihe/parallel, Feld-Formeln</span></a>
    <a href="/de/get/stroemungsfeld/"><b>Kapitel 3 – Strömungsfeld</b><span>braucht: R = l/(κA), Reihe/parallel, Temperaturkoeffizient</span></a>
  </div>

## Schaltzeichen

### Schaltzeichen und Bauelemente (DIN EN 60617)

<p>Die Zeichen wie in den Übungsblättern. Achte bei Quellen auf den Strich im Kreis: Er verläuft bei der Spannungsquelle in Leitungsrichtung und bei der Stromquelle quer zur Leitung.</p>

<div class="sym" data-id="sym-g"></div>

<div class="when"><h3>Merksatz für Gleichstrom (eingeschwungener Zustand)</h3>
    <ul><li>Kondensator: Es fließt kein Gleichstrom mehr, er wirkt also wie ein <b>Leerlauf</b>. Er speichert Energie im elektrischen Feld, $ W = \tfrac12 CU^2 $.</li>
    <li>Spule: An ihr fällt keine Gleichspannung ab, sie wirkt also wie ein <b>Kurzschluss</b>. Sie speichert Energie im Magnetfeld, $ W = \tfrac12 LI^2 $.</li>
    <li>Analogie: Der Kondensator ist wie eine Feder, die sich aufzieht, bis kein Strom mehr fließt. Die Spule ist wie ein träges Schwungrad, das jede Stromänderung bremst.</li></ul></div>

## Zählpfeile

### Zählpfeilsysteme: Wer gibt Leistung ab?

<p>Pfeile sind Vereinbarungen und keine Messwerte. Dreh den Strompfeil um und sieh, wie sich die Deutung von P = U·I ändert.</p>

<div class="chips"><span class="chip">Verbraucherzählpfeilsystem (VZS)</span><span class="chip">Erzeugerzählpfeilsystem (EZS)</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="zpf-sch" viewBox="0 0 440 200" role="img" aria-label="Zweipol mit Zählpfeilen"></svg><div data-id="zpf-c"></div></div>
    <div class="out"><div data-id="zpf-t"></div><div data-id="zpf-r"></div></div>
  </div>

<div class="when"><h3>So entscheidest du</h3>
    <ul><li><b>VZS</b>: U- und I-Pfeil zeigen am Bauteil in <b>dieselbe</b> Richtung. P = U·I &gt; 0 heißt, das Bauteil nimmt Leistung auf. Das ist die übliche Wahl für Widerstände (dann gilt U = R·I ohne Minus).</li>
    <li><b>EZS</b>: Die Pfeile zeigen <b>entgegengesetzt</b>. P = U·I &gt; 0 heißt, das Bauteil gibt Leistung ab. Das ist die übliche Wahl für Quellen.</li>
    <li>Ein negatives Ergebnis ist kein Fehler. Es bedeutet nur, dass die echte Richtung dem Pfeil entgegen läuft (siehe Übung 1.2).</li></ul></div>

## Ideale Quellen

### Ideale Quellen: was sie festlegen und was verboten ist

<div class="lab">
    <div class="fig"><svg class="sch" data-id="ideal-sch" viewBox="0 0 440 170" role="img" aria-label="Ideale Spannungs- und Stromquelle mit Kennlinien"></svg></div>
    <div class="out"><table class="rd">
      <tr><th></th><th>ideale Spannungsquelle</th><th>ideale Stromquelle</th></tr>
      <tr><td>legt fest</td><td>U = U_q, egal welcher Strom</td><td>I = I_q, egal welche Spannung</td></tr>
      <tr><td>Strom bzw. Spannung</td><td>bestimmt die Last</td><td>bestimmt die Last</td></tr>
      <tr><td>Innenwiderstand</td><td>0</td><td>∞</td></tr>
      <tr><td>abschalten (Überlagerung, R_i)</td><td>durch Kurzschluss ersetzen</td><td>durch Leerlauf ersetzen</td></tr>
      <tr><td>verboten</td><td>kurzschließen; zwei verschiedene parallel</td><td>offen lassen; zwei verschiedene in Reihe</td></tr>
      <tr><td>wirkungslos für den Rest</td><td>Elemente <b>parallel</b> dazu</td><td>Elemente <b>in Reihe</b> dazu</td></tr></table></div>
  </div>

<div class="when"><h3>Wann brauchst du das?</h3>
    <ul><li>Die letzte Zeile ist der Trick aus 1.1, 1.5 und 1.6: Ein Widerstand parallel zu einer idealen Spannungsquelle oder in Reihe mit einer idealen Stromquelle ändert nichts an den übrigen Spannungen und Strömen. Er ändert nur die Leistung der Quelle.</li></ul></div>

## Reale Quellen

### Reale Quellen: Warum R_i einmal in Reihe und einmal parallel liegt

<p>Jede echte Quelle verliert intern etwas. Bei der Spannungsquelle sinkt die Klemmenspannung, je mehr Strom fließt. Das modelliert R_i <b>in Reihe</b>, weil der gesamte Laststrom durch ihn fließen muss. Bei der Stromquelle fließt ein Teil des Stroms intern ab, je höher die Spannung ist. Das modelliert R_i <b>parallel</b>, weil er an derselben Spannung wie die Last liegt. Schalte zwischen beiden Modellen um: Bei U_q = I_q·R_i sind die Kennlinien identisch.</p>

<div class="chips"><span class="chip">Klemmenspannung</span><span class="chip">Leerlauf / Kurzschluss</span><span class="chip">Quellenumwandlung</span><span class="chip">Leistungsanpassung</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="real-sch" viewBox="0 0 460 230" role="img" aria-label="Reale Quelle mit Last"></svg><div data-id="real-c"></div>
      <div class="chips"><button type="button" class="knopf sekundaer" data-id="real-ll">Leerlauf (R_L → ∞)</button><button type="button" class="knopf sekundaer" data-id="real-ks">Kurzschluss (R_L → 0)</button><button type="button" class="knopf sekundaer" data-id="real-an">Anpassung (R_L = R_i)</button></div></div>
    <div class="out"><div data-id="real-t"></div><div><p class="ptitle">Quellenkennlinie U(I), Lastgerade und Arbeitspunkt</p><svg class="plot" data-id="real-p"></svg></div><div data-id="real-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Gute Spannungsquelle (Batterie, Netzteil): R_i ≪ R_L, die Spannung bleibt fast konstant. Gute Stromquelle: R_i ≫ R_L, der Strom bleibt fast konstant.</li>
    <li>Leerlauf: $ U_{LL} = U_q $ bzw. $ I_q R_i $. Kurzschluss: $ I_K = U_q/R_i $ bzw. $ I_q $. Immer gilt $ R_i = U_{LL}/I_K $.</li>
    <li>Die Umwandlung ist nur <b>nach außen</b> gleichwertig. Die innere Verlustleistung im R_i unterscheidet sich zwischen beiden Modellen. Schau dir die Zeile „Verlust in R_i“ an.</li></ul></div>

## Teiler

### Spannungsteiler und Stromteiler

<p>Der belastete Spannungsteiler ist der häufigste Fehler: Sobald R_L angeschlossen ist, liegt R_L parallel zu R₂.</p>

<div class="chips"><span class="chip">Reihe → Spannung teilt sich</span><span class="chip">Parallel → Strom teilt sich</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="tl-sch" viewBox="0 0 460 220" role="img" aria-label="Spannungs- und Stromteiler"></svg><div data-id="tl-c"></div></div>
    <div class="out"><div data-id="tl-t"></div><div><p class="ptitle">U₂ über R_L (gestrichelt: unbelastet)</p><svg class="plot" data-id="tl-p"></svg></div><div data-id="tl-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Spannungsteiler $ U_2 = U\,\dfrac{R_2}{R_1+R_2} $: nur wenn durch R₁ und R₂ <b>derselbe</b> Strom fließt, also unbelastet oder R_L ≫ R₂. Faustregel R_L ≥ 10·R₂: Der Fehler ist genau −(R₁∥R₂)/(R_L + R₁∥R₂). Bei R_L = 10·R₂ sind das knapp 5 % für R₁ = R₂, aber bis etwa 9 % für R₁ ≫ R₂. Der Fehler hängt also auch von R₁ ab.</li>
    <li>Stromteiler $ I_2 = I\,\dfrac{R_1}{R_1+R_2} $: Im Zähler steht der <b>andere</b> Widerstand. Der kleinere Widerstand bekommt den größeren Strom. Mit Leitwerten gilt $ I_2 = I\,G_2/(G_1+G_2) $.</li></ul></div>

## Messschaltungen

### Messschaltungen: Wo das Messgerät hingehört und welcher Widerstand wohin

<p>Ein Voltmeter misst die Spannung <b>zwischen zwei Punkten</b>, also parallel. Ein Amperemeter misst den Strom <b>durch eine Leitung</b>, also in Reihe. Daraus folgt, welcher Innenwiderstand ideal ist und wohin die Zusatzwiderstände für die Bereichserweiterung kommen.</p>

<div class="chips"><span class="chip">R_V → ∞</span><span class="chip">R_A → 0</span><span class="chip">Vorwiderstand</span><span class="chip">Shunt</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="ms-sch" viewBox="0 0 460 230" role="img" aria-label="Messschaltung"></svg><div data-id="ms-c"></div></div>
    <div class="out"><div data-id="ms-t"></div><div data-id="ms-r"></div><p class="note" data-id="ms-n"></p></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li><b>Voltmeter</b> parallel: Es zweigt den Strom U/R_V ab. Ideal ist R_V → ∞. Der Fehler ist klein, solange R_V ≫ der Innenwiderstand, den das Voltmeter an seinen Klemmen sieht.</li>
    <li><b>Amperemeter</b> in Reihe: An ihm fällt I·R_A ab. Ideal ist R_A → 0. Der Fehler ist klein, solange R_A ≪ der Widerstand des Kreises.</li>
    <li><b>Vorwiderstand</b> (Voltmeter-Bereich vergrößern): in <b>Reihe</b> zum Messwerk, damit sich die Spannung aufteilt: $ R_\text{vor} = R_i\,(U_\text{max}/U_\text{M} - 1) $.</li>
    <li><b>Shunt</b> (Amperemeter-Bereich vergrößern): <b>parallel</b> zum Messwerk, damit sich der Strom aufteilt: $ R_\text{sh} = R_i\,\dfrac{I_\text{M}}{I_\text{max} - I_\text{M}} $.</li>
    <li>Strom- oder spannungsrichtige Messung von R: siehe Übung 1.3 auf der Kapitel-1-Seite.</li></ul></div>

## Ersatzquelle

### Kochrezept: Ersatzspannungs- und Ersatzstromquelle

<ol class="recipe">
    <li>Klemmen A–B festlegen und die Last abtrennen.</li>
    <li><b>R_i</b>: alle idealen Spannungsquellen kurzschließen, alle idealen Stromquellen öffnen, dann den Widerstand zwischen A und B bestimmen.</li>
    <li><b>U_LL</b>: Leerlaufspannung an A–B, z. B. mit Teiler, Überlagerung oder Knotenpotential.</li>
    <li>Alternativ <b>I_K</b>: A–B kurzschließen und den Strom bestimmen. Kontrolle: $ R_i = U_{LL}/I_K $.</li>
    <li>Ersatzspannungsquelle: U_LL in Reihe mit R_i. Ersatzstromquelle: I_K parallel zu R_i.</li>
    <li>Last wieder anschließen: $ U_L = U_{LL}\,R_L/(R_i+R_L) $. Maximale Leistung bei $ R_L = R_i $: $ P_\text{max} = U_{LL}^2/(4R_i) $.</li>
  </ol>

## Formeln

### Formeln kompakt

<p>Abgleich mit deiner zugelassenen Formelsammlung lohnt sich. Die Bezeichnungen hier folgen den Übungsblättern.</p>

<div class="scroll"><table class="ftab">
    <tr><th>Thema</th><th>Formel</th><th>Gilt wenn / Hinweis</th></tr>
    <tr><td>Ohmsches Gesetz</td><td>$ U = R\,I,\; G = 1/R $</td><td>VZS am Widerstand</td></tr>
    <tr><td>Leistung</td><td>$ P = UI = I^2R = U^2/R $</td><td>Vorzeichen nach Zählpfeilsystem deuten</td></tr>
    <tr><td>Knotenregel</td><td>$ \sum I_\text{zu} = \sum I_\text{ab} $</td><td>k − 1 unabhängige Gleichungen</td></tr>
    <tr><td>Maschenregel</td><td>$ \sum U = 0 $ im Umlauf</td><td>z − (k − 1) unabhängige Maschen</td></tr>
    <tr><td>R in Reihe / parallel</td><td>$ R = R_1 + R_2,\quad R_1\parallel R_2 = \dfrac{R_1R_2}{R_1+R_2} $</td><td>Reihe: gleicher Strom; parallel: gleiche Spannung</td></tr>
    <tr><td>C in Reihe / parallel</td><td>$ \dfrac1C = \dfrac1{C_1}+\dfrac1{C_2},\quad C = C_1 + C_2 $</td><td>umgekehrt wie bei R</td></tr>
    <tr><td>L in Reihe / parallel</td><td>$ L = L_1 + L_2,\quad \dfrac1L = \dfrac1{L_1}+\dfrac1{L_2} $</td><td>ohne Kopplung, wie bei R</td></tr>
    <tr><td>Spannungsteiler</td><td>$ U_2 = U\,\dfrac{R_2}{R_1+R_2} $</td><td>unbelastet</td></tr>
    <tr><td>Stromteiler</td><td>$ I_2 = I\,\dfrac{R_1}{R_1+R_2} $</td><td>der andere Widerstand im Zähler</td></tr>
    <tr><td>Quellenumwandlung</td><td>$ U_q = I_qR_i $</td><td>R_i bleibt gleich: in Reihe ↔ parallel</td></tr>
    <tr><td>Anpassung</td><td>$ R_L = R_i,\; P_\text{max} = \dfrac{U_{LL}^2}{4R_i},\; \eta = 50\,\% $</td><td>R_i fest, R_L variabel</td></tr>
    <tr><td>Coulomb / Feldstärke</td><td>$ F = \dfrac{Q_1Q_2}{4\pi\varepsilon r^2},\quad \vec E = \dfrac{\vec F}{Q} $</td><td>Punktladungen, $ 1/(4\pi\varepsilon_0) \approx 9\cdot10^9\,\tfrac{\text{Vm}}{\text{As}} $</td></tr>
    <tr><td>Flussdichte, Spannung</td><td>$ \vec D = \varepsilon\vec E,\quad U_{12} = \int_1^2 \vec E\cdot d\vec s $</td><td>$ \varepsilon = \varepsilon_0\varepsilon_r $</td></tr>
    <tr><td>Plattenkondensator</td><td>$ C = \varepsilon\dfrac{A}{d},\quad Q = CU,\quad W = \tfrac12CU^2 $</td><td>Randfelder vernachlässigt</td></tr>
    <tr><td>Geschichtetes Dielektrikum</td><td>längs: E gleich, C parallel; quer: D gleich, C in Reihe</td><td>bezogen auf die Richtung von E</td></tr>
    <tr><td>Strömungsfeld</td><td>$ \vec J = \kappa\vec E,\quad I = \int\vec J\cdot d\vec A $</td><td>$ \rho = 1/\kappa $</td></tr>
    <tr><td>Leiterwiderstand</td><td>$ R = \dfrac{l}{\kappa A} = \dfrac{\rho l}{A} $</td><td>homogener Leiter, konstanter Querschnitt</td></tr>
    <tr><td>Temperatur</td><td>$ R(\vartheta) = R_{20}\,[1 + \alpha(\vartheta - 20\,°\text{C})] $</td><td>lineare Näherung</td></tr>
  </table></div>

## Kurzfragen

### Kurzfragen

<p>Ein Kästchen pro Durchgang. Die Antworten stehen nummeriert ganz unten.</p>

1. Wie unterscheidet man im Schaltbild eine Spannungsquelle von einer Stromquelle?
2. Warum liegt der Innenwiderstand einer realen Spannungsquelle in Reihe?
3. Warum liegt der Innenwiderstand einer realen Stromquelle parallel?
4. Wie wandelt man eine reale Stromquelle in eine reale Spannungsquelle um?
5. Was ersetzt man beim Bestimmen von R_i für ideale Spannungs- und ideale Stromquellen?
6. Welche Elemente haben keinen Einfluss auf das restliche Netz?
7. Wie wird ein Voltmeter angeschlossen und welchen Innenwiderstand hat es idealerweise?
8. Wie wird ein Amperemeter angeschlossen und welchen Innenwiderstand hat es idealerweise?
9. Wohin kommt der Vorwiderstand bei der Bereichserweiterung eines Voltmeters, und wie groß ist er?
10. Wohin kommt der Shunt bei der Bereichserweiterung eines Amperemeters, und wie groß ist er?
11. Wann gilt die einfache Spannungsteilerformel nicht mehr?
12. Was steht beim Stromteiler im Zähler?
13. Wie verhalten sich Kondensator und Spule bei Gleichstrom im eingeschwungenen Zustand?
14. Was bedeutet P = U·I < 0 im Erzeugerzählpfeilsystem?
15. Bei welchem Lastwiderstand gibt eine reale Quelle die maximale Leistung ab, und wie groß ist der Wirkungsgrad dann?
16. Wann ist die strom- und wann die spannungsrichtige Messung besser?
17. Wie addiert man C in Reihe und parallel?
18. Was gilt an einer Grenzfläche, die parallel zu E liegt (Längsschichtung)?

<details class="steps"><summary>Antworten</summary><ol class="ans">
    <li>Spannungsquelle: Strich im Kreis in Leitungsrichtung. Stromquelle: Strich quer zur Leitung. (Wie in den Übungsblättern, DIN EN 60617.)</li>
    <li>Weil die Klemmenspannung mit dem Strom sinkt. Der ganze Laststrom muss durch R_i, dort fällt I·R_i ab: U = U_q − R_i·I.</li>
    <li>Weil mit steigender Spannung intern mehr Strom abfließt. R_i liegt an der Klemmenspannung: I = I_q − U/R_i.</li>
    <li>U_q = I_q·R_i, R_i bleibt gleich und kommt von parallel in Reihe. Die Umwandlung gilt nur nach außen.</li>
    <li>Spannungsquelle durch Kurzschluss (R_i = 0), Stromquelle durch Leerlauf (R_i = ∞).</li>
    <li>Alles parallel zu einer idealen Spannungsquelle und alles in Reihe mit einer idealen Stromquelle.</li>
    <li>Parallel zum Messobjekt, R_V → ∞, damit es keinen Strom abzweigt.</li>
    <li>In Reihe, R_A → 0, damit keine Spannung an ihm abfällt.</li>
    <li>In Reihe zum Messwerk: R_vor = R_i(U_max/U_M − 1).</li>
    <li>Parallel zum Messwerk: R_sh = R_i·I_M/(I_max − I_M).</li>
    <li>Wenn am Abgriff Strom entnommen wird. Dann liegt R_L parallel zu R₂: U₂ = U·(R₂∥R_L)/(R₁ + R₂∥R_L).</li>
    <li>Der jeweils andere Widerstand: I₂ = I·R₁/(R₁+R₂). Mit Leitwerten: I₂ = I·G₂/(G₁+G₂).</li>
    <li>Kondensator wie ein Leerlauf (kein Strom), Spule wie ein Kurzschluss (keine Spannung).</li>
    <li>Das Bauteil nimmt Leistung auf, z. B. eine Spannungsquelle, die geladen wird.</li>
    <li>Bei R_L = R_i. P_max = U_LL²/(4R_i), η = 50 %.</li>
    <li>Spannungsrichtig bei kleinen R (R ≪ R_V), stromrichtig bei großen R (R ≫ R_A). Die Grenze liegt bei R ≈ √(R_A·R_V).</li>
    <li>Parallel: C = C₁ + C₂. In Reihe: 1/C = 1/C₁ + 1/C₂. Also umgekehrt wie beim Widerstand.</li>
    <li>E ist auf beiden Seiten gleich, D = εE springt, die Teilkapazitäten liegen parallel.</li>
  </ol></details>
