/* Kleiner Speicher-Helfer: localStorage nur im Browser, immer mit try/catch.
   Kann der Speicher fehlen (privates Fenster, gesperrt), läuft alles ohne Speichern weiter. */
(function () {
  'use strict';
  var PRAEFIX = 'sinelo.';
  window.SineloSpeicher = {
    lesen: function (schluessel, standard) {
      try {
        var roh = window.localStorage.getItem(PRAEFIX + schluessel);
        return roh === null ? standard : JSON.parse(roh);
      } catch (e) {
        return standard;
      }
    },
    schreiben: function (schluessel, wert) {
      try {
        window.localStorage.setItem(PRAEFIX + schluessel, JSON.stringify(wert));
        return true;
      } catch (e) {
        return false;
      }
    }
  };
  /* Zahl mit Dezimalkomma ausgeben */
  window.SineloZahl = function (x, nachkomma) {
    return Number(x).toFixed(nachkomma).replace('.', ',');
  };
}());
