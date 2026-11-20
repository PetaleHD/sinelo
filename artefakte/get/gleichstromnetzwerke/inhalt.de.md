## 1.1 Spannungsteiler

<p>Zu jeder Übung: Schaltbild mit Reglern, live berechnete Größen und die Frage, wann welches Verfahren greift. Farben im Schaltbild: <span class="leg leg-s1">grün</span> = bestimmt das gesuchte Ergebnis, <span class="leg leg-s2">orange gestrichelt</span> = führt Strom, beeinflusst das Ergebnis aber nicht, <span class="leg leg-dead">grau</span> = stromlos. Der Rechenweg ist jeweils eingeklappt, damit du es erst selbst versuchen kannst.</p>

### Übung 1.1 – Widerstandsnetzwerk mit Spannungsteiler

<p>Gesucht: a) U₂(U_q), b) R₁₀ mit Ohmmeter an 1–0, c) R₂₀ bei kurzgeschlossener Quelle. Schalte zwischen den Teilaufgaben um und beobachte, welche Widerstände jeweils zählen.</p>

<div class="chips"><span class="chip">Spannungsteiler</span><span class="chip">Parallel zur idealen Quelle</span><span class="chip">Ersatzwiderstand</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u11-sch" viewBox="0 0 440 300" role="img" aria-label="Schaltbild Übung 1.1"></svg><div data-id="u11-c"></div></div>
    <div class="out"><div data-id="u11-t"></div><div data-id="u11-r"></div><div><p class="ptitle">Messwert U₂ über Voltmeter-Innenwiderstand R_M</p><svg class="plot" data-id="u11-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Alles, was direkt parallel zu einer <b>idealen Spannungsquelle</b> liegt (hier R₁, R₃), ändert die Spannung an den anderen Zweigen nicht. Es erhöht nur den Quellenstrom.</li>
    <li>Der unbelastete Spannungsteiler R₄/(R₂+R₄) gilt nur, wenn an Klemme 2 kein Strom abfließt: Das Voltmeter braucht R_M ≫ R₂₀ (Regler unten).</li>
    <li>Ersatzwiderstand: Spannungsquellen werden zum Kurzschluss, Stromquellen zum Leerlauf. Dadurch fallen in c) R₁ und R₃ heraus, in b) dagegen nicht.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>Knoten: Die rechte Leitung ist Knoten 0. R₁ und R₃ liegen zwischen 1 und 0, R₂ zwischen 1 und 2, R₄ zwischen 2 und 0.</li>
    <li>a) Die Quelle hält $U_{10}=U_q$ fest. Der Zweig R₂–R₄ ist ein unbelasteter Spannungsteiler: $ U_2 = U_q\,\dfrac{R_4}{R_2+R_4} $.</li>
    <li>b) Drei Zweige von 1 nach 0: $ R_{10} = R_1 \parallel R_3 \parallel (R_2+R_4) = \dfrac{R_1R_3(R_2+R_4)}{R_1R_3+(R_1+R_3)(R_2+R_4)} $.</li>
    <li>c) Kurzschluss: $\varphi_1=\varphi_0$, R₁ und R₃ sind spannungs- und stromlos, R₂ liegt jetzt zwischen 2 und 0: $ R_{20} = R_2 \parallel R_4 = \dfrac{R_2R_4}{R_2+R_4} $.</li>
    <li>Zusammen ergeben a) und c) die Ersatzspannungsquelle an 2–0: $U_0=U_2$, $R_i=R_{20}$. Ein Voltmeter misst $ U_\text{mess}=U_2\,\dfrac{R_M}{R_{20}+R_M} $.</li></ol></details>

<p class="check" data-id="u11-k"></p>

## 1.2 Zwei Quellen

### Übung 1.2 – Widerstandsnetzwerk mit zwei Quellen

<p>Gesucht: a) I₁ und U₂, b) gibt U_q bei U_q = I_q·R₂/2 Leistung ab oder nimmt sie auf? Der orange Pfeil zeigt die <b>tatsächliche</b> Richtung von I₁.</p>

