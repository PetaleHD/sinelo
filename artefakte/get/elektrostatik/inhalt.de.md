## 2.1 Coulomb

<p>Feldvektoren werden live addiert, Kondensatoren schrittweise zusammengefasst. Blau = Beitrag der ersten Ladung, grün = Beitrag der zweiten, orange = Resultierende. Den Rechenweg kannst du jeweils aufklappen.</p>

### Übung 2.1 – Coulomb-Gesetz und Feldüberlagerung

<p>a) Coulomb-Konstante aus einem Experiment, b) Kraft und Feldstärke, c)/d) Feldstärke von Q₁ und Q₂ im Punkt P. Verschiebe P oder ändere die Ladungen und sieh, wie sich die Vektoren addieren.</p>

<div class="chips"><span class="chip">Punktladung</span><span class="chip">Vektorielle Überlagerung</span><span class="chip">F = Q·E</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u21-sch" viewBox="0 0 460 320" role="img" aria-label="Lageplan der Ladungen und Feldvektoren"></svg><div data-id="u21-c"></div></div>
    <div class="out"><div data-id="u21-t"></div><div data-id="u21-r"></div><p class="ptitle">Teil a) Experiment</p><div data-id="u21-ca"></div><div data-id="u21-ra"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Feldstärken addiert man <b>komponentenweise</b>, nie die Beträge. Erst Richtung (Einheitsvektor von der Ladung zum Punkt) bestimmen, dann Betrag.</li>
    <li>Positive Ladung: Feld zeigt von ihr weg. Negative: zu ihr hin. Probier ein negatives Vorzeichen.</li>
    <li>Gilt für Punktladungen in einem homogenen Medium. Mit ε_r ≠ 1 wird jede Feldstärke um den Faktor 1/ε_r kleiner.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>a) $ F = k_C\dfrac{Q_1Q_2}{r^2} \Rightarrow k_C = \dfrac{F r^2}{Q_1Q_2} = \dfrac{3{,}6\,\text{N}\cdot1\,\text{m}^2}{(2\cdot10^{-5}\,\text{C})^2} = 0{,}9\cdot10^{10}\,\dfrac{\text{Nm}^2}{\text{C}^2} $. Das ist $1/(4\pi\varepsilon_0)$.</li>
    <li>b) $ \vec F_2 = Q_2\,\vec E_1 $: Das Feld von Q₁ am Ort von Q₂, mal Q₂.</li>
    <li>c) $ k = \dfrac{1}{4\pi\varepsilon_0} = 9\cdot10^9\,\dfrac{\text{Vm}}{\text{As}} $. Abstand Q₁–P: 4a = 0,4 m: $ \vec E_{1P} = 9\cdot10^9\cdot\dfrac{1{,}6\cdot10^{-16}}{0{,}16}\,\vec e_x = 9\,\dfrac{\mu\text{V}}{\text{m}}\,\vec e_x $.</li>
    <li>Abstand Q₂–P: $ \sqrt{(4a)^2+(3a)^2} = 5a = 0{,}5\,\text{m} $, Richtung $ \tfrac15(4\vec e_x - 3\vec e_y) $. Betrag $ 9\cdot10^9\cdot\dfrac{1{,}25\cdot10^{-15}}{0{,}25} = 45\,\tfrac{\mu\text{V}}{\text{m}} \Rightarrow \vec E_{2P} = (36\,\vec e_x - 27\,\vec e_y)\,\tfrac{\mu\text{V}}{\text{m}} $.</li>
    <li>d) $ \vec E_\text{res} = (45\,\vec e_x - 27\,\vec e_y)\,\tfrac{\mu\text{V}}{\text{m}} $, Betrag $ \approx 52{,}5\,\tfrac{\mu\text{V}}{\text{m}} $.</li></ol></details>

<p class="check" data-id="u21-k"></p>

## 2.2 Zwei Kugeln

### Übung 2.2 – Feld zwischen zwei Kugeln

<p>a)/b) E(x) auf der Verbindungslinie, c) Feldstärke in P(−1 cm | 4 cm), d) Kraft auf q₃ = −10 nC. Gleich große Ladungen heben sich in der Mitte auf, verändere q₂ und die Lage von P.</p>

