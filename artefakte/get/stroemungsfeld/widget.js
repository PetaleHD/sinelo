/* Interaktion für „Kapitel „Strömungsfeld““. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "R20": 2.4,
    "R_heiss": 2.88,
    "A_mm2": 0.5,
    "kappa": 56.0,
    "alpha": 0.0039,
    "U": 12.0,
    "antwort_theta": 71.28205128205128,
    "antwort_l": 67.2,
    "antwort_P": 50.0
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

  /* Zwei Schichten hintereinander: J gleich, E = J/κ. q = κ2/κ1, Gesamtlänge 10 cm. */
  function schichten(v, plot, werte) {
    var q = v.q, l1 = v.l1, l2 = 10 - v.l1;
    var e2 = 1 / q;                                          /* E2/E1 = κ1/κ2 */
    var uAnteil1 = l1 * q / (l1 * q + l2);                   /* U1/U = (l1/κ1) / (l1/κ1 + l2/κ2) */
    var ymax = window.LpPlot.schoenesMaximum(Math.max(1, e2) * 1.2);
    plot.setAttribute('aria-label-live', 'Feldstärke entlang des Leiters: im Bereich 1 gleich 1, im Bereich 2 gleich ' + zahl(e2, 2) +
      ' mal E1. Spannungsanteil Bereich 1: ' + zahl(100 * uAnteil1, 0) + ' Prozent.');
    plot.zeichne({
      xmax: 10, ymax: ymax,
      linien: [{ von: [l1, 0], bis: [l1, ymax], farbe: 3, strich: 'gepunktet',
                 text: 'Grenzfläche', textPos: [l1 + 0.2, ymax * 0.95], textAnker: 'start' }],
      serien: [{ punkte: [[0, 1], [l1, 1], [l1, e2], [10, e2]], farbe: 1 }]
    });
    werte.textContent = 'E₂/E₁ = ' + zahl(e2, 2) + ' · R₂/R₁ = ' + zahl(l2 / (q * l1), 2) + ' · Spannungsanteil Bereich 1 = ' +
      zahl(100 * uAnteil1, 0) + ' % · Leistungsanteil Bereich 1 = ' + zahl(100 * uAnteil1, 0) + ' %';
  }

  /* Widerstand von 100 m Draht mit 1 mm² über der Temperatur: R20 = l/(κ A) */
  var MATERIAL = [
    { name: 'Kupfer', kappa: 56, alpha: 0.0039 },
    { name: 'Aluminium', kappa: 36, alpha: 0.0038 }
  ];
  function rTemp(m, theta) {
    var r20 = 100 / (m.kappa * 1);
    return r20 * (1 + m.alpha * (theta - 20));
  }
  function temperatur(v, plot, werte) {
    var th = v.theta, tmax = 150;
    var serien = MATERIAL.map(function (m, k) {
      return { punkte: [[0, rTemp(m, 0)], [tmax, rTemp(m, tmax)]], farbe: k + 1, strich: k ? 'gestrichelt' : '' };
    });
    var ymax = window.LpPlot.schoenesMaximum(rTemp(MATERIAL[1], tmax) * 1.1);
    var cu = rTemp(MATERIAL[0], th), al = rTemp(MATERIAL[1], th);
    plot.setAttribute('aria-label-live', 'Widerstand über der Temperatur. Bei ' + zahl(th, 0) + ' °C: Kupfer ' + zahl(cu, 3) +
      ' Ω, Aluminium ' + zahl(al, 3) + ' Ω.');
    plot.zeichne({
      xmax: tmax, ymax: ymax,
      serien: serien,
      marken: [{ x: th, y: cu, lotAufX: true }, { x: th, y: al }]
    });
    werte.textContent = 'ϑ = ' + zahl(th, 0) + ' °C · Kupfer: ' + zahl(cu, 3) + ' Ω (bei 20 °C: ' + zahl(rTemp(MATERIAL[0], 20), 3) +
      ' Ω) · Aluminium: ' + zahl(al, 3) + ' Ω (bei 20 °C: ' + zahl(rTemp(MATERIAL[1], 20), 3) + ' Ω)';
  }

  function aufbauen() {
    simulation('schichten', schichten);
    simulation('temperatur', temperatur);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim-legende]'), function (l) {
      var id = l.closest('[data-sim]').getAttribute('data-sim');
      l.textContent = id === 'schichten'
        ? 'Durchgezogen: Feldstärke, bezogen auf E₁. Gepunktet: Grenzfläche. Die Stromdichte ist überall gleich.'
        : 'Durchgezogen: Kupfer. Gestrichelt: Aluminium. Kreise: Werte bei der eingestellten Temperatur.';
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