<div class="chips"><span class="chip">Knoten- und Maschenregel</span><span class="chip">Überlagerung</span><span class="chip">Erzeugerzählpfeilsystem</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u12-sch" viewBox="0 0 460 270" role="img" aria-label="Schaltbild Übung 1.2"></svg><div data-id="u12-c"></div>
      <div><button type="button" class="knopf sekundaer" data-id="u12-b">Fall b) einstellen: U_q = I_q·R₂/2</button></div></div>
    <div class="out"><div data-id="u12-t"></div><div data-id="u12-r"></div><div><p class="ptitle">I₁ über U_q (Nulldurchgang bei U_q = I_q·R₂)</p><svg class="plot" data-id="u12-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Masche nur durch Zweige mit bekannter Spannungs-Strom-Beziehung legen. Die Masche über die Stromquelle bringt eine neue Unbekannte (ihre Spannung).</li>
    <li>Ob eine Quelle Leistung abgibt, entscheidet das Vorzeichen von U·I im <b>Erzeugerzählpfeilsystem</b> (U- und I-Pfeil an der Quelle entgegengesetzt). Positiv = gibt ab.</li>
    <li>Sobald U₂ &gt; U_q wird, fließt der Strom durch R₁ in den Pluspol: Die Spannungsquelle wird „geladen“. Das passiert für U_q &lt; I_q·R₂.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>Knoten A (oben rechts): $ I_{R2} = I_1 + I_q $, mit $U_2 = R_2 I_{R2}$.</li>
    <li>Linke Masche im Uhrzeigersinn: $ -U_q + R_1 I_1 + U_2 = 0 $.</li>
    <li>Einsetzen: $ U_q = R_1I_1 + R_2(I_1+I_q) \Rightarrow I_1 = \dfrac{U_q - R_2 I_q}{R_1+R_2} $.</li>
    <li>$ U_2 = R_2(I_1+I_q) = \dfrac{R_2}{R_1+R_2}\,U_q + \dfrac{R_1R_2}{R_1+R_2}\,I_q = \dfrac{R_2}{R_1+R_2}(U_q + I_qR_1)$. Das sind genau die zwei Überlagerungsanteile.</li>
    <li>b) $ U_q = \tfrac12 I_qR_2 \Rightarrow I_1 = -\dfrac{R_2I_q}{2(R_1+R_2)} < 0 $, also $ P_\text{ab} = U_qI_1 = -\dfrac{R_2^2I_q^2}{4(R_1+R_2)} < 0 $: Die Spannungsquelle <b>nimmt Leistung auf</b>.</li></ol></details>

<p class="check" data-id="u12-k"></p>

## 1.3 Strom-/spannungsrichtig

### Übung 1.3 – Strom- und spannungsrichtige Messung

<p>Ein Messgerät belastet immer. Schalte zwischen beiden Schaltungen um, verändere R und sieh, welche Messung den kleineren Fehler macht. Die Werte aus der Aufgabe (R = 30 Ω, R_A = 10 Ω, R_V = 1,2 kΩ) sind voreingestellt.</p>

<div class="chips"><span class="chip">Innenwiderstand von Messgeräten</span><span class="chip">Systematischer Messfehler</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u13-sch" viewBox="0 0 440 240" role="img" aria-label="Messschaltung Übung 1.3"></svg><div data-id="u13-c"></div></div>
    <div class="out"><div data-id="u13-t"></div><div data-id="u13-r"></div><div><p class="ptitle">Relativer Fehler von R_mess = U/I über R</p><svg class="plot" data-id="u13-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert welche Schaltung?</h3>
    <ul><li><b>Spannungsrichtig</b> (Voltmeter direkt am R): Das Amperemeter misst I_R + I_V. Gut, solange R ≪ R_V, also bei <b>kleinen</b> Widerständen. Gemessen wird R ∥ R_V.</li>
    <li><b>Stromrichtig</b> (Amperemeter direkt in Reihe mit R): Das Voltmeter misst U_R + U_A. Gut, solange R ≫ R_A, also bei <b>großen</b> Widerständen. Gemessen wird R + R_A.</li>
    <li>Grenze: Beide Fehler sind gleich groß bei etwa $ R \approx \sqrt{R_A R_V} $.</li></ul></div>

