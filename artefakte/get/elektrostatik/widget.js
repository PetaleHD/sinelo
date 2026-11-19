/* Interaktion für „Kapitel „Elektrostatik““. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "Q1_nC": 4.0,
    "Q2_nC": -2.0,
    "P": [0.05, 0.12],
    "Q2_pos": [0.1, 0.0],
    "q3_nC": -5.0,
    "antwort_E": 1571.6452630735698,
    "antwort_F_uN": 7.858226315367849,
    "antwort_phi": 138.2700275732488
  };
  /* DATEN-ENDE */

  var E0 = 8.8541878128e-12;           /* Feldkonstante in As/(Vm) */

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

  /* Füllstandskondensator: Platten 4 cm x 10 cm, Abstand 1 mm, 10 V; Flüssigkeit bis zur Höhe h */
  var A_BREITE = 0.04, B_HOEHE = 0.10, D_ABSTAND = 0.001, U_FUELL = 10;
  function kapazitaet(h, er) {          /* h in m; Parallelschaltung der Teilkapazitäten */
    return E0 * A_BREITE / D_ABSTAND * ((er - 1) * h + B_HOEHE);
  }
  function fuellstand(v, plot, werte) {
    var h = v.h / 100, er = v.er;
    var C = kapazitaet(h, er), Q = C * U_FUELL;
    var E = U_FUELL / D_ABSTAND;
    var xmax = 10, ymax = window.LpPlot.schoenesMaximum(kapazitaet(B_HOEHE, er) * 1e12 * 1.1);
    plot.setAttribute('aria-label-live', 'Kapazität über der Füllhöhe, linear steigend. Bei h = ' + zahl(v.h, 1) +
      ' cm ist C = ' + zahl(C * 1e12, 1) + ' pF.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      serien: [{ punkte: [[0, kapazitaet(0, er) * 1e12], [xmax, kapazitaet(B_HOEHE, er) * 1e12]], farbe: 1 }],
      marken: [{ x: v.h, y: C * 1e12, lotAufX: true, text: 'C = ' + zahl(C * 1e12, 1) + ' pF' }]
    });
    werte.textContent = 'C = ' + zahl(C * 1e12, 1) + ' pF · Q = ' + zahl(Q * 1e12, 0) + ' pC · E = ' + zahl(E / 1000, 1) +
      ' kV/m (überall gleich) · D unten = ' + zahl(E0 * er * E * 1e9, 1) + ' nC/m² · D oben = ' + zahl(E0 * E * 1e9, 1) + ' nC/m²';
  }

  /* Kapazitiver Teiler */
  function teiler(v, plot, werte) {
    var U = v.U, C1 = v.C1, C2 = v.C2;
    var U1 = U * C2 / (C1 + C2), U2 = U * C1 / (C1 + C2);
    var Cg = C1 * C2 / (C1 + C2), Q = Cg * U;           /* nF * V = nC */
    var xmax = 50, n = 100, p1 = [], p2 = [], i;
    for (i = 1; i <= n; i++) {
      var c = xmax * i / n;
      p1.push([c, U * C2 / (c + C2)]);
      p2.push([c, U * c / (c + C2)]);
    }
    var ymax = window.LpPlot.schoenesMaximum(U * 1.1);
    plot.setAttribute('aria-label-live', 'Teilspannungen über C1. Aktuell U1 = ' + zahl(U1, 2) + ' V und U2 = ' + zahl(U2, 2) + ' V.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      serien: [{ punkte: p1, farbe: 1 }, { punkte: p2, farbe: 2, strich: 'gestrichelt' }],
      marken: [{ x: C1, y: U1, lotAufX: true, text: 'U₁ = ' + zahl(U1, 2) + ' V' }]
    });
    werte.textContent = 'U₁ = ' + zahl(U1, 2) + ' V · U₂ = ' + zahl(U2, 2) + ' V · C_ges = ' + zahl(Cg, 2) + ' nF · Q auf jedem = ' +
      zahl(Q, 1) + ' nC';
  }

  function aufbauen() {
    simulation('fuellstand', fuellstand);
    simulation('teiler', teiler);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim-legende]'), function (l) {
      var id = l.closest('[data-sim]').getAttribute('data-sim');
      l.textContent = id === 'fuellstand'
        ? 'Gerade: Kapazität über der Füllhöhe, bei h = 0 ist der Kondensator leer (Luft). Kreis: aktueller Wert.'
        : 'Durchgezogen: Spannung an C₁. Gestrichelt: Spannung an C₂. Kreis: aktueller Wert von U₁.';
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
