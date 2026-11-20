## 3.1 Temperatur

<p>Widerstand aus Geometrie und Material: J = I/A, E = J/κ, U = ∫E·ds, R = U/I. Jede Übung zeigt, wie J und E im Leiter verlaufen. Den Rechenweg kannst du jeweils aufklappen.</p>

### Übung 3.1 – Temperaturabhängige Widerstände (versilberter Kupferdraht)

<p>a) R_Cu und R_Ag bei 20 °C, b) bei 100 °C, c) Gesamtwiderstand. Kern und Mantel liegen elektrisch parallel, der Strom teilt sich nach den Leitwerten auf.</p>

<div class="chips"><span class="chip">R = l/(κA)</span><span class="chip">R(ϑ) = R₂₀(1 + αΔϑ)</span><span class="chip">Parallelschaltung</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u31-sch" viewBox="0 0 460 260" role="img" aria-label="Querschnitt des Drahts und Stromaufteilung"></svg><div data-id="u31-c"></div></div>
    <div class="out"><div data-id="u31-t"></div><div data-id="u31-r"></div><div><p class="ptitle">Widerstand über Temperatur: <span class="leg leg-s2">Cu</span>, <span class="leg leg-s0">Ag</span>, <span class="leg leg-s1">gesamt</span></p><svg class="plot" data-id="u31-p"></svg></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Kern und Mantel haben an beiden Enden dieselbe Spannung → <b>parallel</b>. Flächen: Kreis $\pi a^2$ und Kreisring $\pi[(a+b)^2 - a^2]$.</li>
    <li>Lineares Temperaturmodell gilt in einem begrenzten Bereich um 20 °C. Mit α in 1/K und Δϑ in K rechnen.</li>
    <li>Einheiten: κ in m/(Ω·mm²) zusammen mit A in mm² und l in m einsetzen, dann kommt R direkt in Ω.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>$ A_{Cu} = \pi(0{,}6\,\text{mm})^2 = 1{,}131\,\text{mm}^2,\; A_{Ag} = \pi(0{,}8^2-0{,}6^2)\,\text{mm}^2 = 0{,}880\,\text{mm}^2 $</li>
    <li>a) $ R_{Cu} = \dfrac{1\,\text{m}}{56\,\tfrac{\text{m}}{\Omega\text{mm}^2}\cdot1{,}131\,\text{mm}^2} = 15{,}79\,\text{m}\Omega,\; R_{Ag} = \dfrac{1}{62{,}5\cdot0{,}880}\,\Omega = 18{,}19\,\text{m}\Omega $</li>
    <li>b) $ \Delta\vartheta = 80\,\text{K}: R_{Cu} = 15{,}79\,\text{m}\Omega\,(1+3{,}9\cdot10^{-3}\cdot80) = 20{,}72\,\text{m}\Omega,\; R_{Ag} = 23{,}72\,\text{m}\Omega $</li>
    <li>c) $ R_\text{ges} = R_{Cu}\parallel R_{Ag} = 8{,}45\,\text{m}\Omega\;(20\,°\text{C}),\; 11{,}06\,\text{m}\Omega\;(100\,°\text{C}) $</li></ol></details>

<p class="check" data-id="u31-k"></p>

## 3.2 Quaderleiter

### Übung 3.2 – Strömungsfeld im quaderförmigen Leiter

<p>a) J, b) E in beiden Bereichen, c) U₁₂, d) R₁₂, e) Leistungen. Der Strom ist in beiden Bereichen gleich, E springt an der Grenzfläche.</p>

<div class="chips"><span class="chip">J = I/A</span><span class="chip">E = J/κ</span><span class="chip">Reihenschaltung</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u32-sch" viewBox="0 0 460 200" role="img" aria-label="Quaderleiter mit zwei Bereichen"></svg><div data-id="u32-c"></div></div>
    <div class="out"><div data-id="u32-t"></div><div><p class="ptitle">Potential φ(x), Bezug: rechte Elektrode</p><svg class="plot" data-id="u32-p"></svg></div><div><p class="ptitle">Feldstärke E(x)</p><svg class="plot" data-id="u32-q"></svg></div></div>
  </div>

<div data-id="u32-r"></div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Der Strom fließt senkrecht durch die Grenzfläche (n = e_x). Dann ist die <b>Normalkomponente von J stetig</b>: J₁ = J₂. E springt im Verhältnis κ₂/κ₁.</li>
    <li>Gleicher Querschnitt und homogenes Feld in jedem Bereich → zwei Widerstände <b>in Reihe</b>.</li>
    <li>Leistungsdichte p = J·E = J²/κ: Der schlechter leitende Bereich wird heißer.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>a) $ \vec J = \dfrac{I}{bh}\,\vec e_x $ in beiden Bereichen.</li>
    <li>b) $ \vec E_1 = \dfrac{I}{\kappa_1bh}\vec e_x,\; \vec E_2 = \dfrac{I}{\kappa_2bh}\vec e_x $</li>
    <li>c) $ U_{12} = E_1l_1 + E_2l_2 = \dfrac{I}{bh}\left(\dfrac{l_1}{\kappa_1}+\dfrac{l_2}{\kappa_2}\right) $</li>
    <li>d) $ R_{12} = \dfrac{U_{12}}{I} = \dfrac{l_1}{\kappa_1bh} + \dfrac{l_2}{\kappa_2bh} $</li>
    <li>e) $ P_1 = \dfrac{l_1}{\kappa_1bh}I^2,\; P_2 = \dfrac{l_2}{\kappa_2bh}I^2 $</li></ol></details>

