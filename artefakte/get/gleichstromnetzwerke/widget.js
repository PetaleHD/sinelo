/* Interaktion für „Kapitel „Gleichstromnetzwerke““. Nutzt nur Bausteine (lp-…) und Tokens über CSS-Klassen.
   Die Zahlen im DATEN-Block werden von pruefung.py nachgerechnet. */
(function () {
  'use strict';

  /* DATEN-BEGINN */
  const AUFGABE = {
    "U1": 12.0,
    "R1": 100.0,
    "U2": 6.0,
    "R2": 200.0,
    "R3": 300.0,
    "antwort_U3": 8.181818181818182,
    "antwort_P2_mW": -65.45454545454545,
    "antwort_Rmax": 66.66666666666667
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

  /* Strom- und spannungsrichtige Messung: Betrag des relativen Fehlers von R_mess = U/I */
  function messung(v, plot, werte) {
    var R = v.R, RA = v.RA, RV = v.RV;
    var fehlerU = function (r) { return 100 * r / (r + RV); };       /* R ∥ R_V statt R: -R/(R+R_V) */
    var fehlerI = function (r) { return 100 * RA / r; };             /* R + R_A statt R: +R_A/R */
    var xmax = 400, ymax = 10, n = 160, pu = [], pi = [], i;
    for (i = 1; i <= n; i++) {
      var r = xmax * i / n;
      pu.push([r, Math.min(ymax, fehlerU(r))]);
      pi.push([r, Math.min(ymax, fehlerI(r))]);
    }
    var rg = Math.sqrt(RA * RV);
    var linien = [];
    if (rg < xmax) {
      linien.push({ von: [rg, 0], bis: [rg, ymax], farbe: 3, strich: 'gepunktet',
                    text: 'Grenze √(R_A·R_V) = ' + zahl(rg, 0) + ' Ω', textPos: [Math.min(rg + 6, xmax), ymax * 0.93], textAnker: 'start' });
    }
    plot.setAttribute('aria-label-live', 'Messfehler über R. Spannungsrichtig ' + zahl(fehlerU(R), 2) + ' Prozent, stromrichtig ' +
      zahl(fehlerI(R), 2) + ' Prozent bei R = ' + zahl(R, 0) + ' Ω.');
    plot.zeichne({
      xmax: xmax, ymax: ymax, linien: linien,
      serien: [{ punkte: pu, farbe: 1 }, { punkte: pi, farbe: 2, strich: 'gestrichelt' }],
      marken: [{ x: R, y: Math.min(ymax, Math.min(fehlerU(R), fehlerI(R))), lotAufX: true }]
    });
    werte.textContent = 'R = ' + zahl(R, 0) + ' Ω · spannungsrichtig: ' + zahl(R * RV / (R + RV), 2) + ' Ω gemessen (' +
      zahl(-fehlerU(R), 2) + ' %) · stromrichtig: ' + zahl(R + RA, 2) + ' Ω gemessen (+' + zahl(fehlerI(R), 2) + ' %)';
  }

  /* Zwei Quellen mit Vorwiderstand an einer Last: U_3 und die Überlagerungsanteile */
  var R1 = AUFGABE.R1, R2 = AUFGABE.R2;
  function u3(U1, U2, R3) {
    var strom = U1 / R1 + U2 / R2;
    var leitwert = 1 / R1 + 1 / R2 + 1 / R3;
    return strom / leitwert;
  }
  function ueberlagerung(v, plot, werte) {
    var U1 = v.U1, U2 = v.U2, R3 = v.R3;
    var teilU1 = u3(U1, 0, R3), teilU2 = u3(0, U2, R3), gesamt = u3(U1, U2, R3);
    var Ull = (U1 * R2 + U2 * R1) / (R1 + R2);
    var xmax = 1000, n = 100, punkte = [], i;
    for (i = 1; i <= n; i++) {
      var r3 = xmax * i / n;
      punkte.push([r3, u3(U1, U2, r3)]);
    }
    var ymax = window.LpPlot.schoenesMaximum(Math.max(Ull, 1) * 1.15);
    plot.setAttribute('aria-label-live', 'Spannung an der Last über R_3. Aktuell ' + zahl(gesamt, 2) +
      ' V, Leerlaufspannung ' + zahl(Ull, 2) + ' V.');
    plot.zeichne({
      xmax: xmax, ymax: ymax,
      linien: [{ von: [0, Ull], bis: [xmax, Ull], farbe: 2, strich: 'gestrichelt',
                 text: 'Leerlauf U_LL = ' + zahl(Ull, 2) + ' V', textPos: [xmax, Ull + ymax * 0.035], textAnker: 'end' }],
      serien: [{ punkte: punkte, farbe: 1 }],
      marken: [{ x: R3, y: gesamt, lotAufX: true, text: 'U₃ = ' + zahl(gesamt, 2) + ' V' }]
    });
    werte.textContent = 'U₃ = ' + zahl(gesamt, 3) + ' V = ' + zahl(teilU1, 3) + ' V (nur U₁) + ' + zahl(teilU2, 3) +
      ' V (nur U₂) · I₂ = ' + zahl(1000 * (U2 - gesamt) / R2, 2) + ' mA';
  }

  function aufbauen() {
    simulation('messung', messung);
    simulation('ueberlagerung', ueberlagerung);
    Array.prototype.forEach.call(document.querySelectorAll('[data-sim-legende]'), function (l) {
      var id = l.closest('[data-sim]').getAttribute('data-sim');
      l.textContent = id === 'messung'
        ? 'Durchgezogen: spannungsrichtig. Gestrichelt: stromrichtig. Gepunktet: Grenze, bei der beide Fehler gleich groß sind. Dargestellt ist der Betrag, bei 10 % abgeschnitten.'
        : 'Durchgezogen: Spannung an der Last. Gestrichelt: Leerlaufspannung der Ersatzquelle. Kreis: aktueller Wert.';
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
