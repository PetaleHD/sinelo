/* Simulationen und interaktive Schaltbilder für „Kapitel 3 (Strömungsfeld)“, aus der Lernvorlage übernommen.
   Nutzt die gemeinsamen Bausteine (static/js/get-bausteine.js); Farben nur über CSS-Klassen mit Tokens. */
(function () {
  'use strict';
  GET.bereit(function () {
  const ok = b => b ? "<b>✓ stimmt mit der Kurzlösung überein</b>" : "Werte verändert: Kurzlösung gilt für die Ausgangswerte.";
  const near = (a, b, t = 0.006) => Math.abs(a - b) <= t * Math.max(Math.abs(b), 1e-30);

  /* ===== 3.1 ===== */
  (() => {
    const svg = $("#u31-sch");
    controls($("#u31-c"), [
      { k: "T", label: "Temperatur ϑ", min: -50, max: 200, step: 1, val: 100, show: v => v + " °C" },
      { k: "a", label: "Kernradius a", min: .1, max: 2, step: .05, val: .6, show: v => num(v, 3) + " mm" },
      { k: "b", label: "Silberdicke b", min: 0, max: 1, step: .05, val: .2, show: v => num(v, 3) + " mm" },
      { k: "l", type: "number", label: "Länge l", val: 1, unit: "m" },
      { k: "kc", type: "number", label: "κ_Cu", val: 56, unit: "m/(Ωmm²)" }, { k: "ka", type: "number", label: "κ_Ag", val: 62.5, unit: "m/(Ωmm²)" },
      { k: "ac", type: "number", label: "α_Cu", val: 3.9, unit: "10⁻³/K" }, { k: "aa", type: "number", label: "α_Ag", val: 3.8, unit: "10⁻³/K" }
    ], s => {
      const Ac = Math.PI * s.a * s.a, Aa = Math.PI * ((s.a + s.b) ** 2 - s.a * s.a);
      const Rc20 = s.l / (s.kc * Ac), Ra20 = Aa > 0 ? s.l / (s.ka * Aa) : Infinity;
      const R = (R20, al, T) => R20 * (1 + al * 1e-3 * (T - 20));
      const Rc = R(Rc20, s.ac, s.T), Ra = R(Ra20, s.aa, s.T), Rg = par(Rc, Ra), shareCu = Ra === Infinity ? 1 : Ra / (Rc + Ra);
      const sc = 95 / (s.a + s.b);
      let g = `<circle class="ag" cx="110" cy="130" r="${(s.a + s.b) * sc}"/><circle class="cu" cx="110" cy="130" r="${s.a * sc}"/>`;
      g += SC.txt(110, 134, "Cu", "pl", "middle") + (s.b > 0 ? SC.txt(110, 130 - (s.a + s.b / 2) * sc + 4, "Ag", "pl", "middle") : "");
      g += SC.txt(40, 245, "Querschnitt (maßstäblich)", "sm");
      const y1 = 95, y2 = 165, w1 = Math.max(2, 26 * shareCu), w2 = Math.max(Ra === Infinity ? 0 : 2, 26 * (1 - shareCu));
      g += `<line x1="250" y1="${y1}" x2="420" y2="${y1}" stroke="var(--illu-kupfer)" stroke-width="${w1}"/><line x1="250" y1="${y2}" x2="420" y2="${y2}" stroke="var(--illu-silber)" stroke-width="${w2}"/>`;
      g += SC.w([230, 130], [250, 130]) + SC.w([250, y1], [250, y2]) + SC.w([420, y1], [420, y2]) + SC.w([420, 130], [440, 130]);
      g += SC.txt(260, y1 - 18, `Kern: ${num(shareCu * 100, 3)} % des Stroms`, "sm") + SC.txt(260, y2 + 30, `Mantel: ${num((1 - shareCu) * 100, 3)} % des Stroms`, "sm");
      svg.innerHTML = g;
      const m = v => fmt(v, "Ω", 4);
      tiles($("#u31-t"), [[`R_Cu (${s.T} °C)`, m(Rc)], [`R_Ag (${s.T} °C)`, m(Ra)], ["R_ges", m(Rg)]]);
      rows($("#u31-r"), [["A_Cu = πa²", num(Ac, 4) + " mm²"], ["A_Ag = π((a+b)² − a²)", num(Aa, 4) + " mm²"], ["R_Cu / R_Ag bei 20 °C", m(Rc20) + " / " + m(Ra20)], ["R_ges bei 20 °C", m(par(Rc20, Ra20))], ["Zunahme R_ges ggü. 20 °C", num((Rg / par(Rc20, Ra20) - 1) * 100, 3) + " %"]]);
      const xs = lin(-50, 200, 2);
      plot($("#u31-p"), { x: [-50, 200], y: [0, Math.max(R(Rc20, s.ac, 200), isFinite(Ra20) ? R(Ra20, s.aa, 200) : 0) * 1e3 * 1.1], series: [{ pts: xs.map(T => [T, R(Rc20, s.ac, T) * 1e3]), cls: "s2" }, ...(isFinite(Ra20) ? [{ pts: xs.map(T => [T, R(Ra20, s.aa, T) * 1e3]), cls: "s0" }] : []), { pts: xs.map(T => [T, par(R(Rc20, s.ac, T), R(Ra20, s.aa, T)) * 1e3]), cls: "s1" }], vl: [{ x: 20, label: "20 °C" }], marks: [{ x: s.T, y: Rg * 1e3 }], xf: v => v + " °C", yf: v => num(v, 3) + " mΩ" });
      const d = s.a === .6 && s.b === .2 && s.l === 1 && s.kc === 56 && s.ka === 62.5;
      $("#u31-k").innerHTML = "Kurzlösung: R_Cu = 15,79 mΩ, R_Ag = 18,19 mΩ; bei 100 °C 20,72 / 23,72 mΩ; R_ges = 8,45 mΩ (20 °C) bzw. 11,06 mΩ (100 °C). " + ok(d && near(Rc20, 15.79e-3) && near(Ra20, 18.19e-3) && near(par(Rc20, Ra20), 8.45e-3));
    });
  })();

  /* ===== 3.2 ===== */
  (() => {
    const svg = $("#u32-sch");
    controls($("#u32-c"), [
      { k: "I", label: "Strom I", min: 0, max: 50, step: .5, val: 10, unit: "A" },
      { k: "k1", label: "κ₁", min: 5, max: 8, step: .01, val: 5.6e7, unit: "S/m", log: 1 },
      { k: "k2", label: "κ₂", min: 5, max: 8, step: .01, val: 1e6, unit: "S/m", log: 1 },
      { k: "l1", type: "number", label: "l₁", val: 50, unit: "cm", scale: 1e-2 }, { k: "l2", type: "number", label: "l₂", val: 30, unit: "cm", scale: 1e-2 },
      { k: "b", type: "number", label: "b", val: 2, unit: "mm", scale: 1e-3 }, { k: "h", type: "number", label: "h", val: 1, unit: "mm", scale: 1e-3 }
    ], s => {
      const A = s.b * s.h, J = s.I / A, E1 = J / s.k1, E2 = J / s.k2, U1 = E1 * s.l1, U2 = E2 * s.l2, U = U1 + U2, R1 = s.l1 / (s.k1 * A), R2 = s.l2 / (s.k2 * A);
      const L = s.l1 + s.l2, X = x => 50 + x / L * 360, xm = X(s.l1);
      const shade = k => 0.12 + 0.5 * (1 - (Math.log10(k) - 5) / 3);
      let g = `<rect x="50" y="60" width="${xm - 50}" height="70" fill="var(--illu-spannung)" opacity="${shade(s.k1)}"/><rect x="${xm}" y="60" width="${410 - xm}" height="70" fill="var(--illu-spannung)" opacity="${shade(s.k2)}"/>`;
      g += `<rect x="50" y="60" width="360" height="70" fill="none" stroke="var(--ink)" stroke-width="1.5"/><line class="aux" x1="${xm}" y1="52" x2="${xm}" y2="138"/>`;
      g += `<line class="plate" x1="46" y1="56" x2="46" y2="134" stroke-width="6"/><line class="plate" x1="414" y1="56" x2="414" y2="134" stroke-width="6"/>`;
      for (let i = 0; i < 3; i++) { const y = 78 + i * 17; g += SC.arr(70, y, 120, y, "", 0, 0, "ia") + SC.arr(xm + 15, y, xm + 65, y, "", 0, 0, "ia"); }
      g += SC.txt((50 + xm) / 2, 50, "(1) κ₁", "sm", "middle") + SC.txt((xm + 410) / 2, 50, "(2) κ₂", "sm", "middle") + SC.txt(16, 98, "I →", "sm") + SC.txt(420, 98, "→ I", "sm");
      g += SC.arr(55, 160, xm - 5, 160, "U_1", (50 + xm) / 2 - 8, 180) + SC.arr(xm + 5, 160, 405, 160, "U_2", (xm + 410) / 2 - 8, 180) + SC.txt(230, 196, "orange Pfeile: J ist in beiden Bereichen gleich", "sm", "middle");
      svg.innerHTML = g;
      tiles($("#u32-t"), [["J", fmt(J, "A/m²", 3)], ["U₁₂", fmt(U, "V", 4)], ["R₁₂", fmt(U / s.I || R1 + R2, "Ω", 4)]]);
      plot($("#u32-p"), { x: [0, L * 100], y: [0, U * 1.1 || 1], series: [{ pts: [[0, U], [s.l1 * 100, U2], [L * 100, 0]] }], vl: [{ x: s.l1 * 100, label: "Grenzfläche" }], xf: v => num(v, 3) + " cm", yf: v => fmt(v, "V", 2) });
      plot($("#u32-q"), { x: [0, L * 100], y: [0, Math.max(E1, E2) * 1.15 || 1], series: [{ pts: [[0, E1], [s.l1 * 100, E1], [s.l1 * 100, E2], [L * 100, E2]], cls: "s2" }], xf: v => num(v, 3) + " cm", yf: v => fmt(v, "V/m", 2) });
      rows($("#u32-r"), [["Bereich 1", fmt(E1, "V/m", 3), fmt(U1, "V", 3), fmt(R1, "Ω", 3), fmt(R1 * s.I * s.I, "W", 3)], ["Bereich 2", fmt(E2, "V/m", 3), fmt(U2, "V", 3), fmt(R2, "Ω", 3), fmt(R2 * s.I * s.I, "W", 3)]], ["", "E", "U", "R", "P"]);
      $("#u32-k").innerHTML = "Kurzlösung (symbolisch): J = I/(bh), E_i = I/(κ_ibh), U₁₂ = I/(bh)·(l₁/κ₁ + l₂/κ₂), R₁₂ = l₁/(κ₁bh) + l₂/(κ₂bh), P_i = l_i/(κ_ibh)·I². Die Tabelle wertet sie mit Beispielwerten aus.";
    });
  })();

  /* ===== 3.3 ===== */
  (() => {
    const svg = $("#u33-sch");
    controls($("#u33-c"), [
      { k: "c", label: "Abstand c", min: 1, max: 30, step: .5, val: 10, unit: "m" },
      { k: "s", label: "Schrittweite s", min: .1, max: 1.5, step: .05, val: .75, unit: "m" },
      { k: "I", label: "Blitzstrom I", min: .1, max: 50, step: .1, val: 1, show: v => num(v, 3) + " kA" },
      { k: "k", label: "κ_E", min: -5, max: -1, step: .01, val: 1e-4, show: v => fmt(v, "S/m", 2), log: 1 },
      { k: "r0", label: "Erderradius r₀", min: .2, max: 2, step: .1, val: .5, unit: "m" }
    ], s => {
      const I = s.I * 1e3, phi = r => I / (2 * Math.PI * s.k * Math.max(r, s.r0)), E = r => I / (2 * Math.PI * s.k * r * r);
      const ra = s.c - s.s / 2, rb = s.c + s.s / 2, U = phi(ra) - phi(rb), Uap = E(s.c) * s.s;
      const rmax = Math.max(15, s.c * 1.6), S = 390 / rmax, X = r => 50 + r * S, ys = 110;
      let g = `<rect class="soil" x="10" y="${ys}" width="440" height="135"/>`;
      for (let i = 1; i <= 4; i++) { const r = rmax * i / 4.5; g += `<path class="aux" d="M${X(-r)},${ys} A${r * S},${r * S} 0 0 0 ${X(r)},${ys}"/>`; }
      for (let i = 0; i <= 6; i++) { const a = Math.PI * i / 6 * 0.5, len = Math.min(130, rmax * S); g += SC.arr(X(0) + Math.cos(a) * (s.r0 * S + 4), ys + Math.sin(a) * (s.r0 * S + 4), X(0) + Math.cos(a) * len, ys + Math.sin(a) * len, "", 0, 0, "ia"); }
      g += `<path class="elec" d="M${X(-s.r0)},${ys} A${s.r0 * S},${s.r0 * S} 0 0 0 ${X(s.r0)},${ys} Z"/><rect class="elec" x="${X(0) - 3}" y="20" width="6" height="${ys - 20}"/>`;
      g += `<line x1="10" y1="${ys}" x2="450" y2="${ys}" stroke="var(--ink)" stroke-width="1.5"/>`;
      const fa = X(ra), fb = X(rb), hx = (fa + fb) / 2;
      g += `<g stroke="var(--ink)" stroke-width="2" fill="none"><circle cx="${hx}" cy="44" r="8"/><line x1="${hx}" y1="52" x2="${hx}" y2="80"/><line x1="${hx}" y1="80" x2="${fa}" y2="${ys}"/><line x1="${hx}" y1="80" x2="${fb}" y2="${ys}"/><line x1="${hx - 12}" y1="62" x2="${hx + 12}" y2="62"/></g>`;
      g += SC.txt(X(0) + 10, 34, "I", "sm") + SC.txt(X(0) - 6, ys + 4 - 12, "", "sm") + SC.txt(fb + 8, ys - 6, `s = ${num(s.s, 3)} m`, "sm") + SC.txt(20, ys + 128, "radiale Stromlinien, gestrichelt: Äquipotentialflächen", "sm");
      svg.innerHTML = g;
      const danger = U > 50;
      tiles($("#u33-t"), [["Schrittspannung U", fmt(U, "V", 3)], ["Näherung E(c)·s", fmt(Uap, "V", 3)], ["Gefahr", `<span class="pill ${danger ? "bad" : "ok"}">${danger ? "> 50 V" : "≤ 50 V"}</span>`]]);
      const rs = lin(s.r0, rmax, 200);
      plot($("#u33-p"), { x: [0, rmax], y: [0, phi(s.r0) / 1e3 * 1.05], series: [{ pts: [[0, phi(s.r0) / 1e3], ...rs.map(r => [r, phi(r) / 1e3])] }], marks: [{ x: ra, y: phi(ra) / 1e3 }, { x: rb, y: phi(rb) / 1e3, cls: "mk2" }], vl: [{ x: s.c, label: "c" }], xf: v => num(v, 3) + " m", yf: v => fmt(v * 1e3, "V", 2) });
      rows($("#u33-r"), [["J(c) = I/(2πc²)", fmt(I / (2 * Math.PI * s.c * s.c), "A/m²", 3)], ["E(c) = J/κ_E", fmt(E(s.c), "V/m", 3)], ["φ am vorderen Fuß", fmt(phi(ra), "V", 4)], ["φ am hinteren Fuß", fmt(phi(rb), "V", 4)], ["Erderspannung φ(r₀)", fmt(phi(s.r0), "V", 3)]]);
      const d = s.c === 10 && s.s === .75 && s.I === 1 && near(s.k, 1e-4, 1e-6);
      $("#u33-k").innerHTML = "Kurzlösung: U = I/(2πκ_E)·s/(c² − s²/4), d) U ≈ 12 kV. " + ok(d && Math.abs(U - 11950) < 100);
    });
  })();

  /* ===== 3.4 ===== */
  (() => {
    const svg = $("#u34-sch");
    controls($("#u34-c"), [
      { k: "a", label: "Länge a", min: 1, max: 300, step: 1, val: 120, unit: "m" },
      { k: "r0", label: "Radius r₀", min: .5, max: 10, step: .1, val: 3, show: v => num(v, 3) + " mm" },
      { k: "I", label: "Strom I", min: 0, max: 100, step: 1, val: 10, unit: "A" },
      { k: "rho", type: "number", label: "ρ₀", val: 0.314, unit: "Ωmm²/m" }
    ], s => {
      const A = Math.PI * s.r0 * s.r0, J = s.I / A, E0 = s.rho * J, U = 0.75 * s.a * s.rho * J, R = 0.75 * s.a * s.rho / A, a1 = 4 * A / (3 * s.rho);
      let g = `<defs><linearGradient id="u34g" x1="0" x2="1"><stop offset="0" stop-color="var(--illu-spannung)" stop-opacity=".55"/><stop offset="1" stop-color="var(--illu-spannung)" stop-opacity=".18"/></linearGradient></defs>`;
      g += `<rect x="60" y="40" width="340" height="56" rx="6" fill="url(#u34g)" stroke="var(--ink)" stroke-width="1.5"/><line class="plate" x1="56" y1="36" x2="56" y2="100" stroke-width="6"/><line class="plate" x1="404" y1="36" x2="404" y2="100" stroke-width="6"/>`;
      for (let i = 0; i < 3; i++) g += SC.arr(110 + i * 100, 68, 160 + i * 100, 68, "", 0, 0, "ia");
      g += SC.txt(60, 118, "x = 0: ρ = ρ₀", "sm") + SC.txt(400, 118, "x = a: ρ = ρ₀/2", "sm", "end") + SC.txt(230, 136, "dunkler = größerer spezifischer Widerstand", "sm", "middle") + SC.txt(20, 72, "I", "sm") + SC.txt(432, 72, "I", "sm");
      svg.innerHTML = g;
      tiles($("#u34-t"), [["J", fmt(J * 1e6, "A/m²", 3)], ["U", fmt(U, "V", 4)], ["R", fmt(R, "Ω", 4)]]);
      const xs = lin(0, s.a, 100);
      plot($("#u34-p"), { x: [0, s.a], y: [0, 1.05], series: [{ pts: xs.map(x => [x, 1 - x / (2 * s.a)]), cls: "s2" }, { pts: xs.map(x => [x, (x - x * x / (4 * s.a)) / (0.75 * s.a)]), cls: "s0" }], hl: [{ y: 0.5, label: "ρ₀/2" }], xf: v => num(v, 3) + " m", yf: v => num(v, 3) });
      rows($("#u34-r"), [["E(0) = ρ₀J", fmt(E0, "V/m", 3)], ["E(a) = ρ₀J/2", fmt(E0 / 2, "V/m", 3)], ["Querschnitt πr₀²", num(A, 4) + " mm²"], ["a für R = 1 Ω: 4πr₀²/(3ρ₀)", fmt(a1, "m", 4)]]);
      const d = s.r0 === 3 && s.rho === 0.314;
      $("#u34-k").innerHTML = "Kurzlösung: J = I/(πr₀²), E(x) = ρ₀(1 − x/2a)·I/(πr₀²), U = ¾·aρ₀I/(πr₀²), R = ¾·aρ₀/(πr₀²), e) a = 120 m. " + ok(d && Math.abs(a1 - 120) < 0.5);
    });
  })();
  });
}());
