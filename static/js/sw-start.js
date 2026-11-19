/* Registriert den Service Worker für den Offline-Betrieb (nur über HTTPS oder localhost). */
(function () {
  'use strict';
  if (!('serviceWorker' in navigator)) { return; }
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('/sw.js').catch(function () { /* Offline-Modus bleibt aus */ });
  });
}());
