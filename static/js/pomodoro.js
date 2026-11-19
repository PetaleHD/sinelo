/* Pomodoro in der Seitenleiste: Fokus/Pause einstellbar (Standard 25/5), Zeit im Seitentitel.
   Einstellungen und Lernzeit pro Thema nur im Browser (localStorage, mit try/catch).
   Die Zeit wird aus der Endzeit berechnet, damit sie in Hintergrund-Tabs nicht davonläuft. */
(function () {
  'use strict';
  var wurzel = document.querySelector('[data-pomodoro]');
  if (!wurzel) { return; }
  var S = window.SineloSpeicher;
  var anzeige = wurzel.querySelector('[data-pomo-zeit]');
  var knopfStart = wurzel.querySelector('[data-pomo-start]');
  var knopfSkip = wurzel.querySelector('[data-pomo-skip]');
  var knopfReset = wurzel.querySelector('[data-pomo-reset]');
  var modusKnoepfe = wurzel.querySelectorAll('[data-pomo-modus]');
  var feldFokus = wurzel.querySelector('[data-pomo-fokus]');
  var feldPause = wurzel.querySelector('[data-pomo-pause]');
  var feldTon = wurzel.querySelector('[data-pomo-ton]');
  var rundeText = wurzel.querySelector('[data-pomo-runde]');
  var ansage = wurzel.querySelector('[data-pomo-ansage]');
  var thema = document.body.getAttribute('data-thema') || '';
  var titelOriginal = document.title;

  var einst = S.lesen('pomodoro.einstellungen', { fokus: 25, pause: 5, ton: false });
  var modus = 'fokus';
  var laeuft = false;
  var ende = 0;            /* Zeitpunkt (ms), wann der Lauf endet */
  var rest = 0;            /* Restzeit in ms, solange pausiert */
  var runde = 1;
  var tick = null;

  function dauer(m) { return (m === 'fokus' ? einst.fokus : einst.pause) * 60000; }
  function klemme(v, lo, hi, std) {
    v = parseInt(v, 10);
    return isNaN(v) ? std : Math.max(lo, Math.min(hi, v));
  }
  function mmss(ms) {
    var s = Math.max(0, Math.ceil(ms / 1000));
    var m = Math.floor(s / 60);
    return (m < 10 ? '0' : '') + m + ':' + (s % 60 < 10 ? '0' : '') + (s % 60);
  }
  function modusName() { return modus === 'fokus' ? 'Fokus' : 'Pause'; }

  function zeichne() {
    var ms = laeuft ? ende - Date.now() : rest;
    anzeige.textContent = mmss(ms);
    modusKnoepfe.forEach(function (k) {
      var aktiv = k.getAttribute('data-pomo-modus') === modus;
      k.setAttribute('aria-pressed', aktiv ? 'true' : 'false');
    });
    knopfStart.textContent = laeuft ? 'Pause' : (rest < dauer(modus) ? 'Weiter' : 'Start');
    rundeText.textContent = 'Runde ' + runde + (gelernt() ? ' · Lernzeit hier: ' + gelernt() + ' min' : '');
    document.title = laeuft ? mmss(ms) + ' · ' + modusName() + ' – ' + titelOriginal : titelOriginal;
  }
  function gelernt() {
    var z = S.lesen('lernzeit', {});
    return thema && z[thema] ? z[thema] : 0;
  }
  function gutschreiben() {
    if (!thema || modus !== 'fokus') { return; }
    var z = S.lesen('lernzeit', {});
    z[thema] = (z[thema] || 0) + einst.fokus;
    S.schreiben('lernzeit', z);
  }
  function piep() {
    if (!einst.ton) { return; }
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      var ctx = new AC();
      var o = ctx.createOscillator();
      o.frequency.value = 660;
      o.connect(ctx.destination);
      o.start();
      o.stop(ctx.currentTime + 0.4);
    } catch (e) { /* kein Ton möglich, ist in Ordnung */ }
  }
  function stoppeTick() { if (tick) { clearInterval(tick); tick = null; } }
  function wechsle(neu, ansagen) {
    stoppeTick();
    laeuft = false;
    modus = neu;
    rest = dauer(modus);
    if (ansagen) { ansage.textContent = 'Zeit vorbei. Jetzt: ' + modusName() + '.'; }
    zeichne();
  }
  function fertig() {
    gutschreiben();
    piep();
    if (modus === 'fokus') { wechsle('pause', true); }
    else { runde += 1; wechsle('fokus', true); }
  }
  function schritt() {
    if (ende - Date.now() <= 0) { fertig(); } else { zeichne(); }
  }
  function start() {
    ansage.textContent = '';
    ende = Date.now() + rest;
    laeuft = true;
    stoppeTick();
    tick = setInterval(schritt, 250);
    zeichne();
  }
  function pausiere() {
    rest = Math.max(0, ende - Date.now());
    laeuft = false;
    stoppeTick();
    zeichne();
  }

  knopfStart.addEventListener('click', function () { if (laeuft) { pausiere(); } else { start(); } });
  knopfSkip.addEventListener('click', function () {
    if (modus === 'fokus') { wechsle('pause', false); } else { runde += 1; wechsle('fokus', false); }
  });
  knopfReset.addEventListener('click', function () { wechsle(modus, false); });
  modusKnoepfe.forEach(function (k) {
    k.addEventListener('click', function () { wechsle(k.getAttribute('data-pomo-modus'), false); });
  });
  function einstellungenAendern() {
    einst.fokus = klemme(feldFokus.value, 1, 180, 25);
    einst.pause = klemme(feldPause.value, 1, 60, 5);
    einst.ton = feldTon.checked;
    feldFokus.value = einst.fokus;
    feldPause.value = einst.pause;
    S.schreiben('pomodoro.einstellungen', einst);
    if (!laeuft) { rest = dauer(modus); }
    zeichne();
  }
  [feldFokus, feldPause, feldTon].forEach(function (f) { f.addEventListener('change', einstellungenAendern); });

  einst.fokus = klemme(einst.fokus, 1, 180, 25);
  einst.pause = klemme(einst.pause, 1, 60, 5);
  feldFokus.value = einst.fokus;
  feldPause.value = einst.pause;
  feldTon.checked = !!einst.ton;
  rest = dauer(modus);
  zeichne();
}());
