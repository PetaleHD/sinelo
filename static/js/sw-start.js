/* Offline-Speicher erst nach ausdrücklicher Auswahl einrichten. */
(function () {
  'use strict';
  var speicher = window.SineloSpeicher;
  var serviceWorker = navigator.serviceWorker;
  var caches = window.caches;
  var verfuegbar = window.isSecureContext && serviceWorker && caches &&
    (window.location.protocol === 'https:' || window.location.hostname === 'localhost');
  var an = speicher.lesen('offline', false) === true;
  var offline = document.querySelector('[data-offline]');
  var knopf = offline.querySelector('[data-offline-knopf]');
  var status = offline.querySelector('[data-offline-status]');

  function anzeigen(zustand) {
    knopf.textContent = offline.getAttribute(an ? 'data-text-an' : 'data-text-aus');
    status.textContent = offline.getAttribute('data-status-' + zustand);
  }

  function ignorieren() {}

  function entfernen() {
    return Promise.resolve().then(function () {
      if (!serviceWorker) { return; }
      return serviceWorker.getRegistrations().then(function (registrierungen) {
        return Promise.all(registrierungen.map(function (registrierung) {
          return Promise.resolve().then(function () {
            return registrierung.unregister();
          }).catch(ignorieren);
        }));
      });
    }).catch(ignorieren).then(function () {
      if (!caches) { return; }
      return caches.keys().then(function (namen) {
        return Promise.all(namen.filter(function (name) {
          return name.indexOf('sinelo-') === 0;
        }).map(function (name) {
          return Promise.resolve().then(function () {
            return caches.delete(name);
          }).catch(ignorieren);
        }));
      });
    }).catch(ignorieren);
  }

  function einrichten() {
    return Promise.resolve().then(function () {
      return serviceWorker.register('/sw.js');
    }).then(function (registrierung) {
      return new Promise(function (resolve, reject) {
        var worker = registrierung.installing;

        function zustandPruefen() {
          if (worker.state === 'redundant') {
            worker.removeEventListener('statechange', zustandPruefen);
            reject();
          }
        }

        if (worker && !registrierung.active) {
          worker.addEventListener('statechange', zustandPruefen);
          zustandPruefen();
        }
        serviceWorker.ready.then(function () {
          if (worker) { worker.removeEventListener('statechange', zustandPruefen); }
          resolve();
        }, reject);
      });
    }).then(function () {
      anzeigen('an');
    }).catch(function () {
      an = false;
      speicher.schreiben('offline', false);
      anzeigen('fehler');
      return entfernen();
    });
  }

  if (!verfuegbar) {
    knopf.hidden = true;
    anzeigen('nicht-moeglich');
    if (!an) { entfernen(); }
    return;
  }

  knopf.addEventListener('click', function () {
    knopf.disabled = true;
    if (an) {
      an = false;
      speicher.schreiben('offline', false);
      entfernen().then(function () {
        anzeigen('aus');
        knopf.disabled = false;
      });
    } else if (speicher.schreiben('offline', true)) {
      an = true;
      einrichten().then(function () { knopf.disabled = false; });
    } else {
      anzeigen('fehler');
      knopf.disabled = false;
    }
  });

  knopf.disabled = true;
  anzeigen('aus');
  (an ? einrichten() : entfernen()).then(function () { knopf.disabled = false; });
}());
