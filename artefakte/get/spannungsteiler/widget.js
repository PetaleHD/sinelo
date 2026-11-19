/* Interaktion für „Übung „Spannungsteiler““. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "Uq": 15.0,
    "R1": 470.0,
    "R2": 1500.0,
    "R3": 680.0,
    "R4": 3300.0,
    "RM": 100000.0,
    "Ri": 50.0,
    "antwort_U2_ideal": 10.3125,
    "antwort_U2_voltmeter": 10.207237859573151,
    "antwort_U2_quelle": 8.663570747949137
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

  var par = function (a, b) { return a * b / (a + b); };

  /* Lösung des Netzes: Quelle mit R_i, R1 und R3 parallel, R2 in Reihe mit R4 || R_M */
  function loese(Ri, RM, R3) {
    var R4M = par(AUFGABE.R4, RM), R24 = AUFGABE.R2 + R4M;
    var RL = par(par(AUFGABE.R1, R3), R24);
    var U10 = AUFGABE.Uq * RL / (Ri + RL);
    return { U10: U10, U2: U10 * R4M / R24, Iq: U10 / RL, I1: U10 / AUFGABE.R1, I3: U10 / R3, I2: U10 / R24 };
  }

  function teiler(v, plot, werte) {
    var Ri = v.Ri, RM = v.RM * 1000, R3 = v.R3;
    var r = loese(Ri, RM, R3);
    var ideal = AUFGABE.Uq * AUFGABE.R4 / (AUFGABE.R2 + AUFGABE.R4);
    var xmax = 2000, n = 100, punkte = [], i;
    for (i = 1; i <= n; i++) {
      var rx = xmax * i / n;
      punkte.push([rx, loese(Ri, RM, rx).U2]);
    }
    var ymax = window.LpPlot.schoenesMaximum(ideal * 1.15);
    plot.setAttribute('aria-label-live', 'Spannung U2 über R3. Aktuell ' + zahl(r.U2, 3) + ' V, idealer Wert ' + zahl(ideal, 3) + ' V.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      linien: [{ von: [0, ideal], bis: [xmax, ideal], farbe: 2, strich: 'gestrichelt',
                 text: 'ideal ' + zahl(ideal, 2) + ' V', textPos: [xmax, ideal + ymax * 0.035], textAnker: 'end' }],
      serien: [{ punkte: punkte, farbe: 1 }],
      marken: [{ x: R3, y: r.U2, lotAufX: true, text: 'U₂ = ' + zahl(r.U2, 3) + ' V' }]
    });
    werte.textContent = 'U₂ = ' + zahl(r.U2, 3) + ' V (ideal ' + zahl(ideal, 3) + ' V, Abweichung ' + zahl(100 * (r.U2 / ideal - 1), 2) +
      ' %) · U₁₀ = ' + zahl(r.U10, 3) + ' V · I_q = ' + zahl(1000 * r.Iq, 2) + ' mA · I(R₁) = ' + zahl(1000 * r.I1, 2) +
      ' mA · I(R₃) = ' + zahl(1000 * r.I3, 2) + ' mA · I(R₂) = ' + zahl(1000 * r.I2, 3) + ' mA';
  }

  function aufbauen() {
    simulation('teiler', teiler);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim-legende]'), function (l) {
      l.textContent = 'Durchgezogen: U₂ mit den eingestellten Werten. Gestrichelt: idealer Wert bei idealer Quelle und idealem Voltmeter. Kreis: aktueller Wert.';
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