<details class="steps"><summary>Rechenweg zu b)</summary><ol>
    <li>Spannungsrichtig: Am Widerstand liegen 60 V, also $ I_R = 60\,\text{V}/30\,\Omega = 2\,\text{A} $. Das Amperemeter zeigt 2,05 A, die Differenz fließt durchs Voltmeter: $ I_V = 0{,}05\,\text{A} \Rightarrow R_V = 60\,\text{V}/0{,}05\,\text{A} = 1200\,\Omega $.</li>
    <li>Stromrichtig: Durch R fließen 1,5 A, also $ U_R = 30\,\Omega\cdot1{,}5\,\text{A} = 45\,\text{V} $. Das Voltmeter zeigt 60 V, die Differenz fällt am Amperemeter ab: $ U_A = 15\,\text{V} \Rightarrow R_A = 15\,\text{V}/1{,}5\,\text{A} = 10\,\Omega $.</li></ol></details>

<p class="check" data-id="u13-k"></p>

## 1.4 Ersatzschaltbild

### Übung 1.4 – Gleichstromnetzwerk mit Ersatzschaltbildern

<p>Alle Ströme und Spannungen über schrittweises Zusammenfassen. Klick dich durch die Schritte: grün markiert, was gerade zusammengefasst wird.</p>

<div class="chips"><span class="chip">Reihe/Parallel zusammenfassen</span><span class="chip">Rückwärts aufteilen</span><span class="chip">Stromteiler</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u14-sch" viewBox="0 0 440 300" role="img" aria-label="Schaltbild Übung 1.4"></svg><div data-id="u14-c"></div></div>
    <div class="out"><div data-id="u14-s"></div><svg class="sch" data-id="u14-e" viewBox="0 0 320 150" role="img" aria-label="Ersatzschaltbild des aktuellen Schritts"></svg><div data-id="u14-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Nur bei einer einzigen Quelle und wenn sich das Netz schrittweise in Reihe/Parallel zerlegen lässt. Bei Brücken oder mehreren Quellen braucht es Superposition oder Netzwerkanalyse (1.7, 1.8).</li>
    <li>Reihe: gleicher Strom. Parallel: gleiche Spannung. Erst vorwärts bis R_ges, dann rückwärts Ströme und Spannungen aufteilen.</li></ul></div>

<details class="steps"><summary>Rechenweg mit Zahlen</summary><ol>
    <li>$ R_{34} = R_3 + R_4 = 1{,}1\,\text{k}\Omega + 3\,\text{k}\Omega = 4{,}1\,\text{k}\Omega $</li>
    <li>$ R_{234} = R_2 \parallel R_{34} = \dfrac{1\cdot 4{,}1}{5{,}1}\,\text{k}\Omega = 0{,}804\,\text{k}\Omega $</li>
    <li>$ R_\text{ges} = R_1 + R_{234} = 9{,}804\,\text{k}\Omega \Rightarrow I_1 = \dfrac{20\,\text{V}}{9{,}804\,\text{k}\Omega} = 2{,}04\,\text{mA} $</li>
    <li>$ U_1 = R_1I_1 = 18{,}36\,\text{V},\; U_2 = U_0 - U_1 = 1{,}64\,\text{V} $</li>
    <li>$ I_2 = U_2/R_2 = 1{,}64\,\text{mA},\; I_3 = I_4 = U_2/R_{34} = 0{,}40\,\text{mA} $</li>
    <li>$ U_3 = R_3I_3 = 0{,}44\,\text{V},\; U_4 = R_4I_4 = 1{,}20\,\text{V} $. Kontrolle: $U_3+U_4 = U_2$ ✓</li></ol></details>

<p class="check" data-id="u14-k"></p>

## 1.5 Brücke

### Übung 1.5 – Brückenschaltung als Last

<p>a) R₂ für U_AB = 30 V im Leerlauf, b)/c) U_AB(R₂), d) Abgleich, e) Leistung in der Brücke. Mit „Brücke anschließen“ wird R_L an A–B gelegt.</p>

