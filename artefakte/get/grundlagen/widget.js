/* Simulationen und interaktive Schaltbilder für „GET-Grundlagen“, aus der Lernvorlage übernommen.
   Nutzt die gemeinsamen Bausteine (static/js/get-bausteine.js); Farben nur über CSS-Klassen mit Tokens. */
(function () {
  'use strict';
  GET.bereit(function () {
  /* ===== Schaltzeichen ===== */
  (() => {
    const L = (x, y) => `<g><rect x="${x - 25}" y="${y - 7}" width="50" height="14" fill="var(--ink)"/></g>`;
    const items = [
      ["Widerstand R", SC.w([20, 32], [95, 32]) + SC.R(120, 32, "h", "") + SC.w([145, 32], [220, 32]), "u = R·i, verbraucht Leistung, kein Speicher"],
      ["Kondensator C", SC.w([20, 32], [116, 32]) + SC.C(120, 32, "h", "") + SC.w([124, 32], [220, 32]), "i = C·du/dt, Gleichstrom: Leerlauf"],
      ["Spule L", SC.w([20, 32], [95, 32]) + L(120, 32) + SC.w([145, 32], [220, 32]), "u = L·di/dt, Gleichstrom: Kurzschluss"],
      ["Ideale Spannungsquelle", SC.w([20, 32], [104, 32]) + SC.V(120, 32, "h") + SC.w([136, 32], [220, 32]) + SC.arr(104, 56, 136, 56, "U_q", 142, 60), "Strich in Leitungsrichtung, R_i = 0"],
      ["Ideale Stromquelle", SC.w([20, 32], [104, 32]) + SC.I(120, 32, "h") + SC.w([136, 32], [220, 32]) + SC.arr(150, 20, 180, 20, "I_q", 184, 24, "ia"), "Strich quer zur Leitung, R_i = ∞"],
      ["Voltmeter", SC.w([20, 32], [105, 32]) + SC.M(120, 32, "V") + SC.w([135, 32], [220, 32]), "parallel anschließen, ideal R_V → ∞"],
      ["Amperemeter", SC.w([20, 32], [105, 32]) + SC.M(120, 32, "A") + SC.w([135, 32], [220, 32]), "in Reihe anschließen, ideal R_A → 0"],
      ["Knoten und Klemme", SC.w([20, 32], [200, 32]) + SC.w([110, 32], [110, 58]) + SC.dot(110, 32) + SC.term(210, 32), "Punkt = leitende Verbindung, offener Kreis = Klemme"]
    ];
    $("#sym-g").innerHTML = items.map(([h, s, p]) => `<div class="it"><svg class="sch" viewBox="0 0 240 64" role="img" aria-label="${h}">${s}</svg><h3>${h}</h3><p>${p}</p></div>`).join("");
  })();

  /* ===== Zählpfeile ===== */
  (() => {
    const svg = $("#zpf-sch");
    controls($("#zpf-c"), [
      { k: "el", type: "seg", label: "Bauteil", val: "R", options: [["R", "Widerstand"], ["Q", "Spannungsquelle"]] },
      { k: "dir", type: "seg", label: "Strompfeil", val: "down", options: [["down", "I-Pfeil nach unten"], ["up", "I-Pfeil nach oben"]] },
      { k: "Iw", label: "tatsächlicher Strom (positiv = nach unten durchs Bauteil)", min: -2, max: 2, step: .1, val: 1, unit: "A" }
    ], s => {
      const U = 10, Ireal = s.Iw, Iarrow = s.dir === "down" ? Ireal : -Ireal, P = U * Iarrow, vzs = s.dir === "down";
      let g = SC.w([220, 20], [220, 75]) + (s.el === "R" ? SC.R(220, 100, "v", "", "z-e") : SC.V(220, 100, "v", "", "z-e")) + SC.w([220, 125], [220, 180]);
      g += SC.arr(170, 75, 170, 125, "U = 10 V", 90, 104);
      g += s.dir === "down" ? SC.arr(240, 40, 240, 70, "I", 248, 60, "ia") : SC.arr(240, 70, 240, 40, "I", 248, 60, "ia");
      g += SC.txt(270, 104, vzs ? "Pfeile gleichsinnig → VZS" : "Pfeile gegensinnig → EZS", "node");
      svg.innerHTML = g;
      const absorbs = vzs ? P > 0 : P < 0;
      tiles($("#zpf-t"), [["Zählpfeilsystem", vzs ? "VZS" : "EZS"], ["P = U·I", fmt(P, "W")], ["Bauteil", `<span class="pill ${P === 0 ? "info" : absorbs ? "info" : "ok"}">${P === 0 ? "keine Leistung" : absorbs ? "nimmt auf" : "gibt ab"}</span>`]]);
      rows($("#zpf-r"), [["I laut Pfeil", fmt(Iarrow, "A")], ["Deutung", vzs ? "VZS: P > 0 → Aufnahme" : "EZS: P > 0 → Abgabe"],
        ["Plausibel?", s.el === "R" ? (absorbs || P === 0 ? "ja, ein Widerstand nimmt immer auf" : "nicht möglich: Ein Widerstand kann keine Leistung abgeben. Der Strom fließt dann gegen die Spannung, das widerspricht U = R·I.") : (absorbs ? "Quelle wird geladen (wie in Übung 1.2 b)" : "Quelle arbeitet als Erzeuger")]]);
    });
  })();

  /* ===== Ideale Quellen ===== */
  (() => {
    let g = SC.V(50, 80, "v") + SC.w([50, 64], [50, 30], [110, 30]) + SC.w([50, 96], [50, 130], [110, 130]) + SC.term(110, 30) + SC.term(110, 130) + SC.arr(26, 66, 26, 94, "U_q", 2, 60);
    g += `<line class="ax" x1="140" y1="130" x2="210" y2="130" stroke="var(--ink-muted)"/><line x1="140" y1="130" x2="140" y2="30" stroke="var(--ink-muted)"/><line class="ua" x1="140" y1="65" x2="210" y2="65"/>` + SC.txt(212, 134, "I") + SC.txt(130, 28, "U") + SC.txt(175, 58, "U = U_q", "sm", "middle");
    g += SC.I(270, 80, "v") + SC.w([270, 64], [270, 30], [330, 30]) + SC.w([270, 96], [270, 130], [330, 130]) + SC.term(330, 30) + SC.term(330, 130) + SC.arr(246, 94, 246, 66, "I_q", 222, 60, "ia");
    g += `<line x1="360" y1="130" x2="430" y2="130" stroke="var(--ink-muted)"/><line x1="360" y1="130" x2="360" y2="30" stroke="var(--ink-muted)"/><line class="ia" x1="400" y1="130" x2="400" y2="35"/>` + SC.txt(432, 134, "I") + SC.txt(350, 28, "U") + SC.txt(404, 50, "I = I_q", "sm");
    g += SC.txt(80, 160, "Spannungsquelle", "sm", "middle") + SC.txt(300, 160, "Stromquelle", "sm", "middle");
    $("#ideal-sch").innerHTML = g;
  })();

  /* ===== Reale Quellen ===== */
  (() => {
    const svg = $("#real-sch");
    let st;
    function draw(m, RL) {
      let g = "";
      if (m === "u") {
        g += SC.V(50, 120, "v", "", "r-src") + SC.arr(24, 106, 24, 134, "U_q", 2, 98) + SC.w([50, 104], [50, 40], [105, 40]) + SC.R(130, 40, "h", "R_i", "r-ri") + SC.w([155, 40], [250, 40]) + SC.w([50, 136], [50, 200], [250, 200]);
        g += `<rect x="30" y="14" width="150" height="206" rx="8" fill="none" stroke="var(--ink-muted)" stroke-dasharray="4 3"/>` + SC.txt(36, 226, "reale Spannungsquelle", "sm");
        g += SC.arr(170, 56, 205, 56, "I", 180, 74, "ia");
      } else {
        g += SC.I(60, 120, "v", "", "r-src") + SC.arr(36, 134, 36, 106, "I_q", 2, 98, "ia") + SC.w([60, 104], [60, 40], [250, 40]) + SC.w([60, 136], [60, 200], [250, 200]);
        g += SC.w([140, 40], [140, 95]) + SC.R(140, 120, "v", "R_i", "r-ri") + SC.w([140, 145], [140, 200]) + SC.dot(140, 40) + SC.dot(140, 200);
        g += `<rect x="30" y="14" width="150" height="206" rx="8" fill="none" stroke="var(--ink-muted)" stroke-dasharray="4 3"/>` + SC.txt(36, 226, "reale Stromquelle", "sm");
        g += SC.arr(160, 70, 160, 100, "I_i", 166, 90, "ia") + SC.arr(195, 56, 225, 56, "I", 200, 74, "ia");
      }
      g += SC.term(250, 40, "A", -4, -10) + SC.term(250, 200, "B", -4, 20) + SC.arr(270, 60, 270, 180, "U", 276, 126);
      if (RL === Infinity) g += SC.txt(330, 124, "Leerlauf (offen)", "sm");
      else if (RL === 0) g += SC.short([254, 40], [380, 40], [380, 200], [254, 200]) + SC.txt(388, 124, "Kurzschluss", "sm");
      else g += SC.w([254, 40], [380, 40], [380, 95]) + SC.R(380, 120, "v", "R_L", "r-rl") + SC.w([380, 145], [380, 200], [254, 200]);
      svg.innerHTML = g;
      setCls(svg, { "r-ri": "side", "r-rl": "hot", "r-src": "hot" });
    }
    let RLmode = null;
    st = controls($("#real-c"), [
      { k: "m", type: "seg", label: "Modell", val: "u", options: [["u", "Spannungsquellen-Modell"], ["i", "Stromquellen-Modell"]] },
      { k: "Uq", label: "U_q (bzw. I_q·R_i)", min: 1, max: 24, step: .5, val: 12, unit: "V" },
      { k: "Ri", label: "R_i", min: -1, max: 3, step: .01, val: 2, unit: "Ω", log: 1 },
      { k: "RL", label: "R_L", min: -1, max: 4, step: .01, val: 10, unit: "Ω", log: 1 }
    ], s => {
      const RL = RLmode ?? s.RL, Iq = s.Uq / s.Ri;
      draw(s.m, RL);
      const I = RL === Infinity ? 0 : s.Uq / (s.Ri + RL), U = RL === Infinity ? s.Uq : I * RL, PL = U * I;
      const Ploss = s.m === "u" ? I * I * s.Ri : U * U / s.Ri, eta = s.m === "u" ? (RL === Infinity ? 1 : RL / (RL + s.Ri)) : (PL + Ploss > 0 ? PL / (PL + Ploss) : 0);
      tiles($("#real-t"), [["Klemmenspannung U", fmt(U, "V")], ["Laststrom I", fmt(I, "A")], ["P an R_L", fmt(PL, "W")]]);
      rows($("#real-r"), [[s.m === "u" ? "U_q" : "I_q = U_q/R_i", s.m === "u" ? fmt(s.Uq, "V") : fmt(Iq, "A")], ["Leerlaufspannung U_LL", fmt(s.Uq, "V")], ["Kurzschlussstrom I_K", fmt(Iq, "A")],
        ["Spannung an R_i bzw. Strom durch R_i", s.m === "u" ? fmt(I * s.Ri, "V") + " (fehlt an den Klemmen)" : fmt(U / s.Ri, "A") + " (fließt intern ab)"],
        ["Verlust in R_i (modellabhängig!)", fmt(Ploss, "W")], ["Wirkungsgrad in diesem Modell", num(eta * 100, 3) + " %"], ["P_max bei R_L = R_i", fmt(s.Uq * s.Uq / (4 * s.Ri), "W")]]);
      const Ik = Iq, pts = [[0, s.Uq], [Ik, 0]];
      const lg = RL === Infinity ? [[0, 0], [0, s.Uq * 1.1]] : RL === 0 ? [[0, 0], [Ik * 1.1, 0]] : [[0, 0], [Math.min(Ik * 1.1, s.Uq * 1.1 / RL), Math.min(Ik * 1.1 * RL, s.Uq * 1.1)]];
      plot($("#real-p"), { x: [0, Ik * 1.1], y: [0, s.Uq * 1.1], series: [{ pts, label: "Quelle", lp: 0 }, { pts: lg, cls: "s1", label: "Last", lp: 1 }], marks: [{ x: I, y: U, label: "Arbeitspunkt", dy: -10 }], xf: v => fmt(v, "A", 2), yf: v => num(v, 3) + " V" });
    });
    const setRL = v => { RLmode = v; st.set("Uq", st.Uq); };
    $("#real-ll").addEventListener("click", () => setRL(Infinity));
    $("#real-ks").addEventListener("click", () => setRL(0));
    $("#real-an").addEventListener("click", () => { RLmode = null; st.set("RL", st.Ri); });
    $("#real-c").addEventListener("input", e => { if (e.target.id.endsWith("-RL")) { RLmode = null; st.set("RL", Math.pow(10, +e.target.value)); } });
  })();

  /* ===== Teiler ===== */
  (() => {
    const svg = $("#tl-sch");
    controls($("#tl-c"), [
      { k: "m", type: "seg", label: "Art", val: "u", options: [["u", "belasteter Spannungsteiler"], ["i", "Stromteiler"]] },
      { k: "U", label: "U bzw. I", min: 1, max: 20, step: .5, val: 10, show: v => num(v, 3) },
      { k: "R1", label: "R₁", min: 1, max: 4, step: .01, val: 1000, unit: "Ω", log: 1 },
      { k: "R2", label: "R₂", min: 1, max: 4, step: .01, val: 1000, unit: "Ω", log: 1 },
      { k: "RL", label: "R_L (nur Spannungsteiler)", min: 1, max: 6, step: .01, val: 1000, unit: "Ω", log: 1 }
    ], s => {
      let g = "";
      if (s.m === "u") {
        g += SC.V(40, 110, "v", "", "t-q") + SC.arr(16, 96, 16, 124, "U", 2, 90) + SC.w([40, 94], [40, 30], [150, 30], [150, 45]) + SC.R(150, 70, "v", "R_1", "t-1") + SC.w([150, 95], [150, 125]) + SC.R(150, 150, "v", "R_2", "t-2") + SC.w([150, 175], [150, 200], [40, 200], [40, 126]);
        g += SC.w([150, 110], [300, 110], [300, 125]) + SC.R(300, 150, "v", "R_L", "t-L") + SC.w([300, 175], [300, 200], [150, 200]) + SC.dot(150, 110) + SC.dot(150, 200) + SC.arr(230, 120, 230, 190, "U_2", 236, 160);
        svg.innerHTML = g; setCls(svg, { "t-1": "hot", "t-2": "hot", "t-L": "hot" });
        const R2L = par(s.R2, s.RL), U2 = s.U * R2L / (s.R1 + R2L), U20 = s.U * s.R2 / (s.R1 + s.R2);
        tiles($("#tl-t"), [["U₂ unbelastet", fmt(U20, "V")], ["U₂ belastet", fmt(U2, "V")], ["Abweichung", num((U2 / U20 - 1) * 100, 3) + " %"]]);
        rows($("#tl-r"), [["R₂ ∥ R_L", fmt(R2L, "Ω")], ["Strom durch R₁", fmt(s.U / (s.R1 + R2L), "A")], ["Strom durch R_L", fmt(U2 / s.RL, "A")], ["Faustregel R_L ≥ 10·R₂ erfüllt?", s.RL >= 10 * s.R2 ? "ja, der Fehler hängt trotzdem von R₁ ab" : "nein, Teiler belastet"], ["genauer Fehler −(R₁∥R₂)/(R_L + R₁∥R₂)", num(-par(s.R1, s.R2) / (s.RL + par(s.R1, s.R2)) * 100, 3) + " %"]]);
        const xs = logs(10, 1e6);
        plot($("#tl-p"), { x: [10, 1e6], xlog: 1, y: [0, U20 * 1.15], series: [{ pts: xs.map(r => [r, s.U * par(s.R2, r) / (s.R1 + par(s.R2, r))]) }], hl: [{ y: U20, label: "unbelastet" }], vl: [{ x: s.R2, label: "R_L = R₂" }], marks: [{ x: s.RL, y: U2 }], xf: v => fmt(v, "Ω", 1), yf: v => num(v, 3) + " V" });
      } else {
        g += SC.I(40, 110, "v", "", "t-q") + SC.arr(16, 124, 16, 96, "I", 2, 90, "ia") + SC.w([40, 94], [40, 40], [300, 40]) + SC.w([40, 126], [40, 190], [300, 190]);
        g += SC.w([170, 40], [170, 90]) + SC.R(170, 115, "v", "R_1", "t-1") + SC.w([170, 140], [170, 190]) + SC.w([300, 40], [300, 90]) + SC.R(300, 115, "v", "R_2", "t-2") + SC.w([300, 140], [300, 190]);
        g += SC.dot(170, 40) + SC.dot(170, 190) + SC.arr(185, 55, 185, 85, "I_1", 191, 76, "ia") + SC.arr(315, 55, 315, 85, "I_2", 321, 76, "ia");
        svg.innerHTML = g; setCls(svg, { "t-1": "hot", "t-2": "hot" });
        const I1 = s.U * s.R2 / (s.R1 + s.R2), I2 = s.U * s.R1 / (s.R1 + s.R2);
        tiles($("#tl-t"), [["I₁ = I·R₂/(R₁+R₂)", fmt(I1, "A")], ["I₂ = I·R₁/(R₁+R₂)", fmt(I2, "A")]]);
        rows($("#tl-r"), [["gemeinsame Spannung U = I·(R₁∥R₂)", fmt(s.U * par(s.R1, s.R2), "V")], ["Kontrolle I₁ + I₂", fmt(I1 + I2, "A")], ["größerer Strom fließt durch", s.R1 < s.R2 ? "R₁ (kleinerer Widerstand)" : s.R2 < s.R1 ? "R₂ (kleinerer Widerstand)" : "beide gleich"]]);
        const xs = logs(10, 1e4);
        plot($("#tl-p"), { x: [10, 1e4], xlog: 1, y: [0, s.U * 1.05], series: [{ pts: xs.map(r => [r, s.U * s.R1 / (s.R1 + r)]), label: "I₂", lp: 20 }, { pts: xs.map(r => [r, s.U * r / (s.R1 + r)]), cls: "s1", label: "I₁", lp: 140 }], vl: [{ x: s.R1, label: "R₂ = R₁" }], marks: [{ x: s.R2, y: I2 }], xf: v => "R₂=" + fmt(v, "Ω", 1), yf: v => num(v, 3) + " A" });
      }
    });
  })();

  /* ===== Messschaltungen ===== */
  (() => {
    const svg = $("#ms-sch");
    controls($("#ms-c"), [
      { k: "m", type: "seg", label: "Fall", val: "v", options: [["v", "Voltmeter belastet"], ["a", "Amperemeter belastet"], ["vor", "Vorwiderstand"], ["sh", "Shunt"]] },
      { k: "U0", label: "U₀", min: 1, max: 30, step: .5, val: 10, unit: "V" },
      { k: "R", label: "R (Schaltung)", min: 1, max: 6, step: .01, val: 1e4, unit: "Ω", log: 1 },
      { k: "Rm", label: "Messwerk R_i", min: -2, max: 7, step: .01, val: 1e6, unit: "Ω", log: 1 },
      { k: "X", label: "gewünschter Bereich (×)", min: 1, max: 100, step: 1, val: 10, show: v => "×" + v }
    ], s => {
      let g = "", tl = [], rw = [], note = "";
      if (s.m === "v") {
        g += SC.V(40, 115, "v") + SC.arr(16, 101, 16, 129, "U_0", 2, 95) + SC.w([40, 99], [40, 30], [160, 30], [160, 45]) + SC.R(160, 70, "v", "R", "m-1") + SC.w([160, 95], [160, 135]) + SC.R(160, 160, "v", "R", "m-2") + SC.w([160, 185], [160, 210], [40, 210], [40, 131]);
        g += SC.w([160, 115], [300, 115], [300, 145]) + SC.M(300, 160, "V", "m-m") + SC.w([300, 175], [300, 210], [160, 210]) + SC.dot(160, 115) + SC.dot(160, 210) + SC.txt(320, 165, "R_V = R_i", "sm");
        const Ut = s.U0 / 2, Um = s.U0 * par(s.R, s.Rm) / (s.R + par(s.R, s.Rm));
        tl = [["wahre Spannung", fmt(Ut, "V")], ["angezeigt", fmt(Um, "V")], ["Fehler", num((Um / Ut - 1) * 100, 3) + " %"]];
        rw = [["Innenwiderstand der Schaltung an den Messklemmen (R ∥ R)", fmt(s.R / 2, "Ω")], ["Strom ins Voltmeter", fmt(Um / s.Rm, "A")]];
        note = "Das Voltmeter liegt parallel zum unteren R und verkleinert ihn. Je größer R_V gegenüber R/2, desto kleiner der Fehler.";
      } else if (s.m === "a") {
        g += SC.V(40, 115, "v") + SC.arr(16, 101, 16, 129, "U_0", 2, 95) + SC.w([40, 99], [40, 40], [135, 40]) + SC.M(150, 40, "A", "m-m") + SC.w([165, 40], [300, 40], [300, 90]) + SC.R(300, 115, "v", "R", "m-1") + SC.w([300, 140], [300, 200], [40, 200], [40, 131]) + SC.txt(130, 70, "R_A = R_i", "sm");
        const It = s.U0 / s.R, Im = s.U0 / (s.R + s.Rm);
        tl = [["Strom ohne Messgerät", fmt(It, "A")], ["angezeigt", fmt(Im, "A")], ["Fehler", num((Im / It - 1) * 100, 3) + " %"]];
        rw = [["Spannungsabfall am Amperemeter", fmt(Im * s.Rm, "V")]];
        note = "Das Amperemeter liegt in Reihe und vergrößert den Kreiswiderstand. Hier sollte R_i klein sein: Stell das Messwerk R_i nach links.";
      } else if (s.m === "vor") {
        const UM = 1, Rv = s.Rm * (s.X - 1);
        g += SC.term(30, 110, "+", -4, -10) + SC.w([34, 110], [95, 110]) + SC.R(120, 110, "h", "R_{vor}", "m-1") + SC.w([145, 110], [245, 110]) + SC.M(260, 110, "V", "m-m") + SC.w([275, 110], [400, 110]) + SC.term(404, 110, "−", -4, -10);
        g += SC.arr(100, 140, 145, 140, "U_{vor}", 104, 160) + SC.arr(240, 140, 280, 140, "U_M", 250, 160) + SC.arr(40, 190, 400, 190, "U_{max}", 200, 210);
        tl = [["R_vor", fmt(Rv, "Ω")], ["neuer Bereich", fmt(UM * s.X, "V")]];
        rw = [["Messwerk-Vollausschlag U_M", "1 V (Annahme)"], ["Messwerk-Innenwiderstand R_i", fmt(s.Rm, "Ω")], ["Formel", "R_vor = R_i·(U_max/U_M − 1)"], ["neuer Gesamtinnenwiderstand", fmt(s.Rm + Rv, "Ω")]];
        note = "In Reihe, weil am Messwerk nur U_M liegen darf und der Rest U_max − U_M am Vorwiderstand abfallen muss. Gleicher Strom, Spannung teilt sich.";
      } else {
        const IM = 1e-3, Rs = s.Rm * IM / (IM * s.X - IM);
        g += SC.term(30, 115, "", 0, 0) + SC.w([34, 115], [120, 115]) + SC.w([120, 60], [120, 170]) + SC.w([120, 60], [205, 60]) + SC.M(220, 60, "A", "m-m") + SC.w([235, 60], [320, 60]) + SC.w([120, 170], [195, 170]) + SC.R(220, 170, "h", "R_{sh}", "m-1", 220, 196) + SC.w([245, 170], [320, 170]) + SC.w([320, 60], [320, 170]) + SC.w([320, 115], [404, 115]) + SC.term(404, 115);
        g += SC.dot(120, 115) + SC.dot(320, 115) + SC.arr(50, 100, 90, 100, "I_{max}", 46, 92, "ia") + SC.arr(180, 44, 200, 44, "I_M", 160, 36, "ia") + SC.arr(185, 155, 205, 155, "I_{sh}", 160, 150, "ia");
        tl = [["R_sh", fmt(s.X > 1 ? Rs : Infinity, "Ω")], ["neuer Bereich", fmt(IM * s.X, "A")]];
        rw = [["Messwerk-Vollausschlag I_M", "1 mA (Annahme)"], ["Messwerk-Innenwiderstand R_i", fmt(s.Rm, "Ω")], ["Formel", "R_sh = R_i·I_M/(I_max − I_M)"], ["neuer Gesamtinnenwiderstand R_i ∥ R_sh", fmt(par(s.Rm, Rs), "Ω")]];
        note = "Parallel, weil am Messwerk nur I_M fließen darf und der Rest am Messwerk vorbeigeleitet werden muss. Gleiche Spannung, Strom teilt sich.";
      }
      svg.innerHTML = g;
      setCls(svg, { "m-m": "hot", "m-1": s.m === "vor" || s.m === "sh" ? "side" : "", "m-2": "" });
      tiles($("#ms-t"), tl); rows($("#ms-r"), rw); $("#ms-n").textContent = note;
    });
  })();

  /* ===== Kurzfragen: Kästchen je Durchgang vor jede Frage (der Text steht im Reiter und ist bearbeitbar) ===== */
  GET.kaesten(document.querySelector("#kurzfragen ol"));
  });
}());
