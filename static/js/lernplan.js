/* To-dos und Lernplan in der Seitenleiste, nur im Browser (localStorage, mit try/catch).
   Aufgaben: Text, optional Fälligkeit, abhaken, entfernen. Dazu das Klausurdatum mit Tageszähler. */
(function () {
  'use strict';
  var wurzel = document.querySelector('[data-lernplan]');
  if (!wurzel) { return; }
  var S = window.SineloSpeicher;
  var liste = wurzel.querySelector('[data-lp-liste]');
  var leer = wurzel.querySelector('[data-lp-leer]');
  var formular = wurzel.querySelector('[data-lp-form]');
  var feldText = wurzel.querySelector('[data-lp-text]');
  var feldDatum = wurzel.querySelector('[data-lp-datum]');
  var knopfNeu = wurzel.querySelector('[data-lp-neu]');
  var knopfThema = wurzel.querySelector('[data-lp-thema]');
  var feldKlausur = wurzel.querySelector('[data-lp-klausur]');
  var klausurText = wurzel.querySelector('[data-lp-klausur-text]');
  var zaehler = wurzel.querySelector('[data-lp-zaehler]');
  var themaTitel = document.body.getAttribute('data-thema-titel') || '';

  var aufgaben = S.lesen('lernplan.aufgaben', []);
  if (!Array.isArray(aufgaben)) { aufgaben = []; }

  function heute() {
    var d = new Date();
    return new Date(d.getFullYear(), d.getMonth(), d.getDate());
  }
  function tageBis(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || '');
    if (!m) { return null; }
    var ziel = new Date(+m[1], +m[2] - 1, +m[3]);
    return Math.round((ziel - heute()) / 86400000);
  }
  function faelligText(iso) {
    var t = tageBis(iso);
    if (t === null) { return { text: '', warn: false }; }
    if (t < 0) { return { text: 'überfällig', warn: true }; }
    if (t === 0) { return { text: 'heute', warn: false }; }
    if (t === 1) { return { text: 'morgen', warn: false }; }
    return { text: 'in ' + t + ' Tagen', warn: false };
  }
  function speichern() { S.schreiben('lernplan.aufgaben', aufgaben); }

  function zeichne() {
    liste.textContent = '';
    aufgaben.forEach(function (a) {
      var li = document.createElement('li');
      li.className = 'lp-aufgabe' + (a.erledigt ? ' erledigt' : '');
      var label = document.createElement('label');
      var cb = document.createElement('input');
      cb.type = 'checkbox';
      cb.checked = !!a.erledigt;
      cb.addEventListener('change', function () { a.erledigt = cb.checked; speichern(); zeichne(); });
      var text = document.createElement('span');
      text.className = 'lp-text';
      text.textContent = a.text;
      label.appendChild(cb);
      label.appendChild(text);
      li.appendChild(label);
      var f = a.erledigt ? { text: '', warn: false } : faelligText(a.faellig);
      if (f.text) {
        var s = document.createElement('span');
        s.className = 'meta' + (f.warn ? ' warn' : '');
        s.textContent = f.text;
        li.appendChild(s);
      }
      var weg = document.createElement('button');
      weg.type = 'button';
      weg.className = 'icon-knopf';
      weg.setAttribute('aria-label', 'Aufgabe entfernen: ' + a.text);
      weg.innerHTML = '<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" focusable="false"><path d="M5 5l10 10M15 5L5 15" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>';
      weg.addEventListener('click', function () {
        aufgaben = aufgaben.filter(function (x) { return x !== a; });
        speichern();
        zeichne();
      });
      li.appendChild(weg);
      liste.appendChild(li);
    });
    leer.hidden = aufgaben.length > 0;
    var offen = aufgaben.filter(function (a) { return !a.erledigt; }).length;
    zaehler.textContent = '(' + offen + ' offen)';
  }
  function hinzufuegen(text, datum) {
    text = (text || '').trim();
    if (!text) { return false; }
    aufgaben.push({ id: Date.now() + '-' + aufgaben.length, text: text.slice(0, 120), erledigt: false, faellig: datum || '' });
    speichern();
    zeichne();
    return true;
  }

  knopfNeu.addEventListener('click', function () {
    var zu = formular.hidden;
    formular.hidden = !zu;
    knopfNeu.setAttribute('aria-expanded', zu ? 'true' : 'false');
    if (zu) { feldText.focus(); }
  });
  formular.addEventListener('submit', function (e) {
    e.preventDefault();
    if (hinzufuegen(feldText.value, feldDatum.value)) {
      feldText.value = '';
      feldDatum.value = '';
      feldText.focus();
    }
  });
  if (knopfThema) {
    if (themaTitel) {
      knopfThema.addEventListener('click', function () { hinzufuegen(themaTitel, ''); });
    } else {
      knopfThema.hidden = true;
    }
  }

  function klausurZeigen() {
    var t = tageBis(feldKlausur.value);
    if (t === null) { klausurText.textContent = 'Klausurdatum eintragen, dann zählt der Tageszähler mit.'; }
    else if (t < 0) { klausurText.textContent = 'Das Klausurdatum liegt in der Vergangenheit.'; }
    else if (t === 0) { klausurText.textContent = 'Klausur heute.'; }
    else { klausurText.textContent = 'Klausur in ' + t + (t === 1 ? ' Tag.' : ' Tagen.'); }
  }
  feldKlausur.value = S.lesen('lernplan.klausur', '') || '';
  feldKlausur.addEventListener('change', function () {
    S.schreiben('lernplan.klausur', feldKlausur.value);
    klausurZeigen();
  });
  klausurZeigen();
  zeichne();
}());