<div class="chips"><span class="chip">Überlagerung</span><span class="chip">Brückenabgleich</span><span class="chip">Ersatzspannungsquelle</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u15-sch" viewBox="0 0 580 280" role="img" aria-label="Schaltbild Übung 1.5"></svg><div data-id="u15-c"></div></div>
    <div class="out"><div data-id="u15-t"></div><div data-id="u15-r"></div><div><p class="ptitle">U_AB im Leerlauf über R₂</p><svg class="plot" data-id="u15-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Der obere R₁ liegt parallel zur idealen Quelle U und der R₁ links in Reihe mit der idealen Stromquelle I. Beide führen Strom, ändern U_AB aber nicht (orange).</li>
    <li>Brückenabgleich: Die Diagonalspannung U_B ist null, wenn beide Zweige dasselbe Teilerverhältnis haben: $ R_x/6R_2 = R_2/2R_2 \Rightarrow R_x = 3R_2 $. Das ist unabhängig von der Speisung.</li>
    <li>Für R₂ → ∞ verschwindet der Nebenschluss: U_AB → U + I·R₁ = 40 V.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>Von A–B aus gesehen bleiben R₂ und der untere R₁ (in Reihe mit U) übrig. Überlagerung: $ U_{AB} = U\dfrac{R_2}{R_1+R_2} + I\,\dfrac{R_1R_2}{R_1+R_2} = \dfrac{(U+IR_1)R_2}{R_1+R_2} = \dfrac{40\,\text{V}\cdot R_2}{20\,\Omega+R_2} $.</li>
    <li>a) $ 30 = \dfrac{40R_2}{20+R_2} \Rightarrow 600 + 30R_2 = 40R_2 \Rightarrow R_2 = 60\,\Omega $.</li>
    <li>c) $ \lim_{R_2\to\infty} U_{AB} = 40\,\text{V} $.</li>
    <li>d) $ U_B = 0 $ für $ R_x = 3R_2 = 180\,\Omega $.</li>
    <li>e) $ R_L = (R_x+6R_2)\parallel 3R_2 = 540 \parallel 180 = 135\,\Omega $, $ R_i = R_1 \parallel R_2 = 15\,\Omega $, $ U_{AB} = 30\,\text{V}\cdot\dfrac{135}{150} = 27\,\text{V} $, $ P_L = \dfrac{27^2}{135}\,\text{W} = 5{,}4\,\text{W} $.</li></ol></details>

<p class="check" data-id="u15-k"></p>

## 1.6 Leistungsanpassung

### Übung 1.6 – Leistungsanpassung

<p>Die Aufgabe ist symbolisch. Hier sind Beispielwerte eingestellt, die du ändern kannst. Schalte zwischen Original, Ersatzspannungsquelle und Ersatzstromquelle um und such mit R₅ das Leistungsmaximum.</p>

