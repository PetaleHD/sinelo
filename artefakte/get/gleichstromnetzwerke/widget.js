/* Simulationen und interaktive Schaltbilder für „Kapitel 1 (Gleichstromnetzwerke)“, aus der Lernvorlage übernommen.
   Nutzt die gemeinsamen Bausteine (static/js/get-bausteine.js); Farben nur über CSS-Klassen mit Tokens. */
(function () {
  'use strict';
  GET.bereit(function () {
  const ok = b => b ? "<b>✓ stimmt mit der Kurzlösung überein</b>" : "Werte verändert: Kurzlösung gilt für die Ausgangswerte.";
  const near = (a, b, t = 0.006) => Math.abs(a - b) <= t * Math.max(Math.abs(b), 1e-12);

  /* ===== 1.1 ===== */
  (() => {
    const svg = $("#u11-sch");
    function draw(m) {
      let s = "";
      if (m === "c") s += SC.short([50, 110], [50, 270]) + SC.txt(58, 196, "Kurzschluss", "sm");
      else s += SC.w([50, 174], [50, 110]) + SC.w([50, 206], [50, 270]) + (m === "a" ? SC.V(50, 190, "v", "", "u11-src") + SC.arr(24, 176, 24, 206, "U_q", 2, 166) : SC.M(50, 190, "Ω", "u11-src"));
      s += SC.w([50, 110], [230, 110]) + SC.w([50, 270], [400, 270]);
      s += SC.w([230, 110], [230, 85]) + SC.R(230, 60, "v", "R_1", "u11-R1") + SC.w([230, 35], [230, 30], [400, 30], [400, 270]);
      s += SC.w([230, 110], [290, 110]) + SC.R(315, 110, "h", "R_3", "u11-R3") + SC.w([340, 110], [400, 110]);
      s += SC.w([230, 110], [230, 135]) + SC.R(230, 160, "v", "R_2", "u11-R2") + SC.w([230, 185], [230, 210]);
      s += SC.w([140, 210], [290, 210]) + SC.R(315, 210, "h", "R_4", "u11-R4") + SC.w([340, 210], [400, 210]);
      if (m !== "b") s += SC.w([140, 210], [140, 225]) + SC.w([140, 255], [140, 270]) + SC.M(140, 240, m === "a" ? "V" : "Ω", "u11-m");
      if (m === "a") s += SC.arr(172, 218, 172, 262, "U_2", 178, 246);
      s += SC.term(140, 110, "1") + SC.term(140, 210, "2", -16, -6) + SC.term(140, 270, "0", -4, 20);
      s += [[230, 110], [230, 210], [400, 110], [400, 210]].map(p => SC.dot(...p)).join("");
      s += SC.txt(250, 292, "rechte Leitung ≙ Knoten 0");
      svg.innerHTML = s;
      setCls(svg, m === "a" ? { "u11-R2": "hot", "u11-R4": "hot", "u11-R1": "side", "u11-R3": "side" }
        : m === "b" ? { "u11-R1": "hot", "u11-R2": "hot", "u11-R3": "hot", "u11-R4": "hot" }
        : { "u11-R2": "hot", "u11-R4": "hot", "u11-R1": "dead", "u11-R3": "dead" });
    }
    controls($("#u11-c"), [
      { k: "m", type: "seg", label: "Teilaufgabe", val: "a", options: [["a", "a) U₂ messen"], ["b", "b) Ohmmeter an 1–0"], ["c", "c) Kurzschluss, Ohmmeter an 2–0"]] },
      { k: "Uq", label: "U_q", min: 0, max: 30, step: .5, val: 10, unit: "V" },
      { k: "R1", label: "R₁", min: 1.5, max: 5, step: .01, val: 1000, unit: "Ω", log: 1 },
      { k: "R2", label: "R₂", min: 1.5, max: 5, step: .01, val: 2000, unit: "Ω", log: 1 },
      { k: "R3", label: "R₃", min: 1.5, max: 5, step: .01, val: 1000, unit: "Ω", log: 1 },
      { k: "R4", label: "R₄", min: 1.5, max: 5, step: .01, val: 3000, unit: "Ω", log: 1 },
      { k: "RM", label: "Voltmeter R_M", min: 2, max: 8, step: .01, val: 1e7, unit: "Ω", log: 1 }
    ], s => {
      draw(s.m);
      const U2 = s.Uq * s.R4 / (s.R2 + s.R4), R10 = par(s.R1, s.R3, s.R2 + s.R4), R20 = par(s.R2, s.R4);
      const Um = U2 * s.RM / (R20 + s.RM);
      tiles($("#u11-t"), [["a) U₂", fmt(U2, "V")], ["b) R₁₀", fmt(R10, "Ω")], ["c) R₂₀", fmt(R20, "Ω")]]);
      const I24 = s.Uq / (s.R2 + s.R4);
      rows($("#u11-r"), s.m === "a" ? [["Strom durch R₂, R₄", fmt(I24, "A")], ["Strom durch R₁ (ohne Einfluss auf U₂)", fmt(s.Uq / s.R1, "A")], ["Strom durch R₃ (ohne Einfluss auf U₂)", fmt(s.Uq / s.R3, "A")], ["Quellenstrom", fmt(s.Uq / R10, "A")], ["Messwert mit R_M", fmt(Um, "V") + ` (${num((Um / U2 - 1) * 100, 3)} %)`]]
        : s.m === "b" ? [["R₁ ∥ R₃", fmt(par(s.R1, s.R3), "Ω")], ["R₂ + R₄", fmt(s.R2 + s.R4, "Ω")], ["R₁₀ = (R₁ ∥ R₃) ∥ (R₂ + R₄)", fmt(R10, "Ω")], ["Kontrolle: R₁₀ < kleinster Zweig", R10 < Math.min(s.R1, s.R3, s.R2 + s.R4) ? "✓" : "✗"]]
        : [["R₁, R₃: beide Enden auf φ₀", "stromlos"], ["R₂ ∥ R₄", fmt(R20, "Ω")], ["Ersatzspannungsquelle an 2–0", `${fmt(U2, "V")} mit R_i = ${fmt(R20, "Ω")}`]]);
      const xs = logs(Math.max(R20 / 100, 1), R20 * 1e4);
      plot($("#u11-p"), { x: [xs[0], xs.at(-1)], xlog: 1, y: [0, U2 * 1.1 || 1], series: [{ pts: xs.map(r => [r, U2 * r / (R20 + r)]) }], hl: [{ y: U2, label: "U₂ ideal" }], vl: [{ x: R20, label: "R_M = R₂₀" }], marks: [{ x: s.RM, y: Um }], xf: v => fmt(v, "Ω", 2), yf: v => num(v, 3) + " V" });
      $("#u11-k").innerHTML = "Kurzlösung: U₂ = R₄/(R₂+R₄)·U_q, R₁₀ = R₁R₃(R₂+R₄)/(R₁R₃+(R₂+R₄)(R₁+R₃)), R₂₀ = R₂R₄/(R₂+R₄). " + ok(Math.abs(R10 - s.R1 * s.R3 * (s.R2 + s.R4) / (s.R1 * s.R3 + (s.R2 + s.R4) * (s.R1 + s.R3))) < 1e-9);
    });
  })();

  /* ===== 1.2 ===== */
  (() => {
    const svg = $("#u12-sch");
    let st;
    function draw(I1) {
      let s = SC.w([60, 124], [60, 50], [155, 50]) + SC.R(180, 50, "h", "R_1", "u12-R1") + SC.w([205, 50], [400, 50], [400, 124]);
      s += SC.V(60, 140, "v", "", "u12-Uq") + SC.w([60, 156], [60, 230], [400, 230], [400, 156]) + SC.I(400, 140, "v", "", "u12-Iq");
      s += SC.w([270, 50], [270, 115]) + SC.R(270, 140, "v", "R_2", "u12-R2") + SC.w([270, 165], [270, 230]);
      s += SC.dot(270, 50) + SC.dot(270, 230) + SC.txt(276, 42, "A", "node");
      s += SC.arr(30, 124, 30, 156, "U_q", 6, 116) + SC.arr(300, 118, 300, 162, "U_2", 306, 146) + SC.arr(424, 156, 424, 124, "I_q", 430, 146, "ia");
      s += SC.arr(80, 120, 80, 86, "I_1", 86, 108, "ua");
      const up = I1 >= 0;
      s += SC.arr(up ? 100 : 140, 66, up ? 140 : 100, 66, "", 0, 0, "ia") + SC.txt(98, 84, `I₁ real ${up ? "→" : "←"}`, "sm");
      svg.innerHTML = s;
      setCls(svg, { "u12-Uq": I1 >= 0 ? "hot" : "side", "u12-R1": "hot", "u12-R2": "hot", "u12-Iq": "hot" });
    }
    st = controls($("#u12-c"), [
      { k: "Uq", label: "U_q", min: 0, max: 40, step: .5, val: 24, unit: "V" },
      { k: "Iq", label: "I_q", min: 0, max: 2, step: .05, val: 1, unit: "A" },
      { k: "R1", label: "R₁", min: 1, max: 50, step: 1, val: 10, unit: "Ω" },
      { k: "R2", label: "R₂", min: 1, max: 50, step: 1, val: 20, unit: "Ω" }
    ], s => {
      const I1 = (s.Uq - s.R2 * s.Iq) / (s.R1 + s.R2), U2 = s.R2 / (s.R1 + s.R2) * (s.Uq + s.Iq * s.R1);
      draw(I1);
      const PU = s.Uq * I1, PI = U2 * s.Iq, PR1 = I1 * I1 * s.R1, PR2 = U2 * U2 / s.R2;
      tiles($("#u12-t"), [["I₁", fmt(I1, "A")], ["U₂", fmt(U2, "V")], ["U_q", `<span class="pill ${PU >= 0 ? "ok" : "bad"}">${PU >= 0 ? "gibt ab" : "nimmt auf"}</span>`]]);
      rows($("#u12-r"), [["Anteil von U_q an U₂", fmt(s.R2 / (s.R1 + s.R2) * s.Uq, "V")], ["Anteil von I_q an U₂", fmt(s.R1 * s.R2 / (s.R1 + s.R2) * s.Iq, "V")],
        ["P_ab der Spannungsquelle U_q·I₁", fmt(PU, "W")], ["P_ab der Stromquelle U₂·I_q", fmt(PI, "W")], ["P in R₁ + R₂", fmt(PR1 + PR2, "W")], ["Bilanz P_ab gesamt − P_R", fmt(PU + PI - PR1 - PR2, "W")]]);
      const xmax = Math.max(s.Iq * s.R2 * 2, s.Uq, 1) * 1.1, xs = lin(0, xmax, 2);
      const f = u => (u - s.R2 * s.Iq) / (s.R1 + s.R2), ys = [f(0), f(xmax)];
      plot($("#u12-p"), { x: [0, xmax], y: [Math.min(...ys, 0) * 1.15, Math.max(...ys, 0) * 1.15 || 1], series: [{ pts: xs.map(u => [u, f(u)]) }], vl: [{ x: s.Iq * s.R2, label: "I₁ = 0" }], marks: [{ x: s.Uq, y: I1 }, { x: s.Iq * s.R2 / 2, y: f(s.Iq * s.R2 / 2), cls: "mk2", label: "Fall b)", dy: 16 }], xf: v => num(v, 3) + " V", yf: v => fmt(v, "A", 2) });
      $("#u12-k").innerHTML = "Kurzlösung: I₁ = (U_q − I_qR₂)/(R₁+R₂), U₂ = R₂/(R₁+R₂)·(U_q + I_qR₁). b) I₁ &lt; 0 → U_q nimmt Leistung auf.";
    });
    $("#u12-b").addEventListener("click", () => st.set("Uq", st.Iq * st.R2 / 2));
  })();

  /* ===== 1.3 ===== */
  (() => {
    const svg = $("#u13-sch");
    function draw(m) {
      let s = SC.V(40, 125, "v", "", "u13-U") + SC.w([40, 109], [40, 40]) + SC.w([40, 141], [40, 210], [360, 210]) + SC.arr(16, 110, 16, 140, "U_0", 2, 102);
      s += SC.w([360, 40], [360, 100]) + SC.R(360, 125, "v", "R", "u13-R") + SC.w([360, 150], [360, 210]);
      if (m === "s") {
        s += SC.w([40, 40], [115, 40]) + SC.M(130, 40, "A", "u13-A") + SC.w([145, 40], [360, 40]);
        s += SC.w([260, 40], [260, 110]) + SC.M(260, 125, "V", "u13-V") + SC.w([260, 140], [260, 210]) + SC.dot(260, 40) + SC.dot(260, 210);
        s += SC.arr(170, 56, 230, 56, "I_R + I_V", 160, 76, "ia") + SC.txt(150, 192, "V misst U_R exakt");
      } else {
        s += SC.w([40, 40], [235, 40]) + SC.M(250, 40, "A", "u13-A") + SC.w([265, 40], [360, 40]);
        s += SC.w([130, 40], [130, 110]) + SC.M(130, 125, "V", "u13-V") + SC.w([130, 140], [130, 210]) + SC.dot(130, 40) + SC.dot(130, 210);
        s += SC.arr(285, 56, 335, 56, "I_R", 300, 76, "ia") + SC.txt(150, 192, "V misst U_R + U_A");
      }
      svg.innerHTML = s;
      setCls(svg, { "u13-A": m === "s" ? "side" : "hot", "u13-V": m === "s" ? "hot" : "side" });
    }
    controls($("#u13-c"), [
      { k: "m", type: "seg", label: "Schaltung", val: "s", options: [["s", "spannungsrichtig"], ["i", "stromrichtig"]] },
      { k: "U0", label: "U₀", min: 1, max: 100, step: 1, val: 60, unit: "V" },
      { k: "R", label: "Messobjekt R", min: 0, max: 5, step: .01, val: 30, unit: "Ω", log: 1 },
      { k: "RA", label: "Amperemeter R_A", min: -2, max: 3, step: .01, val: 10, unit: "Ω", log: 1 },
      { k: "RV", label: "Voltmeter R_V", min: 2, max: 7, step: .01, val: 1200, unit: "Ω", log: 1 }
    ], s => {
      draw(s.m);
      let IA, UV, Rm, IR, UR;
      if (s.m === "s") { const Rp = par(s.R, s.RV); IA = s.U0 / (s.RA + Rp); UV = IA * Rp; Rm = UV / IA; UR = UV; IR = UR / s.R; }
      else { IA = s.U0 / (s.RA + s.R); UV = s.U0; Rm = UV / IA; IR = IA; UR = IR * s.R; }
      const e = (Rm - s.R) / s.R, es = -s.R / (s.R + s.RV), ei = s.RA / s.R, better = Math.abs(es) < Math.abs(ei) ? "spannungsrichtig" : "stromrichtig";
      tiles($("#u13-t"), [["Anzeige I", fmt(IA, "A")], ["Anzeige U", fmt(UV, "V")], ["R_mess = U/I", fmt(Rm, "Ω")]]);
      rows($("#u13-r"), [["wahrer Strom durch R", fmt(IR, "A")], ["wahre Spannung an R", fmt(UR, "V")], ["Fehler dieser Schaltung", `<span class="pill ${Math.abs(e) < .01 ? "ok" : "bad"}">${num(e * 100, 3)} %</span>`], ["Grenze √(R_A·R_V)", fmt(Math.sqrt(s.RA * s.RV), "Ω")], ["Für dieses R besser", better]]);
      const xs = logs(0.1, 1e6);
      plot($("#u13-p"), { x: [0.1, 1e6], xlog: 1, y: [0, 100], series: [{ pts: xs.map(r => [r, 100 * r / (r + s.RV)]), label: "spannungsr.", lp: 118 }, { pts: xs.map(r => [r, Math.min(100 * s.RA / r, 100)]), label: "stromr.", lp: 58 }], vl: [{ x: Math.sqrt(s.RA * s.RV), label: "√(R_A R_V)" }], marks: [{ x: s.R, y: Math.abs(e) * 100 }], xf: v => fmt(v, "Ω", 1), yf: v => v + " %" });
      $("#u13-k").innerHTML = "Kurzlösung b): R_A = 10 Ω, R_V = 1200 Ω. Kontrolle mit den Reglern: spannungsrichtig, U₀ so, dass U = 60 V → I ≈ 2,05 A.";
    });
  })();

  /* ===== 1.4 ===== */
  (() => {
    const svg = $("#u14-sch"), esb = $("#u14-e");
    let v = {}, sp;
    let s = SC.V(50, 155, "v", "", "u14-U") + SC.w([50, 139], [50, 40], [220, 40], [220, 55]) + SC.R(220, 80, "v", "R_1", "u14-R1") + SC.w([220, 105], [220, 175]);
    s += SC.R(220, 200, "v", "R_2", "u14-R2") + SC.w([220, 225], [220, 270]) + SC.w([50, 171], [50, 270], [380, 270], [380, 225]);
    s += SC.w([220, 150], [275, 150]) + SC.R(300, 150, "h", "R_3", "u14-R3", 300, 176) + SC.w([325, 150], [380, 150], [380, 175]) + SC.R(380, 200, "v", "R_4", "u14-R4", 366, 205, "end");
    s += SC.dot(220, 150) + SC.dot(220, 270) + SC.arr(22, 140, 22, 170, "U_0", 2, 132);
    s += SC.arr(196, 62, 196, 98, "U_1", 160, 84) + SC.arr(196, 182, 196, 218, "U_2", 160, 204) + SC.arr(280, 122, 320, 122, "U_3", 292, 114) + SC.arr(404, 182, 404, 218, "U_4", 410, 204);
    s += SC.arr(232, 110, 232, 140, "I_1", 238, 130, "ia") + SC.arr(232, 230, 232, 260, "I_2", 238, 252, "ia") + SC.arr(336, 138, 366, 138, "I_3", 372, 134, "ia");
    svg.innerHTML = s;
    const box = (x, y, o, l, val) => SC.R(x, y, o, l) + SC.txt(o === "h" ? x : x + 13, o === "h" ? y + 24 : y + 22, val);
    const E = [
      () => SC.txt(160, 80, "Originalschaltung oben", "sm", "middle"),
      () => SC.V(40, 80, "v") + SC.w([40, 64], [40, 25], [95, 25]) + box(120, 25, "h", "R_1", fmt(v.R1, "Ω", 3)) + SC.w([145, 25], [280, 25], [280, 55]) + SC.w([200, 25], [200, 55]) + box(200, 80, "v", "R_2", fmt(v.R2, "Ω", 3)) + box(280, 80, "v", "R_{34}", fmt(v.R34, "Ω", 3)) + SC.w([200, 105], [200, 135]) + SC.w([280, 105], [280, 135], [40, 135], [40, 96]) + SC.dot(200, 25) + SC.dot(200, 135),
      () => SC.V(40, 80, "v") + SC.w([40, 64], [40, 25], [95, 25]) + box(120, 25, "h", "R_1", fmt(v.R1, "Ω", 3)) + SC.w([145, 25], [220, 25], [220, 55]) + box(220, 80, "v", "R_{234}", fmt(v.R234, "Ω", 3)) + SC.w([220, 105], [220, 135], [40, 135], [40, 96]),
      () => SC.V(40, 80, "v") + SC.w([40, 64], [40, 25], [160, 25], [160, 55]) + box(160, 80, "v", "R_{ges}", fmt(v.Rg, "Ω", 4)) + SC.w([160, 105], [160, 135], [40, 135], [40, 96]) + SC.arr(185, 40, 185, 70, "I_1", 192, 62, "ia"),
      () => SC.V(40, 80, "v") + SC.w([40, 64], [40, 25], [95, 25]) + box(120, 25, "h", "R_1", "U₁ = " + fmt(v.U1, "V", 4)) + SC.w([145, 25], [220, 25], [220, 55]) + box(220, 80, "v", "R_{234}", "U₂ = " + fmt(v.U2, "V", 3)) + SC.w([220, 105], [220, 135], [40, 135], [40, 96]),
      () => SC.txt(160, 80, "zurück im Original: Stromteiler", "sm", "middle")
    ];
    const H = [{}, { "u14-R3": "hot", "u14-R4": "hot" }, { "u14-R2": "hot", "u14-R3": "hot", "u14-R4": "hot" }, { "u14-R1": "hot", "u14-R2": "hot", "u14-R3": "hot", "u14-R4": "hot" }, { "u14-R1": "hot", "u14-R2": "hot" }, { "u14-R2": "hot", "u14-R3": "hot", "u14-R4": "hot" }];
    const T = [
      () => "<b>Start.</b> Eine Quelle, die Widerstände lassen sich von hinten nach vorne zusammenfassen. Gehe von der Quelle am weitesten entfernt los.",
      () => `<b>1.</b> R₃ und R₄ führen denselben Strom → Reihe: R₃₄ = R₃ + R₄ = ${fmt(v.R34, "Ω")}`,
      () => `<b>2.</b> R₂ und R₃₄ liegen an derselben Spannung U₂ → parallel: R₂₃₄ = R₂ ∥ R₃₄ = ${fmt(v.R234, "Ω")}`,
      () => `<b>3.</b> R₁ in Reihe: R_ges = R₁ + R₂₃₄ = ${fmt(v.Rg, "Ω")} → I₁ = U₀/R_ges = ${fmt(v.I1, "A")}`,
      () => `<b>4.</b> Rückwärts: U₁ = R₁·I₁ = ${fmt(v.U1, "V")}, U₂ = R₂₃₄·I₁ = U₀ − U₁ = ${fmt(v.U2, "V")}`,
      () => `<b>5.</b> I₂ = U₂/R₂ = ${fmt(v.I2, "A")}, I₃ = I₄ = U₂/R₃₄ = ${fmt(v.I3, "A")}, U₃ = ${fmt(v.U3, "V")}, U₄ = ${fmt(v.U4, "V")}`
    ];
    function upd() {
      v.R34 = v.R3 + v.R4; v.R234 = par(v.R2, v.R34); v.Rg = v.R1 + v.R234; v.I1 = v.U0 / v.Rg; v.U1 = v.R1 * v.I1; v.U2 = v.U0 - v.U1; v.I2 = v.U2 / v.R2; v.I3 = v.U2 / v.R34; v.U3 = v.R3 * v.I3; v.U4 = v.R4 * v.I3;
      rows($("#u14-r"), [["Zweig 1", fmt(v.I1, "A"), fmt(v.U1, "V")], ["Zweig 2", fmt(v.I2, "A"), fmt(v.U2, "V")], ["Zweig 3", fmt(v.I3, "A"), fmt(v.U3, "V")], ["Zweig 4", fmt(v.I3, "A"), fmt(v.U4, "V")]], ["", "I", "U"]);
      $("#u14-k").innerHTML = "Kurzlösung: I = 2,04 / 1,64 / 0,4 / 0,4 mA, U = 18,36 / 1,64 / 0,44 / 1,2 V. " + ok(near(v.I1, 2.04e-3, .005) && near(v.U4, 1.2, .01));
      if (sp) sp.refresh();
    }
    controls($("#u14-c"), [
      { k: "U0", type: "number", label: "U₀", val: 20, unit: "V" }, { k: "R1", type: "number", label: "R₁", val: 9, unit: "kΩ", scale: 1e3 }, { k: "R2", type: "number", label: "R₂", val: 1, unit: "kΩ", scale: 1e3 },
      { k: "R3", type: "number", label: "R₃", val: 1.1, unit: "kΩ", scale: 1e3 }, { k: "R4", type: "number", label: "R₄", val: 3, unit: "kΩ", scale: 1e3 }
    ], s => { Object.assign(v, s); upd(); });
    sp = stepper($("#u14-s"), T, i => { setCls(svg, Object.assign({ "u14-R1": "", "u14-R2": "", "u14-R3": "", "u14-R4": "" }, H[i])); esb.innerHTML = E[i](); });
  })();

  /* ===== 1.5 ===== */
  (() => {
    const svg = $("#u15-sch");
    function draw(conn) {
      let s = SC.I(40, 150, "v", "", "u15-I") + SC.w([40, 134], [40, 40], [85, 40]) + SC.R(110, 40, "h", "R_1", "u15-R1a") + SC.w([135, 40], [400, 40]) + SC.w([40, 166], [40, 250], [400, 250]);
      s += SC.arr(64, 166, 64, 134, "I", 70, 156, "ia");
      s += SC.w([170, 40], [170, 125]) + SC.Rvar(170, 150, "R_2", "u15-R2") + SC.w([170, 175], [170, 250]);
      s += SC.w([250, 40], [250, 70]) + SC.R(250, 95, "v", "R_1", "u15-R1b") + SC.w([250, 120], [250, 150], [320, 150], [320, 111]) + SC.w([250, 150], [250, 175]) + SC.R(250, 200, "v", "R_1", "u15-R1c") + SC.w([250, 225], [250, 250]);
      s += SC.w([320, 40], [320, 79]) + SC.V(320, 95, "v", "", "u15-U") + SC.arr(344, 82, 344, 110, "U", 350, 102);
      s += SC.dot(170, 40) + SC.dot(170, 250) + SC.dot(250, 40) + SC.dot(250, 150) + SC.dot(250, 250) + SC.dot(320, 40);
      s += SC.term(400, 40, "A", -4, -10) + SC.term(400, 250, "B", -4, 20) + SC.arr(385, 56, 385, 234, "U_{AB}", 340, 180);
      if (conn) s += SC.w([404, 40], [470, 40], [550, 40]) + SC.w([404, 250], [550, 250]);
      else s += SC.w([430, 40], [550, 40]) + SC.w([430, 250], [550, 250]) + SC.txt(415, 145, "offen", "sm");
      s += SC.w([470, 40], [470, 70]) + SC.R(470, 95, "v", "R_x", "u15-Rx") + SC.w([470, 120], [470, 170]) + SC.R(470, 195, "v", "6R_2", "u15-R6") + SC.w([470, 220], [470, 250]);
      s += SC.w([550, 40], [550, 70]) + SC.R(550, 95, "v", "R_2", "u15-Rb", 528, 100, "end") + SC.w([550, 120], [550, 170]) + SC.R(550, 195, "v", "2R_2", "u15-R2b", 528, 200, "end") + SC.w([550, 220], [550, 250]);
      s += SC.dot(470, 145) + SC.dot(550, 145) + SC.arr(478, 145, 542, 145, "U_B", 496, 162, "ua");
      s += `<rect x="440" y="22" width="130" height="246" rx="6" fill="none" stroke="var(--ink-muted)" stroke-dasharray="3 3"/>` + SC.txt(446, 16, "R_L (Brücke)");
      svg.innerHTML = s;
      setCls(svg, { "u15-R1a": "side", "u15-R1b": "side", "u15-R2": "hot", "u15-R1c": "hot", "u15-U": "hot", "u15-I": "hot" });
      ["u15-Rx", "u15-R6", "u15-Rb", "u15-R2b"].forEach(id => svg.querySelector("#" + id).classList.toggle("dead", !conn));
    }
    controls($("#u15-c"), [
      { k: "conn", type: "check", label: "Brücke R_L anschließen", val: false },
      { k: "R2", label: "R₂", min: 0, max: 300, step: 1, val: 60, unit: "Ω" },
      { k: "Rx", label: "R_x", min: 0, max: 1000, step: 1, val: 180, unit: "Ω" },
      { k: "R1", type: "number", label: "R₁", val: 20, unit: "Ω" }, { k: "U", type: "number", label: "U", val: 20, unit: "V" }, { k: "I", type: "number", label: "I", val: 1, unit: "A" }
    ], s => {
      draw(s.conn);
      const ULL = s.R2 === 0 ? 0 : (s.U + s.I * s.R1) * s.R2 / (s.R1 + s.R2), Ri = par(s.R1, s.R2);
      const RL = par(s.Rx + 6 * s.R2, 3 * s.R2), UAB = s.conn ? (RL === 0 ? 0 : ULL * RL / (Ri + RL)) : ULL;
      const UB = s.R2 === 0 ? 0 : UAB * (6 * s.R2 / (s.Rx + 6 * s.R2) - 2 / 3), bal = Math.abs(UB) < 1e-9;
      tiles($("#u15-t"), [["U_AB Leerlauf", fmt(ULL, "V")], ["U_AB jetzt", fmt(UAB, "V")], ["Brücke", `<span class="pill ${bal ? "ok" : "bad"}">${bal ? "abgeglichen" : "nicht abgeglichen"}</span>`]]);
      rows($("#u15-r"), [["R_i = R₁ ∥ R₂", fmt(Ri, "Ω")], ["R_L = (R_x + 6R₂) ∥ 3R₂", fmt(RL, "Ω")], ["Diagonalspannung U_B", fmt(UB, "V")], ["R_x für Abgleich = 3R₂", fmt(3 * s.R2, "Ω")], ["Leistung in der Brücke P_L", s.conn ? fmt(UAB * UAB / RL, "W") : "– (nicht angeschlossen)"]]);
      const xs = lin(0, 300);
      plot($("#u15-p"), { x: [0, 300], y: [0, 45], series: [{ pts: xs.map(r => [r, r === 0 ? 0 : (s.U + s.I * s.R1) * r / (s.R1 + r)]) }], hl: [{ y: 30, label: "30 V" }, { y: s.U + s.I * s.R1, label: "Grenzwert" }], marks: [{ x: s.R2, y: ULL }], xf: v => v + " Ω", yf: v => v + " V" });
      $("#u15-k").innerHTML = "Kurzlösung: R₂ = 60 Ω, U_AB = 40·R₂/(20+R₂) V, Grenzwert 40 V, R_x = 3R₂, P_L = 5,4 W. " + (s.conn ? ok(s.R2 === 60 && s.Rx === 180 && near(UAB * UAB / RL, 5.4)) : "Für e) Brücke anschließen.");
    });
  })();

  /* ===== 1.6 ===== */
  (() => {
    const svg = $("#u16-sch");
    let st;
    function draw(v, d) {
      let s = "";
      if (v === "o") {
        s += SC.I(50, 195, "v", "", "u16-I1") + SC.w([50, 179], [50, 110], [155, 110]) + SC.w([50, 211], [50, 280], [480, 280]) + SC.arr(26, 210, 26, 180, "I_1", 2, 172, "ia");
        s += SC.w([50, 110], [50, 40], [124, 40]) + SC.I(140, 40, "h", "", "u16-I2") + SC.w([156, 40], [230, 40], [230, 110]) + SC.arr(126, 18, 156, 18, "I_2", 160, 22, "ia");
        s += SC.w([130, 110], [130, 170]) + SC.R(130, 195, "v", "R_1", "u16-R1") + SC.w([130, 220], [130, 280]);
        s += SC.R(180, 110, "h", "R_2", "u16-R2") + SC.w([205, 110], [320, 110], [320, 139]) + SC.w([230, 110], [230, 130]) + SC.R(230, 155, "v", "R_4", "u16-R4") + SC.w([230, 180], [230, 215]);
        s += SC.V(320, 155, "v", "", "u16-U0") + SC.w([320, 171], [320, 200]) + SC.arr(344, 142, 344, 170, "U_0", 350, 162);
        s += SC.R(230, 240, "v", "R_3", "u16-R3") + SC.w([230, 265], [230, 280]) + SC.w([230, 200], [480, 200], [480, 215]) + SC.R(480, 240, "v", "R_5", "u16-R5") + SC.w([480, 265], [480, 280]);
        s += [[50, 110], [130, 110], [230, 110], [130, 280], [230, 280], [230, 200], [320, 200]].map(p => SC.dot(...p)).join("") + SC.term(410, 200, "A") + SC.term(410, 280, "B", -4, 20) + SC.arr(396, 212, 396, 268, "U_{AB}", 340, 246);
        svg.innerHTML = s;
        setCls(svg, { "u16-R4": "side", "u16-R1": "hot", "u16-R2": "hot", "u16-R3": "hot", "u16-R5": "hot" });
      } else if (v === "u") {
        s += SC.V(60, 170, "v", "", "u16-Uq") + SC.arr(34, 156, 34, 184, "U_q", 2, 148) + SC.w([60, 154], [60, 90], [125, 90]) + SC.R(150, 90, "h", "R_1+R_2", "u16-R12") + SC.w([175, 90], [480, 90], [480, 145]) + SC.w([60, 186], [60, 250], [480, 250], [480, 195]);
        s += SC.w([280, 90], [280, 145]) + SC.R(280, 170, "v", "R_3", "u16-R3") + SC.w([280, 195], [280, 250]) + SC.R(480, 170, "v", "R_5", "u16-R5") + SC.dot(280, 90) + SC.dot(280, 250);
        s += SC.term(390, 90, "A") + SC.term(390, 250, "B", -4, 20) + SC.arr(376, 104, 376, 236, "U_{AB}", 320, 200);
        s += SC.txt(60, 290, `U_q = I₁R₁ + I₂R₂ − U₀ = ${fmt(d.Uq, "V")}`);
        svg.innerHTML = s; setCls(svg, { "u16-R12": "hot", "u16-R3": "hot", "u16-R5": "hot" });
      } else {
        s += SC.I(80, 170, "v", "", "u16-IK") + SC.arr(56, 184, 56, 156, "I_K", 20, 150, "ia") + SC.w([80, 154], [80, 90], [480, 90], [480, 145]) + SC.w([80, 186], [80, 250], [480, 250], [480, 195]);
        s += SC.w([230, 90], [230, 145]) + SC.R(230, 170, "v", "R_i", "u16-Ri") + SC.w([230, 195], [230, 250]) + SC.R(480, 170, "v", "R_5", "u16-R5") + SC.dot(230, 90) + SC.dot(230, 250);
        s += SC.term(390, 90, "A") + SC.term(390, 250, "B", -4, 20) + SC.arr(376, 104, 376, 236, "U_{AB}", 320, 200);
        s += SC.txt(60, 290, `I_K = ${fmt(d.IK, "A")}, R_i = R₃ ∥ (R₁+R₂) = ${fmt(d.Ri, "Ω")}`);
        svg.innerHTML = s; setCls(svg, { "u16-Ri": "hot", "u16-R5": "hot" });
      }
    }
    st = controls($("#u16-c"), [
      { k: "v", type: "seg", label: "Ansicht", val: "o", options: [["o", "Original"], ["u", "nach Quellenumwandlung"], ["i", "Ersatzstromquelle c)"]] },
      { k: "R5", label: "R₅", min: -0.5, max: 3, step: .01, val: 15, unit: "Ω", log: 1 },
      { k: "I1", type: "number", label: "I₁", val: 2, unit: "A" }, { k: "I2", type: "number", label: "I₂", val: 1, unit: "A" }, { k: "U0", type: "number", label: "U₀", val: 10, unit: "V" },
      { k: "R1", type: "number", label: "R₁", val: 10, unit: "Ω" }, { k: "R2", type: "number", label: "R₂", val: 20, unit: "Ω" }, { k: "R3", type: "number", label: "R₃", val: 30, unit: "Ω" }, { k: "R4", type: "number", label: "R₄", val: 15, unit: "Ω" }
    ], s => {
      const Uq = s.I1 * s.R1 + s.I2 * s.R2 - s.U0, R12 = s.R1 + s.R2, Ri = par(s.R3, R12), ULL = Uq * s.R3 / (R12 + s.R3), IK = Uq / R12;
      const UAB = ULL * s.R5 / (Ri + s.R5), P5 = UAB * UAB / s.R5, Pm = ULL * ULL / (4 * Ri);
      draw(s.v, { Uq, Ri, IK });
      tiles($("#u16-t"), [["U_AB", fmt(UAB, "V")], ["P in R₅", fmt(P5, "W")], ["P_max", fmt(Pm, "W")]]);
      rows($("#u16-r"), [["U_q (Ersatzquelle)", fmt(Uq, "V")], ["Leerlaufspannung U_LL", fmt(ULL, "V")], ["Innenwiderstand R_i", fmt(Ri, "Ω")], ["Kurzschlussstrom I_K", fmt(IK, "A")], ["Ausnutzung P/P_max", num(P5 / Pm * 100, 3) + " %"], ["Wirkungsgrad bzgl. U_LL-Quelle", num(s.R5 / (Ri + s.R5) * 100, 3) + " %"]]);
      const xs = logs(0.3, 1000);
      plot($("#u16-p"), { x: [0.3, 1000], xlog: 1, y: [0, Pm * 1.15 || 1], series: [{ pts: xs.map(r => [r, ULL * ULL * r / ((Ri + r) ** 2)]) }], vl: [{ x: Ri, label: "R₅ = R_i" }], marks: [{ x: s.R5, y: P5 }], xf: v => fmt(v, "Ω", 2), yf: v => fmt(v, "W", 2) });
      $("#u16-k").innerHTML = "Kurzlösung (symbolisch): R₅ = (R₁R₃+R₂R₃)/(R₁+R₂+R₃), I_K = (I₁R₁+I₂R₂−U₀)/(R₁+R₂), U_AB,d = R₃/(2(R₁+R₂+R₃))·(I₁R₁+I₂R₂−U₀). Hier ausgewertet: " + `R_i = ${fmt(Ri, "Ω")}, U_AB,d = ${fmt(ULL / 2, "V")}.`;
    });
    $("#u16-b").addEventListener("click", () => { const R12 = st.R1 + st.R2; st.set("R5", par(st.R3, R12)); });
  })();

  /* ===== 1.7 ===== */
  (() => {
    const svg = $("#u17-sch");
    function draw(f, rl, r1off) {
      const U1on = f === "all" || f === "u1", U2on = f === "all" || f === "u2", Ion = f === "all" || f === "i";
      let s = "";
      s += U1on ? SC.w([40, 40], [40, 114]) + SC.V(40, 130, "v", "", "u17-U1") + SC.w([40, 146], [40, 220]) + SC.arr(16, 116, 16, 144, "U_1", 2, 108) : SC.short([40, 40], [40, 220]);
      s += SC.w([40, 40], [245, 40]) + SC.R(270, 40, "h", "R_3", "u17-R3") + SC.w([295, 40], [440, 40]) + SC.w([40, 220], [245, 220]) + SC.R(270, 220, "h", "R_4", "u17-R4", 270, 244) + SC.w([295, 220], [440, 220]);
      s += r1off ? SC.txt(138, 134, "R₁ entfernt", "sm") : SC.w([130, 40], [130, 105]) + SC.R(130, 130, "v", "R_1", "u17-R1") + SC.w([130, 155], [130, 220]);
      const T = [130, 40], B = [380, 220], P = t => [T[0] + (B[0] - T[0]) * t, T[1] + (B[1] - T[1]) * t], ang = Math.atan2(180, 250) * 180 / Math.PI;
      const c = P(0.3), r = P(0.68);
      s += `<line class="${U2on ? "w" : "short"}" x1="${T[0]}" y1="${T[1]}" x2="${B[0]}" y2="${B[1]}"/>`;
      if (U2on) s += `<g class="el" id="u17-U2"><circle class="src" cx="${c[0]}" cy="${c[1]}" r="16"/><line class="srcl" x1="${c[0] - 13}" y1="${c[1] - 9.3}" x2="${c[0] + 13}" y2="${c[1] + 9.3}"/></g>` + SC.arr(c[0] - 18, c[1] + 20, c[0] + 6, c[1] + 37, "U_2", c[0] + 10, c[1] + 50);
      s += `<g class="el" id="u17-R2" transform="rotate(${ang} ${r[0]} ${r[1]})"><rect class="r" x="${r[0] - 25}" y="${r[1] - 7}" width="50" height="14"/></g><text x="${r[0] + 4}" y="${r[1] - 14}">${sub("R_2")}</text>`;
      s += Ion ? SC.w([380, 40], [380, 114]) + SC.I(380, 130, "v", "", "u17-I") + SC.w([380, 146], [380, 220]) + SC.arr(404, 116, 404, 144, "I", 410, 136, "ia") : SC.w([380, 40], [380, 60]) + SC.w([380, 200], [380, 220]) + SC.txt(388, 134, "offen", "sm");
      s += [[130, 40], [130, 220], [380, 40], [380, 220]].map(p => SC.dot(...p)).join("") + SC.term(444, 40, "A") + SC.term(444, 220, "B", -4, 20) + SC.arr(458, 56, 458, 204, "U_{AB}", 462, 134);
      if (rl) s += SC.w([448, 40], [510, 40], [510, 105]) + SC.R(510, 130, "v", "R_L", "u17-RL", 496, 100, "end") + SC.w([510, 155], [510, 220], [448, 220]);
      svg.innerHTML = s;
      const m = { "u17-R1": "side", "u17-R2": "hot", "u17-R3": "hot", "u17-R4": "hot", "u17-RL": "hot" };
      if (!U1on) m["u17-R1"] = "dead";
      if (f === "u1") m["u17-R3"] = rl ? "hot" : "dead";
      if (f === "ri") Object.assign(m, { "u17-R1": "dead" });
      setCls(svg, m);
    }
    controls($("#u17-c"), [
      { k: "f", type: "seg", label: "Fall", val: "all", options: [["all", "alle Quellen"], ["u1", "nur U₁"], ["u2", "nur U₂"], ["i", "nur I"], ["ri", "alle aus → R_i"]] },
      { k: "U1", label: "U₁", min: -40, max: 80, step: 1, val: 60, unit: "V" },
      { k: "rl", type: "check", label: "R_L anschließen (Teil b)", val: true },
      { k: "r1off", type: "check", label: "R₁ entfernen (Teil c)", val: false },
      { k: "U2", type: "number", label: "U₂", val: 20, unit: "V" }, { k: "I", type: "number", label: "I", val: 1, unit: "A" }, { k: "RL", type: "number", label: "R_L", val: 20, unit: "Ω" },
      { k: "R2", type: "number", label: "R₂", val: 20, unit: "Ω" }, { k: "R3", type: "number", label: "R₃", val: 10, unit: "Ω" }, { k: "R4", type: "number", label: "R₄", val: 20, unit: "Ω" }
    ], s => {
      draw(s.f, s.rl, s.r1off);
      const Ri = s.R3 + par(s.R2, s.R4), a = s.R2 / (s.R2 + s.R4) * s.U1, b = s.R4 / (s.R2 + s.R4) * s.U2, c = -s.I * Ri;
      const ULL = s.f === "all" ? a + b + c : s.f === "u1" ? a : s.f === "u2" ? b : s.f === "i" ? c : 0;
      const URL = s.rl ? ULL * s.RL / (Ri + s.RL) : ULL, P = s.rl ? URL * URL / s.RL : 0;
      tiles($("#u17-t"), [["R_i", fmt(Ri, "Ω")], [s.rl ? "U an R_L" : "U_LL", fmt(URL, "V")], ["P in R_L", s.rl ? fmt(P, "W") : "–"]]);
      rows($("#u17-r"), [["Anteil nur U₁: R₂/(R₂+R₄)·U₁", fmt(a, "V")], ["Anteil nur U₂: R₄/(R₂+R₄)·U₂", fmt(b, "V")], ["Anteil nur I: −I·(R₃ + R₂∥R₄)", fmt(c, "V")], ["U_LL = Summe", fmt(a + b + c, "V")], ["Aktueller Fall", s.f === "ri" ? "Quellen aus: nur R_i ist sinnvoll" : fmt(ULL, "V")]]);
      const xs = lin(-40, 80), Pf = u => { const U = (s.R2 / (s.R2 + s.R4) * u + b + c) * s.RL / (Ri + s.RL); return U * U / s.RL; };
      plot($("#u17-p"), { x: [-40, 80], y: [0, Math.max(Pf(-40), Pf(80), 6)], series: [{ pts: xs.map(u => [u, Pf(u)]) }], hl: [{ y: 5, label: "5 W" }], marks: [{ x: s.U1, y: Pf(s.U1) }], xf: v => v + " V", yf: v => num(v, 3) + " W" });
      $("#u17-k").innerHTML = "Kurzlösung: R_i = R₃ + R₂R₄/(R₂+R₄), U_LL = R₂/(R₂+R₄)·U₁ + R₄/(R₂+R₄)·U₂ − I(R₃ + R₂R₄/(R₂+R₄)); b) U₁ = 60 V oder −20 V; c) U₁ ändert sich nicht. " + ok(s.f === "all" && s.rl && (s.U1 === 60 || s.U1 === -20) && near(P, 5));
    });
  })();

  /* ===== 1.8 ===== */
  (() => {
    const svg = $("#u18-sch");
    function draw(m, r4z, phi) {
      let s = SC.w([60, 40], [150, 40]) + SC.I(166, 40, "h", "", "u18-I0") + SC.w([182, 40], [300, 40], [300, 100]) + SC.arr(150, 22, 120, 22, "I_0", 96, 26, "ia");
      s += SC.w([60, 40], [60, 239]) + SC.V(60, 255, "v", "", "u18-U0") + SC.w([60, 271], [60, 300], [155, 300]) + SC.R(180, 300, "h", "R_6", "u18-R6", 180, 324) + SC.w([205, 300], [500, 300], [500, 220]) + SC.arr(32, 242, 32, 270, "U_0", 4, 234);
      s += SC.w([60, 100], [155, 100]) + SC.R(180, 100, "h", "R_1", "u18-R1") + SC.w([205, 100], [500, 100], [500, 135]) + SC.R(500, 160, "v", "R_5", "u18-R5", 486, 164, "end") + SC.w([500, 185], [500, 220]);
      s += SC.w([300, 100], [300, 135]) + SC.R(300, 160, "v", "R_2", "u18-R2") + SC.w([300, 185], [300, 220]);
      s += SC.w([60, 220], [155, 220]) + SC.R(180, 220, "h", "R_3", "u18-R3") + SC.w([205, 220], [300, 220]);
      s += r4z ? SC.short([300, 220], [500, 220]) + SC.txt(400, 212, "R₄ = 0", "sm", "middle") : SC.w([300, 220], [375, 220]) + SC.R(400, 220, "h", "R_4", "u18-R4") + SC.w([425, 220], [500, 220]);
      s += [[60, 100], [300, 100], [60, 220], [300, 220], [500, 220]].map(p => SC.dot(...p)).join("");
      s += SC.txt(306, 94, "K1", "node") + SC.txt(66, 214, "K2", "node") + SC.txt(306, 238, "K3", "node") + SC.txt(508, 238, "K0", "node");
      if (m === "k") s += SC.txt(340, 94, "φ₁ = " + fmt(phi[0], "V", 3), "node") + SC.txt(70, 160, "φ₂ = " + fmt(phi[1], "V", 3), "node") + SC.txt(306, 254, "φ₃ = " + fmt(phi[2], "V", 3), "node") + SC.txt(508, 254, "φ₀ = 0", "node");
      if (m === "m") s += SC.meshArrow(150, 160, 22, "M1") + SC.meshArrow(410, 160, 22, "M2") + SC.meshArrow(330, 262, 18, "M3");
      if (m === "z") s += SC.meshArrow(150, 160, 22, "M1") + SC.meshArrow(410, 160, 22, "M2") + SC.meshArrow(330, 262, 18, "M3");
      svg.innerHTML = s;
      setCls(svg, { "u18-R1": "hot", "u18-R2": "hot", "u18-R3": "hot", "u18-R4": "hot", "u18-R5": "hot", "u18-R6": "hot", "u18-I0": m === "m" || m === "z" ? "side" : "", "u18-U0": m === "k" ? "side" : "" });
    }
    controls($("#u18-c"), [
      { k: "m", type: "seg", label: "Verfahren", val: "z", options: [["z", "Zweigstrom"], ["k", "Knotenpotential"], ["m", "Maschenstrom"]] },
      { k: "r4z", type: "check", label: "R₄ = 0 (Teil c)", val: false },
      { k: "U0", type: "number", label: "U₀", val: 8, unit: "V" }, { k: "I0", type: "number", label: "I₀", val: 200, unit: "mA", scale: 1e-3 },
      ...[1, 2, 3, 4, 5, 6].map(i => ({ k: "R" + i, type: "number", label: "R" + "₁₂₃₄₅₆"[i - 1], val: 10, unit: "Ω" }))
    ], s => {
      const R4 = s.r4z ? 0 : s.R4, G = [0, 1 / s.R1, 1 / s.R2, 1 / s.R3, R4 ? 1 / R4 : 0, 1 / s.R5, 1 / s.R6];
      let phi;
      if (s.r4z) { const p = solve([[G[1] + G[2] + G[5], -G[1]], [-G[1], G[1] + G[3] + G[6]]], [-s.I0, s.I0 + s.U0 * G[6]]); phi = [p[0], p[1], 0]; }
      else phi = solve([[G[1] + G[2] + G[5], -G[1], -G[2]], [-G[1], G[1] + G[3] + G[6], -G[3]], [-G[2], -G[3], G[2] + G[3] + G[4]]], [-s.I0, s.I0 + s.U0 * G[6], 0]);
      const [p1, p2, p3] = phi;
      const IR1o = (p1 - p2) / s.R1, IR2 = (p1 - p3) / s.R2, IR3 = (p2 - p3) / s.R3, IR4 = IR2 + IR3, IR5 = p1 / s.R5, IR6 = (s.U0 - p2) / s.R6;
      draw(s.m, s.r4z, phi);
      const Uq1 = s.I0 * s.R1, f = v => num(v, 4);
      let html = "", unk = "";
      if (s.m === "z") {
        if (!s.r4z) {
          const A = [[-1, -1, 0, 0, -1, 0], [1, 0, -1, 0, 0, 1], [0, 1, 1, -1, 0, 0], [s.R1, -s.R2, s.R3, 0, 0, 0], [0, -s.R2, 0, -s.R4, s.R5, 0], [0, 0, s.R3, s.R4, 0, s.R6]], b = [0, 0, 0, Uq1, 0, s.U0], x = solve(A, b);
          html = `<p class="note">k = 4, z = 6 → 3 Knotengleichungen (K1, K2, K3) + 3 Maschengleichungen (M1–M3). I₀ ∥ R₁ vorher in U_q1 = I₀R₁ = ${fmt(Uq1, "V")} umgewandelt.</p><div class="matrow">${matHTML(A)}<span class="op">·</span>${matHTML(col(["I_R1", "I_R2", "I_R3", "I_R4", "I_R5", "I_R6"]), v => v)}<span class="op">=</span>${matHTML(col(b))}</div>`;
          unk = `Lösung: ${["I_R1", "I_R2", "I_R3", "I_R4", "I_R5", "I_R6"].map((n, i) => n + " = " + fmt(x[i], "A", 3)).join(", ")}`;
        } else {
          const R125 = s.R1 + par(s.R2, s.R5), A = [[1, -1, 1], [R125, s.R3, 0], [0, s.R3, s.R6]], b = [0, Uq1, s.U0], x = solve(A, b);
          html = `<p class="note">R₄ = 0: K3 = K0, R₂ ∥ R₅ in Reihe mit R₁ → R₁₂₅ = ${fmt(R125, "Ω")}. Nur noch 3 Zweige.</p><div class="matrow">${matHTML(A)}<span class="op">·</span>${matHTML(col(["I_R125", "I_R3", "I_R6"]), v => v)}<span class="op">=</span>${matHTML(col(b))}</div>`;
          unk = `Lösung: I_R125 = ${fmt(x[0], "A", 3)} (U = ${fmt(x[0] * R125, "V", 3)}), I_R3 = ${fmt(x[1], "A", 3)}, I_R6 = ${fmt(x[2], "A", 3)}`;
        }
      } else if (s.m === "k") {
        const A = s.r4z ? [[G[1] + G[2] + G[5], -G[1]], [-G[1], G[1] + G[3] + G[6]]] : [[G[1] + G[2] + G[5], -G[1], -G[2]], [-G[1], G[1] + G[3] + G[6], -G[3]], [-G[2], -G[3], G[2] + G[3] + G[4]]];
        const b = s.r4z ? [-s.I0, s.I0 + s.U0 * G[6]] : [-s.I0, s.I0 + s.U0 * G[6], 0];
        html = `<p class="note">Bezugsknoten K0. U₀ + R₆ vorher in I_q1 = U₀/R₆ = ${fmt(s.U0 / s.R6, "A")} ∥ G₆ umgewandelt. Einheiten: G in S, I in A.</p><div class="matrow">${matHTML(A)}<span class="op">·</span>${matHTML(col(s.r4z ? ["U_K10", "U_K20"] : ["U_K10", "U_K20", "U_K30"]), v => v)}<span class="op">=</span>${matHTML(col(b))}</div>`;
        unk = `Lösung: U_K10 = ${fmt(p1, "V", 3)}, U_K20 = ${fmt(p2, "V", 3)}` + (s.r4z ? "" : `, U_K30 = ${fmt(p3, "V", 3)}`) + `. Knoten-ESB: Strom durch G₆ = φ₂·G₆ = ${fmt(p2 / s.R6, "A", 3)} (≠ realer R₆-Strom).`;
      } else {
        const A = [[s.R1 + s.R2 + s.R3, s.R2, s.R3], [s.R2, s.R2 + R4 + s.R5, -R4], [s.R3, -R4, s.R3 + R4 + s.R6]], b = [Uq1, 0, s.U0], x = solve(A, b);
        html = `<p class="note">I₀ ∥ R₁ vorher in U_q1 = I₀R₁ = ${fmt(Uq1, "V")} umgewandelt. Umlaufsinn aller Maschen im Uhrzeigersinn.</p><div class="matrow">${matHTML(A)}<span class="op">·</span>${matHTML(col(["I_M1", "I_M2", "I_M3"]), v => v)}<span class="op">=</span>${matHTML(col(b))}</div>`;
        unk = `Lösung: I_M1 = ${fmt(x[0], "A", 3)}, I_M2 = ${fmt(x[1], "A", 3)}, I_M3 = ${fmt(x[2], "A", 3)} → I_R2 = −(I_M1+I_M2), I_R3 = I_M1+I_M3, I_R4 = I_M3−I_M2, I_R5 = I_M2, I_R6 = I_M3`;
      }
      $("#u18-m").innerHTML = html + `<p class="note">${unk}</p>`;
      tiles($("#u18-t"), [["Knoten k", s.r4z ? 3 : 4], ["Zweige z", s.r4z ? 3 : 6], ["Unbekannte", s.m === "z" ? (s.r4z ? 3 : 6) : s.m === "k" ? (s.r4z ? 2 : 3) : 3]]);
      rows($("#u18-r"), [
        ["R₁ (Original, K1→K2)", fmt(IR1o, "A", 3), fmt(IR1o * s.R1, "V", 3), `Maschen-ESB (U_q1 in Reihe): I = ${fmt(IR1o + s.I0, "A", 3)}`],
        ["R₂ (K1→K3)", fmt(IR2, "A", 3), fmt(IR2 * s.R2, "V", 3), ""], ["R₃ (K2→K3)", fmt(IR3, "A", 3), fmt(IR3 * s.R3, "V", 3), ""],
        ["R₄ (K3→K0)", fmt(IR4, "A", 3), fmt(IR4 * R4, "V", 3), s.r4z ? "Kurzschluss" : ""], ["R₅ (K1→K0)", fmt(IR5, "A", 3), fmt(IR5 * s.R5, "V", 3), ""],
        ["R₆ (K0→U₀)", fmt(IR6, "A", 3), fmt(IR6 * s.R6, "V", 3), `Knoten-ESB (G₆ ∥ I_q1): I = ${fmt(p2 / s.R6, "A", 3)}`]
      ], ["Zweig", "I", "U", "umgewandelter Zweig"]);
      const def = s.U0 === 8 && Math.abs(s.I0 - .2) < 1e-12 && [1, 2, 3, 4, 5, 6].every(i => s["R" + i] === 10);
      $("#u18-k").innerHTML = (s.r4z ? "Kurzlösung c): I_R125 = −100 mA, I_R3 = 350 mA, I_R6 = 450 mA. " : "Kurzlösung f)/i): U_K10 = 1,5 V, U_K20 = 4,5 V, U_K30 = 2 V; I_M1 = −100 mA, I_M2 = 150 mA, I_M3 = 350 mA. ") + ok(def && (s.r4z ? true : near(p1, 1.5) && near(p2, 4.5) && near(p3, 2)));
    });
  })();
  });
}());