<p class="check" data-id="u32-k"></p>

## 3.3 Schrittspannung

### Übung 3.3 – Schrittspannung am Halbkugelerder

<p>a)/b) J und E im Erdreich, c) Schrittspannung abhängig vom Abstand, d) Zahlenwert für trockene Erde. Verändere den Abstand c und die Schrittweite s.</p>

<div class="chips"><span class="chip">Kugelsymmetrie</span><span class="chip">J = I/(2πr²)</span><span class="chip">Potentialtrichter</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u33-sch" viewBox="0 0 460 250" role="img" aria-label="Erder im Erdreich mit Person"></svg><div data-id="u33-c"></div></div>
    <div class="out"><div data-id="u33-t"></div><div><p class="ptitle">Potential φ(r) an der Erdoberfläche (Bezug: φ(∞) = 0)</p><svg class="plot" data-id="u33-p"></svg></div><div data-id="u33-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Halbkugelerder im homogenen Boden: Der Strom verteilt sich radial auf Halbkugelschalen mit der Fläche <b>2πr²</b> (nicht 4πr², nach oben ist Luft mit κ = 0).</li>
    <li>φ(r) ∝ 1/r: Nah am Erder ist der Trichter steil, die Schrittspannung groß. Füße zusammen oder weiter weg → kleiner.</li>
    <li>Näherung U ≈ E(c)·s gilt für s ≪ c.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>a) Radial: $ \vec J = \dfrac{I}{2\pi r^2}\vec e_r $</li>
    <li>b) $ \vec J = \kappa_E\vec E \Rightarrow E(r) = \dfrac{I}{2\pi\kappa_Er^2} $</li>
    <li>c) Füße bei $c-\tfrac s2$ und $c+\tfrac s2$: $ U = \displaystyle\int_{c-s/2}^{c+s/2}\!E\,dr = \dfrac{I}{2\pi\kappa_E}\left(\dfrac{1}{c-s/2}-\dfrac{1}{c+s/2}\right) = \dfrac{I}{2\pi\kappa_E}\cdot\dfrac{s}{c^2-s^2/4} $</li>
    <li>d) $ U = \dfrac{1000}{2\pi\cdot10^{-4}}\cdot\dfrac{0{,}75}{100-0{,}14}\,\text{V} \approx 1{,}59\cdot10^6\cdot7{,}51\cdot10^{-3}\,\text{V} \approx 12\,\text{kV} $</li></ol></details>

<p class="check" data-id="u33-k"></p>

## 3.4 Zylinder mit ρ(x)

### Übung 3.4 – Zylindrischer Leiter mit ortsabhängigem ρ(x)

<p>a) J, b) E(x), c) U, d) R, e) Länge a für R = 1 Ω. ρ fällt linear von ρ₀ auf ρ₀/2. J bleibt konstant, E folgt ρ.</p>

<div class="chips"><span class="chip">dR = ρ dx / A</span><span class="chip">U = ∫E dx</span><span class="chip">Inhomogenes Material</span></div>

<div class="lab">
    <div class="fig"><svg class="sch" data-id="u34-sch" viewBox="0 0 460 150" role="img" aria-label="Zylinder mit Verlauf des spezifischen Widerstands"></svg><div data-id="u34-c"></div></div>
    <div class="out"><div data-id="u34-t"></div><div><p class="ptitle">Normiert: <span class="leg leg-s2">E(x)/E(0)</span> und <span class="leg leg-s0">U(x)/U</span></p><svg class="plot" data-id="u34-p"></svg></div><div data-id="u34-r"></div></div>
  </div>

<div class="when"><h3>Wann funktioniert das?</h3>
    <ul><li>Querschnitt konstant, Strom fließt nur in x-Richtung → J = I/(πr₀²) überall gleich, unabhängig von ρ.</li>
    <li>Ändert sich das Material entlang des Stroms, zerlegt man in dünne Scheiben dx in Reihe: $ R = \int_0^a \rho(x)\,dx/A $.</li>
    <li>Der mittlere spezifische Widerstand ist hier 3/4·ρ₀, daher der Faktor 3/4.</li></ul></div>

<details class="steps"><summary>Rechenweg</summary><ol>
    <li>a) $ \vec J = \dfrac{I}{\pi r_0^2}\vec e_x $</li>
    <li>b) $ \vec E(x) = \rho(x)\vec J = \rho_0\left(1-\dfrac{x}{2a}\right)\dfrac{I}{\pi r_0^2}\vec e_x $</li>
    <li>c) $ U = \displaystyle\int_0^a E\,dx = \dfrac{\rho_0I}{\pi r_0^2}\left[x - \dfrac{x^2}{4a}\right]_0^a = \dfrac34\,\dfrac{a\rho_0I}{\pi r_0^2} $</li>
    <li>d) $ R = \dfrac UI = \dfrac34\,\dfrac{a\rho_0}{\pi r_0^2} $</li>
    <li>e) $ a = \dfrac{4\pi r_0^2R}{3\rho_0} = \dfrac{4\pi\cdot9\,\text{mm}^2\cdot1\,\Omega}{3\cdot0{,}314\,\Omega\text{mm}^2/\text{m}} = 120\,\text{m} $</li></ol></details>

<p class="check" data-id="u34-k"></p>
