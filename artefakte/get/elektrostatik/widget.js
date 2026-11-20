/* Simulationen und interaktive Schaltbilder für „Kapitel 2 (Elektrostatik)“, aus der Lernvorlage übernommen.
   Nutzt die gemeinsamen Bausteine (static/js/get-bausteine.js); Farben nur über CSS-Klassen mit Tokens. */
(function () {
  'use strict';
  GET.bereit(function () {
  const K = 9e9;
  const ok = b => b ? "<b>✓ stimmt mit der Kurzlösung überein</b>" : "Werte verändert: Kurzlösung gilt für die Ausgangswerte.";
  const near = (a, b, t = 0.01) => Math.abs(a - b) <= t * Math.max(Math.abs(b), 1e-30);
  function vec(x, y, ex, ey, len, cls, lab) { const n = Math.hypot(ex, ey); if (n === 0) return ""; return SC.arr(x, y, x + ex / n * len, y - ey / n * len, lab, x + ex / n * len + 6, y - ey / n * len - 4, cls); }
  function charge(x, y, q, lab) { return `<circle class="${q >= 0 ? "pos" : "neg"}" cx="${x}" cy="${y}" r="11"/><text x="${x}" y="${y + 5}" text-anchor="middle" class="ladung">${q >= 0 ? "+" : "−"}</text><text x="${x - 16}" y="${y - 14}">${sub(lab)}</text>`; }

  /* ===== 2.1 ===== */
  (() => {
    const svg = $("#u21-sch"), O = [100, 250], S = 45, P = (x, y) => [O[0] + x * S, O[1] - y * S];
    controls($("#u21-c"), [
      { k: "px", label: "P: x in a", min: -1.5, max: 7, step: .25, val: 4, show: v => num(v, 3) + " a" },
      { k: "py", label: "P: y in a", min: -1, max: 5, step: .25, val: 0, show: v => num(v, 3) + " a" },
      { k: "q1", label: "Q₁ in 10⁻¹⁶ As", min: -20, max: 20, step: .1, val: 1.6, show: v => num(v, 3) },
      { k: "q2", label: "Q₂ in 10⁻¹⁶ As", min: -20, max: 20, step: .5, val: 12.5, show: v => num(v, 3) },
      { k: "er", label: "ε_r", min: 1, max: 10, step: .1, val: 1, show: v => num(v, 3) }
    ], s => {
      const a = 0.1, Q1 = s.q1 * 1e-16, Q2 = s.q2 * 1e-16;
      const f = (Q, cx, cy) => { const dx = (s.px - cx) * a, dy = (s.py - cy) * a, r = Math.hypot(dx, dy); if (r < 1e-9) return [NaN, NaN]; const E = K * Q / (s.er * r * r); return [E * dx / r, E * dy / r]; };
      const E1 = f(Q1, 0, 0), E2 = f(Q2, 0, 3), Er = [E1[0] + E2[0], E1[1] + E2[1]];
      const m = Math.max(Math.hypot(...E1), Math.hypot(...E2), Math.hypot(...Er)) || 1, L = v => 120 * Math.hypot(...v) / m;
      let g = "";
      for (let i = -2; i <= 7; i++) g += `<line class="grid" x1="${P(i, 0)[0]}" y1="10" x2="${P(i, 0)[0]}" y2="310"/>`;
      for (let j = -1; j <= 5; j++) g += `<line class="grid" x1="0" y1="${P(0, j)[1]}" x2="460" y2="${P(0, j)[1]}"/>`;
      const [px, py] = P(s.px, s.py);
      g += `<line class="aux" x1="${P(0, 0)[0]}" y1="${P(0, 0)[1]}" x2="${px}" y2="${py}"/><line class="aux" x1="${P(0, 3)[0]}" y1="${P(0, 3)[1]}" x2="${px}" y2="${py}"/>`;
      const e1 = [E1[0] / m * 120, E1[1] / m * 120], e2 = [E2[0] / m * 120, E2[1] / m * 120];
      g += `<line class="aux" x1="${px + e1[0]}" y1="${py - e1[1]}" x2="${px + e1[0] + e2[0]}" y2="${py - e1[1] - e2[1]}"/><line class="aux" x1="${px + e2[0]}" y1="${py - e2[1]}" x2="${px + e1[0] + e2[0]}" y2="${py - e1[1] - e2[1]}"/>`;
      g += charge(...P(0, 0), Q1, "Q_1") + charge(...P(0, 3), Q2, "Q_2");
      g += vec(px, py, ...E1, L(E1), "vec1", "E_{1P}") + vec(px, py, ...E2, L(E2), "vec2", "E_{2P}") + vec(px, py, ...Er, L(Er), "vecr", "E_{res}");
      g += `<circle class="dot" cx="${px}" cy="${py}" r="4"/><text x="${px - 6}" y="${py + 20}">P</text><text class="sm" x="${P(1, 0)[0] - 4}" y="${O[1] + 16}">1a</text><text class="sm" x="${O[0] - 24}" y="${P(0, 1)[1] + 4}">1a</text>`;
      svg.innerHTML = g;
      const u = v => fmt(v, "V/m", 3);
      tiles($("#u21-t"), [["|E_res|", u(Math.hypot(...Er))], ["Richtung", num(Math.atan2(Er[1], Er[0]) * 180 / Math.PI, 3) + "°"]]);
      rows($("#u21-r"), [["E₁P", u(E1[0]), u(E1[1])], ["E₂P", u(E2[0]), u(E2[1])], ["E_res", u(Er[0]), u(Er[1])]], ["", "x-Komponente", "y-Komponente"]);
      const d = s.px === 4 && s.py === 0 && s.q1 === 1.6 && s.q2 === 12.5 && s.er === 1;
      $("#u21-k").innerHTML = "Kurzlösung: E₁P = 9 µV/m·e_x, E₂P = (36 e_x − 27 e_y) µV/m, E_res = (45 e_x − 27 e_y) µV/m. " + ok(d && near(Er[0], 45e-6) && near(Er[1], -27e-6));
    });
    controls($("#u21-ca"), [
      { k: "F", type: "number", label: "F₁", val: 3.6, unit: "N" }, { k: "r", type: "number", label: "r", val: 1, unit: "m" },
      { k: "Q1", type: "number", label: "Q₁", val: 20, unit: "µC", scale: 1e-6 }, { k: "Q2", type: "number", label: "Q₂", val: 20, unit: "µC", scale: 1e-6 }
    ], s => {
      const k = s.F * s.r * s.r / (s.Q1 * s.Q2);
      rows($("#u21-ra"), [["k_C = F·r²/(Q₁Q₂)", num(k / 1e10, 4) + "·10¹⁰ Nm²/C²"], ["daraus ε₀ = 1/(4πk_C)", fmt(1 / (4 * Math.PI * k), "F/m")], ["Feld von Q₁ am Ort von Q₂: E = F/Q₂", fmt(s.F / s.Q2, "V/m")]]);
    });
  })();

  /* ===== 2.2 ===== */
  (() => {
    const svg = $("#u22-sch"), Ox = 240, Oy = 230, S = 30, P = (x, y) => [Ox + x * S, Oy - y * S];
    controls($("#u22-c"), [
      { k: "q1", label: "q₁ in nC", min: -10, max: 10, step: .01, val: 5.04, show: v => num(v, 3) },
      { k: "q2", label: "q₂ in nC", min: -10, max: 10, step: .01, val: 5.04, show: v => num(v, 3) },
      { k: "px", label: "P: x in cm", min: -7, max: 7, step: .5, val: -1, show: v => num(v, 3) + " cm" },
      { k: "py", label: "P: y in cm", min: -1, max: 7, step: .5, val: 4, show: v => num(v, 3) + " cm" },
      { k: "q3", label: "q₃ in nC", min: -20, max: 20, step: .5, val: -10, show: v => num(v, 3) },
      { k: "d", label: "Durchmesser d", min: .2, max: 3, step: .1, val: 1, show: v => num(v, 2) + " cm" }
    ], s => {
      const c = 0.05, q1 = s.q1 * 1e-9, q2 = s.q2 * 1e-9, dd = s.d / 100;
      const Ef = (q, cx, x, y) => { const dx = x - cx, r = Math.hypot(dx, y); const E = K * q / (r * r); return [E * dx / r, E * y / r]; };
      const x = s.px / 100, y = s.py / 100, E1 = Ef(q1, -c, x, y), E2 = Ef(q2, c, x, y), Er = [E1[0] + E2[0], E1[1] + E2[1]], F = Math.abs(s.q3 * 1e-9) * Math.hypot(...Er);
      const m = Math.max(Math.hypot(...E1), Math.hypot(...E2), Math.hypot(...Er)) || 1, L = v => 72 * Math.hypot(...v) / m;
      let g = `<line class="grid" x1="10" y1="${Oy}" x2="470" y2="${Oy}"/><line class="grid" x1="${Ox}" y1="10" x2="${Ox}" y2="290"/>`;
      for (let i = -7; i <= 7; i++) g += `<line class="grid" x1="${P(i, 0)[0]}" y1="${Oy - 3}" x2="${P(i, 0)[0]}" y2="${Oy + 3}"/>`;
      g += `<text class="sm" x="462" y="${Oy - 6}">x</text><text class="sm" x="${Ox + 6}" y="20">y</text>`;
      const rp = Math.max(6, s.d / 2 * S);
      g += `<circle class="${q1 >= 0 ? "pos" : "neg"}" cx="${P(-5, 0)[0]}" cy="${Oy}" r="${rp}"/><circle class="${q2 >= 0 ? "pos" : "neg"}" cx="${P(5, 0)[0]}" cy="${Oy}" r="${rp}"/>`;
      g += `<text x="${P(-5, 0)[0] - 8}" y="${Oy + 30}">${sub("q_1")}</text><text x="${P(5, 0)[0] - 8}" y="${Oy + 30}">${sub("q_2")}</text>`;
      const [px, py] = P(s.px, s.py);
      g += `<line class="aux" x1="${P(-5, 0)[0]}" y1="${Oy}" x2="${px}" y2="${py}"/><line class="aux" x1="${P(5, 0)[0]}" y1="${Oy}" x2="${px}" y2="${py}"/>`;
      g += vec(px, py, ...E1, L(E1), "vec1", "E_1") + vec(px, py, ...E2, L(E2), "vec2", "E_2") + vec(px, py, ...Er, L(Er), "vecr", "E_{res}");
      if (s.q3 !== 0) g += vec(px, py, ...(s.q3 < 0 ? [-Er[0], -Er[1]] : Er), 50, "vecf", "F");
      g += `<circle class="dot" cx="${px}" cy="${py}" r="4"/><text x="${px + 8}" y="${py + 18}">P</text>`;
      svg.innerHTML = g;
      tiles($("#u22-t"), [["|E_res| in P", fmt(Math.hypot(...Er) / 100, "V/cm", 3)], ["|F| auf q₃", fmt(F, "N", 3)]]);
      const xm = c * 100 - s.d / 2, xs = lin(-xm, xm, 200), Ex = X => { const xx = X / 100; return K * (q1 / ((xx + c) ** 2) - q2 / ((xx - c) ** 2)) / 1e5; };
      plot($("#u22-p"), { x: [-xm, xm], y: [-6, 6], series: [{ pts: xs.map(X => [X, Ex(X)]) }], marks: [0, 2, 3, 4, -2, -3, -4].filter(v => Math.abs(v) <= xm).map(v => ({ x: v, y: Ex(v), cls: "mk2" })), xf: v => num(v, 2) + " cm", yf: v => num(v, 2) });
      rows($("#u22-r"), [0, 2, 3, 4].map(v => [`x = ±${v} cm`, v === 0 ? num(Ex(0), 4) : `${num(Ex(v), 4)} / ${num(Ex(-v), 4)}`]), ["Stelle", "E(x) in kV/cm"]);
      const d = s.q1 === 5.04 && s.q2 === 5.04 && s.px === -1 && s.py === 4 && s.q3 === -10;
      $("#u22-k").innerHTML = "Kurzlösung: E = 0 / ∓0,4114 / ∓1,0631 / ∓4,48 kV/cm, E_res = 151,2 V/cm, F = 151,2 µN. " + ok(d && Math.abs(Math.hypot(...Er) / 100 - 151.2) < 1 && near(Ex(2), -0.4114));
    });
  })();

  /* ===== 2.3 ===== */
  (() => {
    const svg = $("#u23-sch");
    controls($("#u23-c"), [
      { k: "h", label: "Füllhöhe h in % von b", min: 0, max: 100, step: 1, val: 40, show: v => v + " %" },
      { k: "er", label: "ε_r der Flüssigkeit", min: 1, max: 10, step: .1, val: 3, show: v => num(v, 3) },
      { k: "U", type: "number", label: "U", val: 100, unit: "V" }, { k: "a", type: "number", label: "a (Tiefe)", val: 10, unit: "cm", scale: 1e-2 },
      { k: "b", type: "number", label: "b (Höhe)", val: 20, unit: "cm", scale: 1e-2 }, { k: "d", type: "number", label: "d", val: 1, unit: "cm", scale: 1e-2 }
    ], s => {
      const e0 = 8.854e-12, h = s.h / 100 * s.b, E = s.U / s.d, D1 = e0 * s.er * E, D2 = e0 * E, C = e0 * s.a / s.d * ((s.er - 1) * h + s.b), C0 = e0 * s.a * s.b / s.d;
      const x0 = 160, x1 = 300, zt = 60, zb = 280, zh = zb - (zb - zt) * s.h / 100;
      let g = `<rect x="60" y="${zh}" width="340" height="${zb - zh}" class="diel"/><line class="aux" x1="60" y1="${zh}" x2="400" y2="${zh}"/>`;
      g += `<line class="plate" x1="${x0}" y1="${zt}" x2="${x0}" y2="${zb}"/><line class="plate" x1="${x1}" y1="${zt}" x2="${x1}" y2="${zb}"/>`;
      g += SC.w([x0, zt], [x0, 30], [214, 30]) + SC.V(230, 30, "h", "U", "", 222, 14) + SC.w([246, 30], [x1, 30], [x1, zt]);
      const nA = 3, nD = Math.min(12, Math.round(3 * s.er));
      const lines = (n, y0, y1) => { let o = ""; if (y1 - y0 < 8) return o; for (let i = 0; i < n; i++) { const y = y0 + (i + .5) * (y1 - y0) / n; o += SC.arr(x0 + 8, y, x1 - 8, y, "", 0, 0, "ua"); } return o; };
      g += lines(nA, zt, zh) + lines(nD, zh, zb);
      g += SC.txt(312, (zt + zh) / 2 - 4, "Luft", "sm") + SC.txt(312, (zt + zh) / 2 + 12, "D₂ = ε₀E", "sm") + SC.txt(312, (zh + zb) / 2 - 4, "Flüssigkeit", "sm") + SC.txt(312, (zh + zb) / 2 + 12, "D₁ = ε₀ε_rE", "sm");
      g += `<line class="aux" x1="120" y1="${zh}" x2="120" y2="${zb}"/>` + SC.txt(102, (zh + zb) / 2 + 4, "h", "sm") + SC.txt(x0 - 4, zb + 18, "0", "sm") + SC.txt(x1 - 4, zb + 18, "d", "sm");
      svg.innerHTML = g;
      tiles($("#u23-t"), [["E (beide Bereiche)", fmt(E, "V/m", 3)], ["C", fmt(C, "F", 4)], ["C / C_leer", num(C / C0, 3)]]);
      rows($("#u23-r"), [["D₁ (Flüssigkeit)", fmt(D1, "C/m²", 3)], ["D₂ (Luft)", fmt(D2, "C/m²", 3)], ["Teilkapazität Flüssigkeit C₁", fmt(e0 * s.er * s.a * h / s.d, "F")], ["Teilkapazität Luft C₂", fmt(e0 * s.a * (s.b - h) / s.d, "F")], ["Ladung Q = C·U", fmt(C * s.U, "C")]]);
      const xs = lin(0, 100, 2);
      plot($("#u23-p"), { x: [0, 100], y: [0, e0 * s.a * s.b * s.er / s.d * 1.1 * 1e12], series: [{ pts: xs.map(p => [p, e0 * s.a / s.d * ((s.er - 1) * p / 100 * s.b + s.b) * 1e12]) }], marks: [{ x: s.h, y: C * 1e12 }], xf: v => v + " %", yf: v => num(v, 3) + " pF" });
      $("#u23-k").innerHTML = "Kurzlösung: D₁ = ε₀ε_r U/d, D₂ = ε₀ U/d, C = ε₀a/d·[(ε_r − 1)h + b]. Die Tabelle wertet genau diese Formeln aus.";
    });
  })();

  /* ===== 2.4 ===== */
  (() => {
    const svg = $("#u24-sch");
    let v = {}, sp;
    let g = SC.term(60, 40, "A", -18, 5) + SC.term(60, 330, "B", -18, 5) + SC.arr(90, 55, 90, 315, "U_{AB}", 98, 190);
    g += SC.w([64, 40], [430, 40], [430, 271]) + SC.w([64, 330], [430, 330], [430, 289]);
    g += SC.w([255, 40], [255, 91]) + SC.C(255, 95, "v", "C_1", "u24-C1") + SC.w([255, 99], [255, 150], [345, 150]);
    g += SC.w([345, 40], [345, 91]) + SC.C(345, 95, "v", "C_2", "u24-C2") + SC.w([345, 99], [345, 150]);
    g += SC.w([345, 150], [386, 150]) + SC.C(390, 150, "h", "C_3", "u24-C3") + SC.w([394, 150], [430, 150]);
    g += SC.w([345, 150], [345, 191]) + SC.C(345, 195, "v", "C_4", "u24-C4") + SC.w([345, 199], [345, 240]);
    g += SC.w([260, 240], [386, 240]) + SC.C(390, 240, "h", "C_5", "u24-C5") + SC.w([394, 240], [430, 240]);
    g += SC.w([260, 240], [260, 281]) + SC.C(260, 285, "v", "C_8", "u24-C8") + SC.w([260, 289], [260, 330]);
    g += SC.w([345, 240], [345, 281]) + SC.C(345, 285, "v", "C_7", "u24-C7") + SC.w([345, 289], [345, 330]);
    g += SC.C(430, 285, "v", "C_6", "u24-C6", 454, 280);
    g += [[255, 40], [345, 40], [345, 150], [430, 150], [345, 240], [430, 240], [260, 330], [345, 330]].map(p => SC.dot(...p)).join("");
    g += SC.txt(300, 166, "N1", "node") + SC.txt(300, 256, "N2", "node") + SC.txt(436, 110, "= A", "node");
    svg.innerHTML = g;
    const ser = (a, b) => a * b / (a + b), all = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"];
    const H = [[], ["C1", "C2", "C3"], ["C1", "C2", "C3", "C4"], ["C1", "C2", "C3", "C4", "C5"], ["C7", "C8"], ["C1", "C2", "C3", "C4", "C5", "C7", "C8"], all, all];
    const cf = x => fmt(x, "F", 4);
    const T = [
      () => "<b>Start.</b> Die rechte Leitung gehört zu A. Damit liegen C₁, C₂, C₃ zwischen A und N₁, C₅ zwischen A und N₂ und C₆ direkt zwischen A und B.",
      () => `<b>1.</b> C₁ ∥ C₂ ∥ C₃ (A–N₁): C₁₂₃ = ${cf(v.C123)}`,
      () => `<b>2.</b> Reihe mit C₄: C₁₂₃₄ = C₁₂₃·C₄/(C₁₂₃+C₄) = ${cf(v.C1234)}`,
      () => `<b>3.</b> Parallel C₅ (A–N₂): C_AN2 = ${cf(v.CAN)}`,
      () => `<b>4.</b> C₇ ∥ C₈ (N₂–B): C_N2B = ${cf(v.CNB)}`,
      () => `<b>5.</b> Reihe A–N₂–B: ${cf(v.Cs)}`,
      () => `<b>6.</b> Parallel C₆: <b>C_AB = ${cf(v.CAB)}</b> (= ${num(v.CAB / v.C1 * 15, 4)}/15 · C₁)`,
      () => `<b>7.</b> Spannungen rückwärts: U_AN2 = U_AB·C_N2B/(C_AN2 + C_N2B), dann Teiler im Zweig C₁₂₃–C₄. Tabelle unten.`
    ];
    function upd() {
      v.C123 = v.C1 + v.C2 + v.C3; v.C1234 = ser(v.C123, v.C4); v.CAN = v.C1234 + v.C5; v.CNB = v.C7 + v.C8; v.Cs = ser(v.CAN, v.CNB); v.CAB = v.Cs + v.C6;
      const U = v.U, UAN = U * v.CNB / (v.CAN + v.CNB), U4 = UAN * v.C123 / (v.C123 + v.C4), U1 = UAN - U4;
      const Us = [U1, U1, U1, U4, UAN, U, U - UAN, U - UAN], Cs = [v.C1, v.C2, v.C3, v.C4, v.C5, v.C6, v.C7, v.C8];
      tiles($("#u24-t"), [["C_AB", cf(v.CAB)], ["Gesamtladung", fmt(v.CAB * U, "C", 4)]]);
      rows($("#u24-r"), Us.map((u, i) => [`C${"₁₂₃₄₅₆₇₈"[i]}`, fmt(u, "V", 4), num(u / U * 15, 4) + "/15", fmt(u * Cs[i], "C", 3)]), ["", "U", "U/U_AB", "Q"]);
      const eq = Cs.every(c => c === Cs[0]);
      $("#u24-k").innerHTML = "Kurzlösung: C_AB = 29/15·C; U₁ = U₂ = U₃ = 2/15, U₄ = 6/15, U₅ = 8/15, U₆ = 1, U₇ = U₈ = 7/15 (· U_AB). " + ok(eq && near(v.CAB / v.C1, 29 / 15, 1e-9));
      if (sp) sp.refresh();
    }
    controls($("#u24-c"), [{ k: "U", type: "number", label: "U_AB", val: 15, unit: "V" }, ...all.map((c, i) => ({ k: c, type: "number", label: "C" + "₁₂₃₄₅₆₇₈"[i], val: 1, unit: "µF", scale: 1e-6 }))], s => { Object.assign(v, s); upd(); });
    sp = stepper($("#u24-s"), T, i => { const m = {}; all.forEach(c => m["u24-" + c] = H[i].includes(c) ? "hot" : ""); setCls(svg, m); });
  })();

  /* ===== 2.5 ===== */
  (() => {
    const svg = $("#u25-sch"), esb = $("#u25-e");
    controls($("#u25-c"), [
      { k: "n", label: "Anzahl Zellen", min: 1, max: 11, step: 1, val: 7, show: v => v },
      { k: "er", label: "ε_r", min: 1, max: 10, step: .1, val: 4, show: v => num(v, 3) },
      { k: "U", type: "number", label: "U", val: 10, unit: "V" }, { k: "a", type: "number", label: "a", val: 10, unit: "mm", scale: 1e-3 },
      { k: "l", type: "number", label: "l", val: 10, unit: "mm", scale: 1e-3 }, { k: "d", type: "number", label: "d", val: 0.1, unit: "mm", scale: 1e-3 }
    ], s => {
      const n = s.n, h = Math.min(36, 250 / n), y0 = 40, f = i => (i % 2 === 0 ? 1 : s.er);
      let g = "";
      for (let i = 0; i < n; i++) { const y = y0 + i * h; if (i % 2 === 1) g += `<rect class="diel" x="130" y="${y}" width="200" height="${h}"/>`; g += SC.txt(230, y + h / 2 + 4, i % 2 ? "ε" : "ε₀", "sm", "middle"); }
      let qs = [];
      for (let i = 0; i <= n; i++) {
        const y = y0 + i * h, left = i % 2 === 0;
        g += left ? `<line class="plate" x1="70" y1="${y}" x2="330" y2="${y}"/>` : `<line class="plate" x1="130" y1="${y}" x2="390" y2="${y}"/>`;
        const q = (left ? 1 : -1) * ((i > 0 ? f(i - 1) : 0) + (i < n ? f(i) : 0)); qs.push(q);
        g += `<text class="pl" x="${left ? 20 : 398}" y="${y + 4}" text-anchor="${left ? "start" : "start"}">${q > 0 ? "+" : "−"}${num(Math.abs(q), 3)}</text>`;
      }
      const yN = y0 + n * h, lastLeft = n % 2 === 0;
      g += SC.w([70, y0], [70, lastLeft ? yN : y0 + (n - 1) * h], [70, 320], [214, 320]) + SC.V(230, 320, "h", "U", "", 224, 306) + SC.w([246, 320], [390, 320], [390, y0 + h]);
      g += SC.txt(60, 24, "Ladung in C_LU", "sm");
      svg.innerHTML = g;
      const CL = 8.854e-12 * s.a * s.l / s.d, nA = Math.ceil(n / 2), nD = Math.floor(n / 2), Cg = CL * (nA + nD * s.er);
      tiles($("#u25-t"), [["C_ges / C_L", `${nA} + ${nD}·ε_r = ${num(nA + nD * s.er, 4)}`], ["C_ges", fmt(Cg, "F", 4)]]);
      let e = SC.w([20, 20], [440, 20]) + SC.w([20, 110], [440, 110]); const dx = 420 / n;
      for (let i = 0; i < n; i++) { const x = 30 + dx * (i + .5); e += SC.w([x, 20], [x, 61]) + SC.C(x, 65, "v", i % 2 ? "C_D" : "C_L", "", x + 16, 70) + SC.w([x, 69], [x, 110]); }
      e = e.replace(/text-anchor="end"/g, 'text-anchor="start"');
      esb.innerHTML = e;
      rows($("#u25-r"), [["C_L = ε₀al/d", fmt(CL, "F", 4)], ["äußere Platten", `±C_L·U = ±${fmt(CL * s.U, "C", 3)}`], ["innere Platten", `±C_L(1+ε_r)U = ±${fmt(CL * (1 + s.er) * s.U, "C", 3)}`], ["Summe aller Plattenladungen", num(qs.reduce((a, b) => a + b, 0), 3) + " (muss 0 sein)"]]);
      $("#u25-k").innerHTML = "Kurzlösung: C_ges = ε₀al/d·(4 + 3ε_r), innere Platten ±C_L(1+ε_r)U, außen ±C_LU. " + ok(n === 7);
    });
  })();
  });
}());
