/* Reiter der Themenseite (Verstehen, Ausprobieren, Üben, Kurzfragen).
   Ohne JavaScript bleiben alle Abschnitte untereinander sichtbar und die Reiter sind Sprunglinks.
   Mit JavaScript: eine Tafel sichtbar, Pfeiltasten, Pos1/Ende, Adresse #name wird gemerkt. */
(function () {
  'use strict';
  var leiste = document.querySelector('[data-reiter]');
  if (!leiste) { return; }
  var tabs = Array.prototype.slice.call(leiste.querySelectorAll('a[href^="#"]'));
  var tafeln = tabs.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
  if (!tabs.length || tafeln.indexOf(null) !== -1) { return; }

  document.documentElement.classList.add('mit-reitern');
  leiste.setAttribute('role', 'tablist');
  tabs.forEach(function (a, i) {
    a.setAttribute('role', 'tab');
    a.id = 'reiter-' + tafeln[i].id;
    a.setAttribute('aria-controls', tafeln[i].id);
    tafeln[i].setAttribute('role', 'tabpanel');
    tafeln[i].setAttribute('aria-labelledby', a.id);
    tafeln[i].tabIndex = -1;
  });

  function zeige(i, fokus) {
    tabs.forEach(function (a, j) {
      var aktiv = i === j;
      a.setAttribute('aria-selected', aktiv ? 'true' : 'false');
      a.tabIndex = aktiv ? 0 : -1;
      if (aktiv) { a.setAttribute('aria-current', 'page'); } else { a.removeAttribute('aria-current'); }
      tafeln[j].hidden = !aktiv;
    });
    if (fokus) { tabs[i].focus(); }
    /* Diagramme messen ihre Breite, wenn sie sichtbar werden */
    window.dispatchEvent(new Event('resize'));
  }
  function ausHash() {
    var name = window.location.hash.slice(1);
    var i = tafeln.findIndex(function (t) { return t.id === name; });
    return i === -1 ? 0 : i;
  }

  tabs.forEach(function (a, i) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      try { history.replaceState(null, '', '#' + tafeln[i].id); } catch (err) { /* ignorieren */ }
      zeige(i, false);
    });
    a.addEventListener('keydown', function (e) {
      var ziel = null;
      if (e.key === 'ArrowRight') { ziel = (i + 1) % tabs.length; }
      else if (e.key === 'ArrowLeft') { ziel = (i - 1 + tabs.length) % tabs.length; }
      else if (e.key === 'Home') { ziel = 0; }
      else if (e.key === 'End') { ziel = tabs.length - 1; }
      if (ziel !== null) {
        e.preventDefault();
        try { history.replaceState(null, '', '#' + tafeln[ziel].id); } catch (err) { /* ignorieren */ }
        zeige(ziel, true);
      }
    });
  });
  window.addEventListener('hashchange', function () { zeige(ausHash(), false); });
  zeige(ausHash(), false);
}());