<div class="chips"><span class="chip">Quellenumwandlung</span><span class="chip">Thévenin / Norton</span><span class="chip">R₅ = R_i</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u16-sch" viewBox="0 0 520 300" role="img" aria-label="Schaltbild Übung 1.6"></svg><div data-id="u16-c"></div>
      <div><button type="button" class="knopf sekundaer" data-id="u16-b">R₅ = R_i einstellen</button></div></div>
    <div class="out"><div data-id="u16-t"></div><div data-id="u16-r"></div><div><p class="ptitle">Leistung in R₅ über R₅ (logarithmisch)</p><svg class="plot" data-id="u16-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Stromquelle ∥ R ↔ Spannungsquelle in Reihe mit R: Die Umwandlung ist nur <b>nach außen</b> gleichwertig. Ströme im umgewandelten R selbst stimmen danach nicht mehr.</li>
    <li>R₄ liegt parallel zur idealen Spannungsquelle U₀ und spielt deshalb keine Rolle.</li>
    <li>Maximale Leistung in R₅ bei <b>R₅ = R_i</b>. Dann ist U_AB = U_LL/2 und der Wirkungsgrad nur 50 %.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>I₁ ∥ R₁ → Quelle $I_1R_1$ in Reihe mit R₁. I₂ ∥ R₂ → Quelle $I_2R_2$ in Reihe mit R₂. U₀ zeigt gegen die Umlaufrichtung: $ U_q = I_1R_1 + I_2R_2 - U_0 $, in Reihe mit $R_1+R_2$.</li>
    <li>Von A–B aus: $R_3$ liegt quer. Leerlauf: $ U_{LL} = U_q\dfrac{R_3}{R_1+R_2+R_3} $, Innenwiderstand $ R_i = R_3\parallel(R_1+R_2) = \dfrac{R_3(R_1+R_2)}{R_1+R_2+R_3} $.</li>
    <li>a) $ U_{AB} = U_q\,\dfrac{R_3\parallel R_5}{R_1+R_2+R_3\parallel R_5} = \dfrac{R_3R_5}{R_3R_5+(R_1+R_2)(R_3+R_5)}\,(I_1R_1+I_2R_2-U_0) $.</li>
    <li>b) $ P_5 = \dfrac{U_{LL}^2R_5}{(R_i+R_5)^2} $, $ \dfrac{dP_5}{dR_5} = 0 \Rightarrow R_5 = R_i = \dfrac{R_1R_3+R_2R_3}{R_1+R_2+R_3} $.</li>
    <li>c) Kurzschlussstrom: $ I_K = \dfrac{U_q}{R_1+R_2} = \dfrac{I_1R_1+I_2R_2-U_0}{R_1+R_2} $, parallel dazu $R_i$.</li>
    <li>d) $ U_{AB} = \tfrac12U_{LL} = \dfrac{R_3}{2(R_1+R_2+R_3)}(I_1R_1+I_2R_2-U_0) $.</li></ol></details>

<p class="check" data-id="u16-k"></p>

## 1.7 Superposition

### Übung 1.7 – Superposition und Ersatzspannungsquelle

<p>Wähle einen Überlagerungsfall: Die jeweils abgeschalteten Quellen werden im Schaltbild ersetzt (Spannungsquelle → Kurzschluss, Stromquelle → offen). So entsteht die „gesonderte Skizze“ pro Fall.</p>