<div class="chips"><span class="chip">Kugel als Punktladung</span><span class="chip">Überlagerung entlang einer Linie</span><span class="chip">Grafische Vektoraddition</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u22-sch" viewBox="0 0 480 300" role="img" aria-label="Kugeln und Feldvektoren im Punkt P"></svg><div data-id="u22-c"></div></div>
    <div class="out"><div data-id="u22-t"></div><div><p class="ptitle">E(x) auf der Verbindungslinie in kV/cm (positiv = +x-Richtung)</p><svg class="plot" data-id="u22-p"></svg></div><div data-id="u22-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Eine gleichmäßig geladene Kugel wirkt außen wie eine Punktladung im Mittelpunkt. Gleichmäßig bleibt die Ladung nur, wenn 2c ≫ d (keine Influenz).</li>
    <li>Auf der Linie zwischen den Kugeln zeigen die Felder gleichnamiger Ladungen gegeneinander: Vorzeichen über (x+c) bzw. (x−c) mitnehmen.</li>
    <li>Kraft auf eine negative Ladung zeigt entgegen E (gestrichelt).</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>a) q₁ bei x = −c, q₂ bei x = +c. Für Punkte dazwischen zeigt E₁ in +x, E₂ in −x: $ \vec E(x) = \dfrac{1}{4\pi\varepsilon_0}\left[\dfrac{q_1}{(x+c)^2} - \dfrac{q_2}{(x-c)^2}\right]\vec e_x $.</li>
    <li>b) $ \tfrac{q}{4\pi\varepsilon_0} = 9\cdot10^9\cdot5{,}04\cdot10^{-9} = 45{,}36\,\text{Vm} $. Bei x = 2 cm: $ 45{,}36\left(\tfrac{1}{0{,}07^2}-\tfrac{1}{0{,}03^2}\right)\tfrac{\text{V}}{\text{m}} = -41{,}1\,\tfrac{\text{kV}}{\text{m}} = -0{,}411\,\tfrac{\text{kV}}{\text{cm}} $.</li>
    <li>c) Abstände zu P: $ r_1 = \sqrt{4^2+4^2} = 5{,}66\,\text{cm},\; r_2 = \sqrt{6^2+4^2} = 7{,}21\,\text{cm} $. $ E_1 = 141{,}8\,\tfrac{\text{V}}{\text{cm}},\; E_2 = 87{,}2\,\tfrac{\text{V}}{\text{cm}} $, Komponenten addieren: $ E_\text{res} \approx 151{,}2\,\tfrac{\text{V}}{\text{cm}} $.</li>
    <li>d) $ F = |q_3|\,E_\text{res} = 10\,\text{nC}\cdot 15{,}12\,\tfrac{\text{kV}}{\text{m}} = 151{,}2\,\mu\text{N} $, Richtung entgegen $\vec E_\text{res}$.</li></ol></details>

<p class="check" data-id="u22-k"></p>

## 2.3 Kapazität

### Übung 2.3 – Kondensator mit Flüssigkeit (Längsschichtung)

<p>a) Flussdichten D₁, D₂, b) Kapazität. Ändere die Füllhöhe h: E bleibt in beiden Bereichen gleich, nur D springt. Die Pfeildichte zeigt D.</p>

<div class="chips"><span class="chip">Längsschichtung</span><span class="chip">Parallelschaltung von Teilkapazitäten</span><span class="chip">D = εE</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u23-sch" viewBox="0 0 460 320" role="img" aria-label="Plattenkondensator mit Flüssigkeit"></svg><div data-id="u23-c"></div></div>
    <div class="out"><div data-id="u23-t"></div><div data-id="u23-r"></div><div><p class="ptitle">C über Füllhöhe h</p><svg class="plot" data-id="u23-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li><b>Längsschichtung</b> (Grenzfläche parallel zu E, wie hier): Beide Bereiche liegen an derselben Spannung U über demselben Abstand d → E = U/d überall gleich, D = εE springt. Teilkapazitäten <b>parallel</b>.</li>
    <li><b>Querschichtung</b> (Grenzfläche senkrecht zu E): D ist überall gleich, E springt. Teilkapazitäten in <b>Reihe</b>.</li>
    <li>Anwendung: kapazitive Füllstandsmessung, C wächst linear mit h.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>Spannung zwischen den Platten in beiden Bereichen U, Abstand d: $ E_1 = E_2 = U/d $.</li>
    <li>a) $ D_1 = \varepsilon_0\varepsilon_r\dfrac{U}{d} $ für $0 \le z \le h$, $ D_2 = \varepsilon_0\dfrac{U}{d} $ für $h \le z \le b$.</li>
    <li>Ladung auf einer Platte: $ Q = D_1\,a h + D_2\,a(b-h) $.</li>
    <li>b) $ C = \dfrac{Q}{U} = \dfrac{\varepsilon_0 a}{d}\left[\varepsilon_r h + (b-h)\right] = \dfrac{\varepsilon_0 a}{d}\left[(\varepsilon_r-1)h + b\right] $. Gleichbedeutend: $ C = C_1 + C_2 $ parallel.</li></ol></details>

<p class="check" data-id="u23-k"></p>

## 2.4 Kondensatornetz

### Übung 2.4 – Kondensatornetzwerk

