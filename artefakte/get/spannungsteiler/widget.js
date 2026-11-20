/* Übung „Widerstandsnetzwerk mit Spannungsteiler“ (Lernvorlage Übung 1.1): Schaltbild, Messwerte, Diagramm U₂ über R₃.
   Nutzt die gemeinsamen Bausteine (static/js/get-bausteine.js); Farben nur über CSS-Klassen mit Tokens.
   Die Zahlen im DATEN-Block werden von pruefung.py gegen artefakt.json geprüft. */
(function () {
  'use strict';
  GET.bereit(function () {
    /* DATEN-BEGINN */
    const AUFGABE = { "Uq": 10, "R1": 1000, "R2": 2000, "R3": 1000, "R4": 3000, "RM": 1000000, "Ri": 0 };
    /* DATEN-ENDE */

    const SCHALTBILD = `<defs><marker id="ah" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="arrowhead" d="M0,0 L10,5 L0,10 z"/></marker></defs><path class="w" d="M80,150 V228 M80,272 V350"/><circle class="box" cx="80" cy="250" r="22"/><line class="w" x1="80" y1="228" x2="80" y2="272"/><line class="arrow" x1="42" y1="232" x2="42" y2="270" marker-end="url(#ah)"/><text x="16" y="256">U<tspan font-size="11" dy="4">q</tspan></text><path class="w" d="M80,150 H130 M190,150 H300"/><g class="ri off" id="riGroup"><rect class="box" x="130" y="142" width="60" height="16"/><text x="148" y="134">R<tspan font-size="11" dy="4">i</tspan></text></g><circle class="term" cx="230" cy="150" r="4"/><text class="small" x="226" y="138">1</text><path class="w" d="M190,250 H300"/><circle class="term" cx="230" cy="250" r="4"/><text class="small" x="226" y="238">2</text><path class="w" d="M80,350 H460"/><circle class="term" cx="230" cy="350" r="4"/><text class="small" x="226" y="372">0</text><line class="arrow" x1="248" y1="262" x2="248" y2="338" marker-end="url(#ah)"/><text x="256" y="305">U<tspan font-size="11" dy="4">2</tspan></text><g class="vm" id="vmGroup"><path class="w" d="M190,250 V280 M190,320 V350"/><circle class="box" cx="190" cy="300" r="20"/><text x="183" y="306">V</text><text class="small" id="rmLabel" x="118" y="304">R_M=∞</text></g><path class="w" d="M300,150 V120 M300,70 V40 H460 V350"/><rect class="box r13" x="292" y="70" width="16" height="50"/><text x="318" y="100">R<tspan font-size="11" dy="4">1</tspan></text><path class="w" d="M300,150 H340 M400,150 H460"/><rect class="box r13" x="340" y="142" width="60" height="16"/><text x="362" y="134">R<tspan font-size="11" dy="4">3</tspan></text><path class="w" d="M300,150 V175 M300,225 V250"/><rect class="box" x="292" y="175" width="16" height="50"/><text x="318" y="205">R<tspan font-size="11" dy="4">2</tspan></text><path class="w" d="M300,250 H340 M400,250 H460"/><rect class="box" x="340" y="242" width="60" height="16"/><text x="362" y="234">R<tspan font-size="11" dy="4">4</tspan></text><circle class="dot" cx="300" cy="150" r="4"/><circle class="dot" cx="300" cy="250" r="4"/><circle class="dot" cx="460" cy="150" r="4"/><circle class="dot" cx="460" cy="250" r="4"/><circle class="dot" cx="190" cy="250" r="3.5"/><circle class="dot" cx="190" cy="350" r="3.5"/><text class="small" x="468" y="200">≙ Knoten 0</text>`;
    const sv = id => document.querySelector('[data-id="' + id + '"]');
    const solve1 = (Uq, R1, R2, R3, R4, Ri, RM) => {
      const R4M = par(R4, RM), R24 = R2 + R4M, RL = par(par(R1, R3), R24);
      const U10 = Uq * RL / (Ri + RL);
      const U2 = U10 * R4M / R24;
      return { U10, U2, Iq: U10 / RL, I1: U10 / R1, I3: U10 / R3, I2: U10 / R24, IM: RM === Infinity ? 0 : U2 / RM };
    };
    const svg = sv("sv-sch");
    svg.innerHTML = SCHALTBILD;
    const fmtA = (v, u) => fmt(v, u);

    const st = controls(sv("sv-c"), [
      { k: "Uq", type: "number", label: "U_q", val: AUFGABE.Uq, unit: "V" },
      { k: "R1", type: "number", label: "R₁", val: AUFGABE.R1, unit: "Ω" },
      { k: "R2", type: "number", label: "R₂", val: AUFGABE.R2, unit: "Ω" },
      { k: "R3", type: "number", label: "R₃", val: AUFGABE.R3, unit: "Ω" },
      { k: "R4", type: "number", label: "R₄", val: AUFGABE.R4, unit: "Ω" },
      { k: "Ri", label: "Innenwiderstand der Quelle R_i", min: 0, max: 2000, step: 10, val: AUFGABE.Ri, show: v => fmt(v, "Ω") },
      { k: "ideal", type: "check", label: "ideales Voltmeter (R_M → ∞)", val: true },
      { k: "RM", label: "Innenwiderstand des Voltmeters R_M", min: 1, max: 8, step: .01, val: AUFGABE.RM, log: 1, unit: "Ω" }
    ], s => {
      const pos = (v, f) => (isFinite(v) && v > 0 ? v : f);
      const Uq = s.Uq || 0, R1 = pos(s.R1, 1000), R2 = pos(s.R2, 2000), R3 = pos(s.R3, 1000), R4 = pos(s.R4, 3000);
      const Ri = s.Ri, RM = s.ideal ? Infinity : s.RM;
      const rm = s.el ? s.el("RM") : null;
      if (rm) { rm.disabled = s.ideal; }
      const lab = svg.querySelector("#rmLabel"), ri = svg.querySelector("#riGroup");
      if (lab) { lab.textContent = "R_M=" + (s.ideal ? "∞" : fmt(RM, "Ω").replace(" ", "")); }
      if (ri) { ri.setAttribute("class", "ri" + (Ri === 0 ? " off" : "")); }
      const r = solve1(Uq, R1, R2, R3, R4, Ri, RM);
      const U2i = Uq * R4 / (R2 + R4);
      tiles(sv("sv-t"), [["U₂ ideal", fmt(U2i, "V")], ["U₂ real", fmt(r.U2, "V")]]);
      const err = U2i !== 0 ? (r.U2 - U2i) / U2i * 100 : 0;
      sv("sv-pill").innerHTML = `<span class="pill ${Math.abs(err) < 1 ? "ok" : "bad"}">Abweichung ${Math.abs(err) < 0.005 ? "0" : num(err, 3)} %</span>`;
      rows(sv("sv-r"), [["Klemmenspannung U₁₀", fmt(r.U10, "V")], ["Quellenstrom I_q", fmt(r.Iq, "A")], ["Strom durch R₁", fmt(r.I1, "A")],
        ["Strom durch R₃", fmt(r.I3, "A")], ["Strom durch R₂", fmt(r.I2, "A")], ["Strom ins Voltmeter", fmt(r.IM, "A")]]);
      drawSpark(Uq, R1, R2, R3, R4, Ri, RM, U2i);
    });

    function drawSpark(Uq, R1, R2, R3, R4, Ri, RM, U2i) {
      const W = 320, H = 130, L = 34, B = 18, T = 8;
      const xs = [], ys = [];
      for (let k = 0; k <= 80; k++) {
        const lg = 1 + 4 * k / 80, r3 = Math.pow(10, lg);
        xs.push(lg); ys.push(solve1(Uq, R1, R2, r3, R4, Ri, RM).U2);
      }
      const ymax = Math.max(U2i, ...ys) * 1.1 || 1;
      const X = lg => L + (lg - 1) / 4 * (W - L - 6);
      const Y = u => T + (1 - u / ymax) * (H - T - B);
      let s = "";
      [0, 0.5, 1].forEach(f => { const u = ymax * f / 1.1; s += `<line class="grid" x1="${L}" x2="${W - 6}" y1="${Y(u)}" y2="${Y(u)}"/><text x="2" y="${Y(u) + 4}">${num(u, 2)} V</text>`; });
      ["10", "100", "1k", "10k", "100k"].forEach((t, i) => { s += `<text x="${X(1 + i)}" y="${H - 3}" text-anchor="${i === 4 ? "end" : i === 0 ? "start" : "middle"}">${t}</text>`; });
      s += `<line class="ref" x1="${L}" x2="${W - 6}" y1="${Y(U2i)}" y2="${Y(U2i)}"/>`;
      s += `<polyline class="curve" points="${xs.map((x, i) => X(x).toFixed(1) + "," + Y(ys[i]).toFixed(1)).join(" ")}"/>`;
      const lg3 = Math.min(5, Math.max(1, Math.log10(R3)));
      s += `<circle class="mark" cx="${X(lg3)}" cy="${Y(solve1(Uq, R1, R2, R3, R4, Ri, RM).U2)}" r="4"/>`;
      sv("sv-spark").innerHTML = s;
      const spread = Math.max(...ys) - Math.min(...ys);
      sv("sv-note").textContent = spread < 1e-9
        ? "Flache Linie: Bei R_i = 0 ist U₂ unabhängig von R₃. Gestrichelt: idealer Wert, Punkt: aktuelles R₃."
        : `U₂ schwankt um ${fmt(spread, "V")}, wenn R₃ variiert. Ursache ist der Spannungsabfall an R_i. Gestrichelt: idealer Wert, Punkt: aktuelles R₃.`;
    }

    GET.kaesten(document.querySelector("#kurzfragen ol"));
  });
}());
