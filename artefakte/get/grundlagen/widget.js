/* Interaktion für „GET Grundlagen“. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "Ri_messwerk": 1500.0,
    "IM": 0.0001,
    "Umax": 30.0,
    "Imax": 1.0,
    "antwort_Rvor_kOhm": 298.5,
    "antwort_Rsh": 0.15001500150015
  };
  /* DATEN-ENDE */

  var zahl = window.SineloZahl;

  /* Eine Simulation: Regler lesen, berechnen, zeichnen. wurzel ist das Element mit data-sim. */
  function simulation(id, zeichne, zuruecksetzen) {
    var wurzel = document.querySelector('[data-sim="' + id + '"]');
    if (!wurzel) { return; }
    var plot = wurzel.querySelector('lp-plot');
    var werte = wurzel.querySelector('[data-sim-werte]');
    var legende = wurzel.querySelector('[data-sim-legende]');
    var regler = {};
    Array.prototype.forEach.call(wurzel.querySelectorAll('lp-regler'), function (r) {
      regler[r.getAttribute('name')] = r;
    });
    if (!plot || !plot.zeichne) { return; }
    function neu() {
      var v = {};
      Object.keys(regler).forEach(function (k) { v[k] = regler[k].wert; });
      zeichne(v, plot, werte, legende);
    }
    wurzel.addEventListener('regler', neu);
    var knopf = wurzel.querySelector('[data-sim-zuruecksetzen]');
    if (knopf && zuruecksetzen) {
      knopf.addEventListener('click', function () { zuruecksetzen(regler); });
    }
    neu();
  }

  /* Reale Quelle: P_L(R_L) mit Maximum bei R_L = R_i */
  function quelle(v, plot, werte, legende) {
    var Uq = v.Uq, Ri = v.Ri, RL = v.RL;
    var I = Uq / (Ri + RL), U = I * RL, P = U * I, Pv = I * I * Ri;
    var Pmax = Uq * Uq / (4 * Ri);
    var xmax = 50, n = 100, punkte = [], i;
    for (i = 1; i <= n; i++) {
      var r = xmax * i / n;
      punkte.push([r, Uq * Uq * r / Math.pow(Ri + r, 2)]);
    }
    var ymax = window.LpPlot.schoenesMaximum(Pmax * 1.15);
    plot.setAttribute('aria-label-live', 'Leistung an der Last über R_L mit Maximum ' + zahl(Pmax, 1) +
      ' W bei R_L = R_i = ' + zahl(Ri, 1) + ' Ω. Aktuell P = ' + zahl(P, 2) + ' W.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      linien: [{ von: [Ri, 0], bis: [Ri, Pmax], farbe: 2, strich: 'gestrichelt',
                 text: 'R_L = R_i', textPos: [Ri + xmax * 0.02, Pmax * 1.06], textAnker: 'start' }],
      serien: [{ punkte: punkte, farbe: 1 }],
      marken: [{ x: RL, y: P, lotAufX: true, text: 'P_L = ' + zahl(P, 2) + ' W' }]
    });
    werte.textContent = 'U = ' + zahl(U, 2) + ' V · I = ' + zahl(I, 3) + ' A · P_L = ' + zahl(P, 2) +
      ' W · Verlust in R_i = ' + zahl(Pv, 2) + ' W · Wirkungsgrad = ' + zahl(100 * P / (P + Pv), 1) + ' %';
  }

  /* Belasteter Spannungsteiler an 12 V */
  function teiler(v, plot, werte, legende) {
    var U = 12, R1 = v.R1, R2 = v.R2, RL = v.RL;
    var u2 = function (rl) { var p = R2 * rl / (R2 + rl); return U * p / (R1 + p); };
    var U0 = U * R2 / (R1 + R2), UL = u2(RL);
    var xmax = 50, n = 100, punkte = [], i;
    for (i = 1; i <= n; i++) { punkte.push([xmax * i / n, u2(xmax * i / n)]); }
    var ymax = window.LpPlot.schoenesMaximum(U0 * 1.15);
    plot.setAttribute('aria-label-live', 'Teilerspannung über R_L. Unbelastet ' + zahl(U0, 2) + ' V, mit Last ' +
      zahl(UL, 2) + ' V.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      linien: [{ von: [0, U0], bis: [xmax, U0], farbe: 2, strich: 'gestrichelt',
                 text: 'unbelastet ' + zahl(U0, 2) + ' V', textPos: [xmax, U0 + ymax * 0.035], textAnker: 'end' }],
      serien: [{ punkte: punkte, farbe: 1 }],
      marken: [{ x: RL, y: UL, lotAufX: true, text: 'U₂ = ' + zahl(UL, 2) + ' V' }]
    });
    werte.textContent = 'U₂ unbelastet = ' + zahl(U0, 2) + ' V · U₂ belastet = ' + zahl(UL, 2) + ' V · Abweichung = ' +
      zahl(100 * (UL / U0 - 1), 1) + ' % · R₂ ∥ R_L = ' + zahl(R2 * RL / (R2 + RL), 2) + ' kΩ';
  }

  function aufbauen() {
    simulation('quelle', quelle, function (r) { r.RL.wert = r.Ri.wert; });
    simulation('teiler', teiler);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim-legende]'), function (l) {
      var id = l.closest('[data-sim]').getAttribute('data-sim');
      l.textContent = id === 'quelle'
        ? 'Durchgezogen: Leistung an der Last. Gestrichelt: R_L = R_i, dort liegt das Maximum. Kreis: aktueller Wert.'
        : 'Durchgezogen: Teilerspannung mit Last. Gestrichelt: Spannung ohne Last. Kreis: aktueller Wert.';
    });
  }

  /* Auswertung der Kurzfragen: wie viele richtig, jede Frage zählt einmal (letzte Antwort) */
  function kurzfragenZaehlen() {
    var wurzel = document.querySelector('[data-kurzfragen]');
    if (!wurzel) { return; }
    var ausgabe = wurzel.querySelector('[data-kurzfragen-ergebnis]');
    var stand = {};
    wurzel.addEventListener('beantwortet', function (e) {
      stand[e.detail.nr] = e.detail.richtig;
      var gesamt = wurzel.querySelectorAll('lp-kurzfrage').length;
      var beantwortet = Object.keys(stand).length;
      var richtig = Object.keys(stand).filter(function (k) { return stand[k]; }).length;
      ausgabe.textContent = richtig + ' von ' + gesamt + ' richtig (' + beantwortet + ' beantwortet).';
    });
  }

  function start() {
    aufbauen();
    kurzfragenZaehlen();
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
}());
