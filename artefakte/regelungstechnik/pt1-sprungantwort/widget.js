/* Interaktion für „PT1-Glied: Sprungantwort“. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "K": 2.5,
    "T": 0.8,
    "u0": 2.0,
    "antwort_yT": 3.1606027941427883,
    "antwort_t95": 2.3965858188431928
  };
  /* DATEN-ENDE */

  var zahl = window.SineloZahl;

  function y(t, K, T, u0) {
    return K * u0 * (1 - Math.exp(-t / T));
  }

  function aufbauen() {
    var plot = document.querySelector('lp-plot.sim-plot');
    var reglerK = document.querySelector('lp-regler[name="K"]');
    var reglerT = document.querySelector('lp-regler[name="T"]');
    if (!plot || !reglerK || !reglerT || !plot.zeichne) { return; }
    var werte = document.querySelector('[data-sim-werte]');
    var legende = document.querySelector('[data-sim-legende]');
    var u0 = AUFGABE.u0;

    function neuZeichnen() {
      var K = reglerK.wert, T = reglerT.wert;
      var yEnd = K * u0;
      var xmax = Math.ceil(5 * T * 2) / 2;               /* 5 T, auf halbe Sekunden aufgerundet */
      var ymax = window.LpPlot.schoenesMaximum(yEnd * 1.12);
      var punkte = [], n = 120, i;
      for (i = 0; i <= n; i++) {
        var t = xmax * i / n;
        punkte.push([t, y(t, K, T, u0)]);
      }
      var yT = y(T, K, T, u0);
      var t95 = -T * Math.log(0.05);
      plot.setAttribute('aria-label-live',
        'Sprungantwort y(t) eines PT1-Glieds mit K = ' + zahl(K, 1) + ' und T = ' + zahl(T, 1) +
        ' s bei einem Sprung von ' + zahl(u0, 0) + ' V. Endwert ' + zahl(yEnd, 2) + ' V, y(T) = ' + zahl(yT, 2) + ' V.');
      plot.zeichne({
        xmax: xmax,
        ymax: ymax,
        linien: [
          { von: [0, yEnd], bis: [xmax, yEnd], farbe: 2, strich: 'gestrichelt',
            text: 'Endwert K·u₀ = ' + zahl(yEnd, 1) + ' V', textPos: [xmax, yEnd + ymax * 0.035], textAnker: 'end' },
          { von: [0, 0], bis: [T, yEnd], farbe: 2, strich: 'gepunktet',
            text: 'Tangente: erreicht den Endwert bei t = T', textPos: [T, yEnd - ymax * 0.06], textAnker: 'start' }
        ],
        serien: [{ punkte: punkte, farbe: 1 }],
        marken: [{ x: T, y: yT, lotAufX: true, text: 'y(T) = ' + zahl(yT, 2) + ' V' }]
      });
      werte.textContent = 'K = ' + zahl(K, 1) + ' · T = ' + zahl(T, 1) + ' s · y(T) = ' + zahl(yT, 2) +
        ' V · t95 = ' + zahl(t95, 2) + ' s';
    }

    document.addEventListener('regler', neuZeichnen);
    var zurueck = document.querySelector('[data-sim-zuruecksetzen]');
    if (zurueck) {
      zurueck.addEventListener('click', function () {
        reglerK.wert = AUFGABE.K;
        reglerT.wert = AUFGABE.T;
      });
    }
    if (legende) {
      legende.textContent = 'Durchgezogen: Sprungantwort y(t). Gestrichelt: Endwert. Gepunktet: Tangente im Ursprung. Kreis: Wert bei t = T.';
    }
    neuZeichnen();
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