<p>a) Gesamtkapazität, b) Spannungen U₁…U₈. Klick dich durch das Zusammenfassen. Alle Kapazitäten sind standardmäßig gleich C, du kannst sie aber einzeln ändern.</p>

<div class="chips"><span class="chip">Parallel: C addieren</span><span class="chip">Reihe: Kehrwerte addieren</span><span class="chip">Kapazitiver Spannungsteiler</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u24-sch" viewBox="0 0 470 370" role="img" aria-label="Kondensatornetzwerk"></svg><div data-id="u24-c"></div></div>
    <div class="out"><div data-id="u24-s"></div><div data-id="u24-t"></div><div data-id="u24-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Erst Knoten erkennen: Die rechte Leitung ist mit A verbunden. Dadurch liegen C₁, C₂ und C₃ alle zwischen A und demselben Knoten N₁, und C₆ direkt an A–B.</li>
    <li>Kondensatoren verhalten sich umgekehrt zu Widerständen: parallel addieren, in Reihe Kehrwerte addieren.</li>
    <li>Kapazitiver Teiler: In Reihe tragen alle dieselbe Ladung, der <b>kleinere</b> Kondensator bekommt die <b>größere</b> Spannung: $ U_1/U_2 = C_2/C_1 $. Gilt nur für anfangs ungeladene Kondensatoren.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>$ C_{123} = 3C $ (A–N₁), in Reihe mit C₄: $ \tfrac{3C\cdot C}{4C} = \tfrac34C $.</li>
    <li>Parallel C₅ (A–N₂): $ \tfrac34C + C = \tfrac74C $. C₇ ∥ C₈ (N₂–B): 2C.</li>
    <li>Reihe: $ \dfrac{\tfrac74C\cdot2C}{\tfrac74C+2C} = \tfrac{14}{15}C $, parallel C₆: $ C_{AB} = \tfrac{14}{15}C + C = \tfrac{29}{15}C $.</li>
    <li>Teiler A–N₂–B: $ U_{AN2} = U_{AB}\dfrac{2C}{\tfrac74C+2C} = \tfrac{8}{15}U_{AB} = U_5 $, $ U_7 = U_8 = \tfrac{7}{15}U_{AB} $.</li>
    <li>Teiler im Zweig 3C–C₄: $ U_4 = \tfrac{8}{15}U_{AB}\cdot\dfrac{3C}{4C} = \tfrac{6}{15}U_{AB} $, $ U_1 = U_2 = U_3 = \tfrac{2}{15}U_{AB} $, $ U_6 = U_{AB} $.</li></ol></details>

<p class="check" data-id="u24-k"></p>

## 2.5 Vielschicht

### Übung 2.5 – Vielschichtkondensator

<p>a) Ersatzschaltbild, b) Gesamtkapazität, c) Plattenladungen. Die Platten sind abwechselnd links (+) und rechts (−) angeschlossen. Ändere die Zahl der Zellen und ε_r.</p>

<div class="chips"><span class="chip">Kammstruktur → Parallelschaltung</span><span class="chip">C = εA/d</span><span class="chip">Ladung pro Plattenseite</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u25-sch" viewBox="0 0 460 360" role="img" aria-label="Querschnitt des Vielschichtkondensators"></svg><div data-id="u25-c"></div></div>
    <div class="out"><div data-id="u25-t"></div><p class="ptitle">Ersatzschaltbild a): alle Zellen parallel, C_D = ε_r·C_L</p><svg class="sch" data-id="u25-e" viewBox="0 0 460 130" role="img" aria-label="Ersatzschaltbild"></svg><div data-id="u25-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Jede Zelle liegt zwischen einer +-Platte und einer −-Platte, also an voller Spannung U → alle Zellen <b>parallel</b>, obwohl sie übereinander gestapelt sind.</li>
    <li>Eine innere Platte trägt die Ladung beider angrenzenden Zellen. Die äußeren Platten tragen nur die Ladung einer Zelle.</li>
    <li>Gilt bei d ≪ a, sonst kommen Randfelder hinzu.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>Luftzelle: $ C_L = \varepsilon_0\dfrac{a l}{d} $, Dielektrikumszelle: $ \varepsilon_r C_L $.</li>
    <li>b) 4 Luftzellen und 3 Dielektrikumszellen parallel: $ C_\text{ges} = 4C_L + 3\varepsilon_rC_L = \varepsilon_0\dfrac{al}{d}(4+3\varepsilon_r) $.</li>
    <li>c) Innere Platte zwischen Luft- und Dielektrikumszelle: $ |Q| = C_LU + \varepsilon_rC_LU = C_L(1+\varepsilon_r)U $, Vorzeichen je nach Anschluss. Äußere Platten: $ \pm C_LU $.</li></ol></details>

<p class="check" data-id="u25-k"></p>