<div class="chips"><span class="chip">Superposition</span><span class="chip">U_LL und R_i</span><span class="chip">Leistung an R_L</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u17-sch" viewBox="0 0 540 270" role="img" aria-label="Schaltbild Übung 1.7"></svg><div data-id="u17-c"></div></div>
    <div class="out"><div data-id="u17-t"></div><div data-id="u17-r"></div><div><p class="ptitle">Leistung in R_L über U₁ (5 W gestrichelt)</p><svg class="plot" data-id="u17-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Superposition gilt nur in <b>linearen</b> Netzen und nur für Ströme und Spannungen, nicht für Leistungen. Die Leistung erst am Ende aus der Gesamtspannung berechnen.</li>
    <li>R₁ liegt parallel zur idealen Quelle U₁: Er ist in jedem Fall entweder kurzgeschlossen oder ohne Einfluss. Deshalb ändert sein Entfernen in c) nichts.</li>
    <li>Quadratische Gleichung: Zwei Werte für U₁ liefern dieselbe Leistung (±U an R_L).</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>$ R_i $: alle Quellen aus. $ R_i = R_3 + R_2\parallel R_4 $ (R₁ durch U₁-Kurzschluss überbrückt).</li>
    <li>Nur U₁: Teiler über R₂ und R₄, R₃ stromlos: $ U_{LL}' = \dfrac{R_2}{R_2+R_4}U_1 $.</li>
    <li>Nur U₂: $ U_{LL}'' = \dfrac{R_4}{R_2+R_4}U_2 $.</li>
    <li>Nur I: I fließt von A über die Quelle nach B und über $R_2\parallel R_4$ und R₃ zurück: $ U_{LL}''' = -I\left(R_3+\dfrac{R_2R_4}{R_2+R_4}\right) $.</li>
    <li>Zahlen: $R_i = 10+10 = 20\,\Omega$, $ U_{LL} = 0{,}5\,U_1 + 10\,\text{V} - 20\,\text{V} = 0{,}5\,U_1 - 10\,\text{V} $.</li>
    <li>b) $ P = \dfrac{U_{RL}^2}{R_L} = 5\,\text{W} \Rightarrow |U_{RL}| = 10\,\text{V} $. Mit $R_L = R_i$ gilt $U_{RL} = U_{LL}/2$, also $|U_{LL}| = 20\,\text{V}$: $ U_1 = 60\,\text{V} $ oder $ U_1 = -20\,\text{V} $.</li>
    <li>c) R₁ taucht in $U_{LL}$ und $R_i$ nicht auf: U₁ ändert sich nicht.</li></ol></details>

<p class="check" data-id="u17-k"></p>

## 1.8 Netzwerkanalyse

### Übung 1.8 – Netzwerkanalyseverfahren

<p>Dieselbe Schaltung mit drei Verfahren. Wähle das Verfahren: Schaltbild-Markierungen, Matrix-Gleichungssystem und Lösung passen sich an. Mit „R₄ = 0“ bekommst du Teil c).</p>

<div class="chips"><span class="chip">Zweigstromanalyse</span><span class="chip">Knotenpotentialverfahren</span><span class="chip">Maschenstromverfahren</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u18-sch" viewBox="0 0 560 334" role="img" aria-label="Schaltbild Übung 1.8"></svg><div data-id="u18-c"></div></div>
    <div class="out"><div data-id="u18-t"></div><div class="matbox" data-id="u18-m"></div></div>
  </div>

<div data-id="u18-r" class="scroll"></div>

<div class="when"><h3>Wann nimmt man welches Verfahren?</h3>
    <ul><li><b>Zweigstrom:</b> z Unbekannte, (k−1) Knoten- + m = z−(k−1) Maschengleichungen. Immer möglich, aber das größte System. Reale Stromquelle vorher in Spannungsquelle umwandeln.</li>
    <li><b>Knotenpotential:</b> nur k−1 Unbekannte. Braucht Stromquellen, also reale Spannungsquellen vorher umwandeln (U₀ + R₆ → I_q1 = U₀/R₆ ∥ G₆). Günstig bei wenigen Knoten.</li>
    <li><b>Maschenstrom:</b> nur m Unbekannte. Braucht Spannungsquellen, also reale Stromquelle umwandeln (I₀ ∥ R₁ → U_q1 = I₀R₁). Günstig bei wenigen Maschen.</li>
    <li>Achtung: In umgewandelten Zweigen ist der ESB-Strom nicht der Originalstrom. Siehe R₁ und R₆ in der Tabelle.</li></ul></div>

<details class="steps"><summary>Rechenweg (Kurzfassung)</summary><ol>
    <li>a) k = 4 Knoten (K0…K3), z = 6 Zweige, k−1 = 3 Knotengleichungen, m = 6 − 3 = 3 Maschengleichungen.</li>
    <li>b) Knoten K1, K2, K3 und Maschen M1, M2, M3 wie im Schaltbild, mit $U_{q1} = I_0R_1 = 2\,\text{V}$, $U_{q0} = U_0 = 8\,\text{V}$.</li>
    <li>c) R₄ = 0: K3 fällt mit K0 zusammen, R₂ ∥ R₅ in Reihe mit R₁: $ R_{125} = R_1 + R_2\parallel R_5 = 15\,\Omega $.</li>
    <li>e) Knotengleichungen in Leitwertform $ \mathbf G\,\mathbf U = \mathbf I_q $: Diagonale = Summe der Leitwerte am Knoten, Nebendiagonale = −Leitwert zwischen den Knoten.</li>
    <li>h) Maschengleichungen $ \mathbf R\,\mathbf I = \mathbf U_q $: Diagonale = Summe der Widerstände der Masche, Nebendiagonale = ± gemeinsamer Widerstand (Vorzeichen je nach Umlaufrichtung).</li></ol></details>

<p class="check" data-id="u18-k"></p>
