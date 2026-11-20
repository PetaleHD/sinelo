/* Sinelo-Editor: Oberfläche. Ohne Fremdbibliotheken, ohne innerHTML für Daten (nur textContent/DOM). */
(function () {
  'use strict';

  var CSRF = (document.querySelector('meta[name="sinelo-csrf"]') || {}).content || '';
  var $ = function (sel, wurzel) { return (wurzel || document).querySelector(sel); };
  var $$ = function (sel, wurzel) { return Array.prototype.slice.call((wurzel || document).querySelectorAll(sel)); };

  var z = {
    uebersicht: null,       // Module, Bilder, Zweig
    seite: null,            // {modul, thema}
    daten: null,            // {meta, inhalt, aufgaben, kurzfragen, stand, widget}
    einstellungen: null,    // Formularstand der Einstellungen
    geaendert: false,
    landkarte: null,
    vorschauTimer: null,
    laufTimer: null,
    ladeNr: 0,              // jede Seitenauswahl zählt hoch; ältere Antworten werden verworfen
    revision: 0,            // jede Eingabe zählt hoch; nach dem Speichern nur übernehmen, wenn unverändert
    sx: null,               // Bereich Seiten offen: {d (Daten vom Server), welche, dirty}
    seitenListe: [],        // feste und freie Seiten für die Liste links
    beschaeftigt: false     // Laden oder Speichern läuft: keine zweite Schreibaktion
  };
  var STATUS_TEXT = { 'nicht geprueft': 'Entwurf', 'im council': 'im Council', 'freigegeben': 'freigegeben' };

  /* ---------- Hilfen ---------- */

  function el(tag, attrs, kinder) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      var v = attrs[k];
      if (v === null || v === undefined || v === false) { return; }
      if (k === 'text') { e.textContent = v; } else if (k === 'klasse') { e.className = v; } else if (k.slice(0, 2) === 'on') {
        e.addEventListener(k.slice(2), v);
      } else if (k === 'wert') { e.value = v; } else { e.setAttribute(k, v === true ? '' : String(v)); }
    });
    (kinder || []).forEach(function (k) { if (k) { e.appendChild(typeof k === 'string' ? document.createTextNode(k) : k); } });
    return e;
  }

  function leeren(e) { while (e.firstChild) { e.removeChild(e.firstChild); } }

  function melde(text, art) {
    var m = $('[data-meldung]');
    m.textContent = text;
    m.className = 'ed-meldung' + (art ? ' ' + art : '');
    m.hidden = false;
    clearTimeout(melde.t);
    melde.t = setTimeout(function () { m.hidden = true; }, art === 'fehler' ? 9000 : 4000);
  }

  function api(methode, pfad, daten) {
    var opt = { method: methode, credentials: 'same-origin', headers: { 'Accept': 'application/json' }, cache: 'no-store' };
    if (daten !== undefined) {
      opt.headers['Content-Type'] = 'application/json';
      opt.headers['X-Sinelo-Csrf'] = CSRF;
      opt.body = JSON.stringify(daten);
    }
    return fetch(pfad, opt).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!r.ok) { throw new Error(j.fehler || ('Fehler ' + r.status)); }
        return j;
      });
    }, function () {
      throw new Error('Keine Verbindung oder Anmeldung abgelaufen. Bitte die Seite neu laden.');
    });
  }

  function seitePfad() { return '/api/seite/' + z.seite.modul + '/' + z.seite.thema; }

  function geaendert(ja) {
    z.geaendert = ja;
    if (ja) { z.revision += 1; }
    $('[data-geaendert]').hidden = !ja;
    $('[data-geaendert-sx]').hidden = !ja;
    if (ja) { vorschauBald(); }
  }

  window.addEventListener('beforeunload', function (e) {
    if (z.geaendert) { e.preventDefault(); e.returnValue = ''; }
  });

  function ansicht(name) {
    if (name !== 'seiten') { z.sx = null; }
    $$('[data-ansicht]').forEach(function (s) { s.hidden = s.getAttribute('data-ansicht') !== name; });
  }

  function verwerfenOk() {
    return !z.geaendert || window.confirm('Ungespeicherte Änderungen verwerfen?');
  }

  /* Formularfeld: Beschriftung + Eingabe; setze(wert) wird bei jeder Eingabe aufgerufen */
  function feld(beschriftung, wert, setze, opt) {
    opt = opt || {};
    var eingabe;
    if (opt.zeilen) {
      eingabe = el('textarea', { klasse: 'ed-eingabe' + (opt.mono ? ' mono' : ''), rows: opt.zeilen, maxlength: opt.max || null });
      eingabe.value = wert === undefined || wert === null ? '' : wert;
    } else if (opt.auswahl) {
      eingabe = el('select', { klasse: 'ed-eingabe' });
      opt.auswahl.forEach(function (o) {
        var option = el('option', { value: o[0], text: o[1], disabled: o[2] ? true : null });
        if (o[0] === wert) { option.selected = true; }
        eingabe.appendChild(option);
      });
    } else {
      eingabe = el('input', { klasse: 'ed-eingabe' + (opt.mono ? ' mono' : ''), type: opt.typ || 'text',
        inputmode: opt.typ === 'number' ? 'decimal' : null, step: opt.typ === 'number' ? 'any' : null, maxlength: opt.max || null });
      eingabe.value = wert === undefined || wert === null ? '' : String(wert);
    }
    eingabe.addEventListener(opt.auswahl ? 'change' : 'input', function () { setze(eingabe.value, eingabe); });
    return el('label', { klasse: 'ed-feld' + (opt.breit ? ' breit' : '') }, [el('span', { text: beschriftung }), eingabe]);
  }

  function knopf(text, aktion, klasse, titel) {
    return el('button', { type: 'button', klasse: 'knopf ' + (klasse || 'sekundaer'), text: text, title: titel || null, onclick: aktion });
  }

  /* Liste mit Verschieben/Entfernen; liste ist ein Array, neuZeichnen baut den Bereich neu */
  function listenknoepfe(liste, i, neuZeichnen) {
    return el('div', { klasse: 'ed-zeilenknoepfe' }, [
      knopf('↑', function () { if (i > 0) { var t = liste[i - 1]; liste[i - 1] = liste[i]; liste[i] = t; geaendert(true); neuZeichnen(); } }, 'sekundaer klein', 'nach oben'),
      knopf('↓', function () { if (i < liste.length - 1) { var t = liste[i + 1]; liste[i + 1] = liste[i]; liste[i] = t; geaendert(true); neuZeichnen(); } }, 'sekundaer klein', 'nach unten'),
      knopf('Entfernen', function () { if (window.confirm('Wirklich entfernen?')) { liste.splice(i, 1); geaendert(true); neuZeichnen(); } }, 'warn klein')
    ]);
  }

  function zahlOderText(v) {
    var t = String(v).trim().replace(',', '.').replace('−', '-');
    if (t === '' || !/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(t)) { return v; }
    return parseFloat(t);
  }

  /* ---------- Übersicht ---------- */

  function ladeUebersicht() {
    return api('GET', '/api/uebersicht').then(function (u) {
      z.uebersicht = u;
      zeichneListe();
      zeichneBilder();
      var hinweis = $('[data-zweig-hinweis]');
      if (u.zweig !== u.zweig_soll) {
        hinweis.textContent = 'Im Repo ist der Zweig „' + u.zweig + '“ ausgecheckt. Speichern geht nur auf „' + u.zweig_soll + '“.';
        hinweis.hidden = false;
      } else { hinweis.hidden = true; }
      $('[data-entwurf-regel]').textContent = u.entwuerfe_veroeffentlichen
        ? 'Entwürfe werden mit veröffentlicht (die Seite liegt hinter Cloudflare Access).'
        : 'Nur freigegebene Seiten: Solange eine Seite Entwurf ist, wird nicht veröffentlicht.';
    }).catch(function (e) { melde(e.message, 'fehler'); });
  }

  function zeichneSeitenBlock() {
    var liste = $('[data-seiten-liste]');
    leeren(liste);
    z.seitenListe.concat([{ name: 'allgemein', label: 'Fuß und Hinweise' }]).forEach(function (s) {
      var aktiv = z.sx && z.sx.welche === s.name;
      liste.appendChild(el('li', {}, [el('button', { type: 'button', klasse: 'ed-thema' + (aktiv ? ' aktiv' : ''),
        'aria-current': aktiv ? 'page' : null, 'data-aktion': 'seiten', 'data-welche': s.name, text: s.label })]));
    });
  }

  function zeichneListe() {
    zeichneSeitenBlock();
    var wurzel = $('[data-liste]');
    leeren(wurzel);
    z.uebersicht.module.forEach(function (m) {
      var liste = el('ul', { klasse: 'ed-themen' });
      m.themen.forEach(function (t) {
        var aktiv = z.seite && z.seite.modul === m.id && z.seite.thema === t.id;
        var inhalt;
        if (t.artefakt) {
          inhalt = el('button', { type: 'button', klasse: 'ed-thema' + (aktiv ? ' aktiv' : ''), 'aria-current': aktiv ? 'page' : null,
            onclick: function () { oeffneSeite(m.id, t.id); } }, [
            el('span', { text: t.titel }),
            el('span', { klasse: 'tag' + (t.council === 'freigegeben' ? '' : ' leise'), text: STATUS_TEXT[t.council] || t.council })
          ]);
        } else {
          inhalt = el('span', { klasse: 'ed-thema aus', text: t.titel + ' (ohne Seite)' });
        }
        liste.appendChild(el('li', {}, [inhalt]));
      });
      wurzel.appendChild(el('div', { klasse: 'ed-modul' }, [el('h2', { text: m.titel }), liste]));
    });
  }

  /* ---------- Seite öffnen ---------- */

  function oeffneSeite(modul, thema) {
    if (!verwerfenOk()) { return; }
    var nr = ++z.ladeNr;
    z.beschaeftigt = true;
    api('GET', '/api/seite/' + modul + '/' + thema).then(function (d) {
      if (nr !== z.ladeNr) { return; }              /* inzwischen andere Seite gewählt */
      z.seite = { modul: modul, thema: thema };       /* Kennung und Daten gemeinsam übernehmen */
      setzeDaten(d, d.stand);
      ansicht('seite');
      zeichneListe();
      reiter('text');
      vorschau();
    }).catch(function (e) { melde(e.message, 'fehler'); }).then(function () {
      if (nr === z.ladeNr) { z.beschaeftigt = false; }
    });
  }

  function setzeDaten(d, stand) {
    z.daten = { meta: d.meta, inhalt: d.inhalt, aufgaben: d.aufgaben || { aufgaben: [] },
      kurzfragen: d.kurzfragen || { fragen: [] }, stand: stand, widget: d.widget };
    var m = d.meta;
    z.einstellungen = {
      titel: m.titel.de, kurzbeschreibung: (m.kurzbeschreibung || {}).de || '', modulbezug: (m.modulbezug || {}).de || '',
      lernziele: ((m.lernziele || {}).de || []).join('\n'), pfad: (m.pfad || []).join('\n'),
      aufwand_min: m.aufwand_min, version: m.version, status: (m.council || {}).status || 'nicht geprueft'
    };
    $('[data-seite-pfad]').textContent = z.seite.modul + ' / ' + z.seite.thema;
    $('[data-seite-titel]').textContent = m.titel.de;
    $('[data-seite-status]').textContent = STATUS_TEXT[z.einstellungen.status] || z.einstellungen.status;
    $('[data-inhalt]').value = d.inhalt;
    zeichneAufgaben();
    zeichneKurzfragen();
    zeichneEinstellungen();
    geaendert(false);
  }

  function reiter(name) {
    $$('[data-reiter]').forEach(function (b) { b.setAttribute('aria-selected', String(b.getAttribute('data-reiter') === name)); });
    $$('[data-panel]').forEach(function (p) { p.hidden = p.getAttribute('data-panel') !== name; });
    if (name === 'verlauf') { ladeVerlauf(); }
  }

  /* ---------- Aufgaben ---------- */

  function zeichneAufgaben() {
    var wurzel = $('[data-aufgaben]');
    leeren(wurzel);
    var liste = z.daten.aufgaben.aufgaben;
    liste.forEach(function (a, i) {
      var kasten = el('fieldset', { klasse: 'ed-kasten' }, [el('legend', { text: 'Aufgabe ' + (i + 1) })]);
      kasten.appendChild(listenknoepfe(liste, i, zeichneAufgaben));
      kasten.appendChild(feld('Überschrift', a.titel, function (v) { a.titel = v; geaendert(true); }, { max: 120 }));
      kasten.appendChild(feld('Aufgabenstellung (Markdown, Formeln mit $…$)', a.text, function (v) { a.text = v; geaendert(true); }, { zeilen: 8, mono: true, breit: true }));

      var schritte = el('div', { klasse: 'ed-unterliste' }, [el('h3', { text: 'Lösungsschritte' })]);
      a.schritte.forEach(function (s, j) {
        var sk = el('fieldset', { klasse: 'ed-kasten innen' }, [el('legend', { text: 'Schritt ' + (j + 1) })]);
        sk.appendChild(listenknoepfe(a.schritte, j, zeichneAufgaben));
        sk.appendChild(feld('Titel', s.titel, function (v) { s.titel = v; geaendert(true); }, { max: 200 }));
        sk.appendChild(feld('Hinweis (vor dem Aufklappen)', s.hinweis || '', function (v) { s.hinweis = v; geaendert(true); }, { max: 600 }));
        var offen = el('input', { type: 'checkbox' });
        offen.checked = !!s.offen;
        offen.addEventListener('change', function () { s.offen = offen.checked; geaendert(true); });
        sk.appendChild(el('label', { klasse: 'ed-feld ed-haken' }, [offen, el('span', { text: 'von Anfang an aufgeklappt' })]));
        sk.appendChild(feld('Formeln (TeX, je Zeile eine abgesetzte Formel)', (s.formeln || []).join('\n'), function (v) {
          s.formeln = v.split('\n').map(function (x) { return x.trim(); }).filter(Boolean); geaendert(true);
        }, { zeilen: 3, mono: true, breit: true }));
        sk.appendChild(feld('Erklärung (Markdown)', s.erklaerung || '', function (v) { s.erklaerung = v; geaendert(true); }, { zeilen: 4, mono: true, breit: true }));
        schritte.appendChild(sk);
      });
      schritte.appendChild(knopf('Schritt hinzufügen', function () {
        a.schritte.push({ titel: 'Neuer Schritt', hinweis: '', offen: false, formeln: [], erklaerung: '' }); geaendert(true); zeichneAufgaben();
      }));
      kasten.appendChild(schritte);

      var antworten = el('div', { klasse: 'ed-unterliste' }, [el('h3', { text: 'Antwortfelder' })]);
      a.antworten.forEach(function (w, j) {
        var wk = el('fieldset', { klasse: 'ed-kasten innen' }, [el('legend', { text: 'Antwortfeld ' + (j + 1) })]);
        wk.appendChild(listenknoepfe(a.antworten, j, zeichneAufgaben));
        wk.appendChild(feld('Beschriftung (erlaubt: <i>, <sub>, <sup>, $…$)', w.beschriftung, function (v) { w.beschriftung = v; geaendert(true); }, { max: 400, breit: true }));
        var reihe = el('div', { klasse: 'ed-reihe' });
        reihe.appendChild(feld('Sollwert', w.richtig, function (v) { w.richtig = zahlOderText(v); geaendert(true); }, { typ: 'text', mono: true }));
        reihe.appendChild(feld('Toleranz in %', w.toleranz, function (v) { w.toleranz = zahlOderText(v); geaendert(true); }, { typ: 'text', mono: true }));
        reihe.appendChild(feld('Einheit', w.einheit || '', function (v) { w.einheit = v; geaendert(true); }, { max: 30 }));
        wk.appendChild(reihe);
        wk.appendChild(feld('Hinweis bei falscher Antwort', w.hinweis_falsch || '', function (v) { w.hinweis_falsch = v; geaendert(true); }, { max: 600, breit: true }));
        antworten.appendChild(wk);
      });
      antworten.appendChild(knopf('Antwortfeld hinzufügen', function () {
        a.antworten.push({ beschriftung: 'Deine Antwort', richtig: 1, toleranz: 1, einheit: '', hinweis_falsch: '' }); geaendert(true); zeichneAufgaben();
      }));
      kasten.appendChild(antworten);
      wurzel.appendChild(kasten);
    });
  }

  /* ---------- Kurzfragen ---------- */

  function zeichneKurzfragen() {
    var wurzel = $('[data-kurzfragen]');
    leeren(wurzel);
    var liste = z.daten.kurzfragen.fragen;
    liste.forEach(function (q, i) {
      var kasten = el('fieldset', { klasse: 'ed-kasten' }, [el('legend', { text: 'Kurzfrage ' + (i + 1) })]);
      kasten.appendChild(listenknoepfe(liste, i, zeichneKurzfragen));
      kasten.appendChild(feld('Frage', q.frage, function (v) { q.frage = v; geaendert(true); }, { zeilen: 2, breit: true, max: 1000 }));
      var name = 'kf-' + i + '-' + Math.random().toString(36).slice(2);
      var optionen = el('div', { klasse: 'ed-optionen', role: 'group', 'aria-label': 'Antworten, die richtige markieren' });
      q.optionen.forEach(function (o, j) {
        var radio = el('input', { type: 'radio', name: name, 'aria-label': 'Antwort ' + (j + 1) + ' ist richtig' });
        radio.checked = q.richtig === j;
        radio.addEventListener('change', function () { q.richtig = j; geaendert(true); });
        var text = el('input', { klasse: 'ed-eingabe', type: 'text', maxlength: 500, 'aria-label': 'Antwort ' + (j + 1) });
        text.value = o;
        text.addEventListener('input', function () { q.optionen[j] = text.value; geaendert(true); });
        var weg = knopf('×', function () {
          if (q.optionen.length <= 2) { melde('Mindestens zwei Antworten', 'fehler'); return; }
          q.optionen.splice(j, 1);
          if (q.richtig === j) { q.richtig = 0; } else if (q.richtig > j) { q.richtig -= 1; }
          geaendert(true); zeichneKurzfragen();
        }, 'warn klein', 'Antwort entfernen');
        optionen.appendChild(el('div', { klasse: 'ed-option' }, [radio, text, weg]));
      });
      kasten.appendChild(optionen);
      kasten.appendChild(knopf('Antwort hinzufügen', function () {
        if (q.optionen.length >= 8) { return; } q.optionen.push(''); geaendert(true); zeichneKurzfragen();
      }));
      kasten.appendChild(feld('Erklärung (nach dem Prüfen)', q.erklaerung || '', function (v) { q.erklaerung = v; geaendert(true); }, { zeilen: 2, breit: true, max: 2000 }));
      wurzel.appendChild(kasten);
    });
  }

  /* ---------- Einstellungen ---------- */

  function zeichneEinstellungen() {
    var wurzel = $('[data-einstellungen]');
    leeren(wurzel);
    var e = z.einstellungen;
    var setze = function (k) { return function (v) { e[k] = v; geaendert(true); }; };
    wurzel.appendChild(feld('Titel', e.titel, setze('titel'), { max: 160, breit: true }));
    wurzel.appendChild(feld('Kurzbeschreibung', e.kurzbeschreibung, setze('kurzbeschreibung'), { zeilen: 2, breit: true, max: 400 }));
    wurzel.appendChild(feld('Lernziele (je Zeile eins)', e.lernziele, setze('lernziele'), { zeilen: 4, breit: true }));
    wurzel.appendChild(feld('Modulbezug', e.modulbezug, setze('modulbezug'), { zeilen: 2, breit: true, max: 400 }));
    wurzel.appendChild(feld('Pfad über dem Titel (je Zeile eine Stufe)', e.pfad, setze('pfad'), { zeilen: 3 }));
    var reihe = el('div', { klasse: 'ed-reihe' });
    reihe.appendChild(feld('Aufwand in Minuten', e.aufwand_min, function (v) { e.aufwand_min = parseInt(v, 10); geaendert(true); }, { typ: 'number' }));
    reihe.appendChild(feld('Version', e.version, setze('version'), { mono: true, max: 20 }));
    reihe.appendChild(feld('Status', e.status, setze('status'), { auswahl: [
      ['nicht geprueft', 'Entwurf'], ['im council', 'im Council'], ['freigegeben', 'freigegeben (nur über den Council)', e.status !== 'freigegeben']
    ] }));
    wurzel.appendChild(reihe);
    wurzel.appendChild(el('p', { klasse: 'ed-hilfe', text: 'Simulation (widget.js): ' + (z.daten.widget ? 'vorhanden, wird im Repo gepflegt.' : 'keine.') +
      ' Rechenwerte für die Nachrechnung (artefakt.json „aufgabe“) und pruefung.py werden im Repo gepflegt.' }));
  }

  function metaAusEinstellungen() {
    var e = z.einstellungen;
    var zeilen = function (t) { return String(t).split('\n').map(function (x) { return x.trim(); }).filter(Boolean); };
    return { titel: e.titel, kurzbeschreibung: e.kurzbeschreibung, modulbezug: e.modulbezug, lernziele: zeilen(e.lernziele),
      pfad: zeilen(e.pfad), aufwand_min: e.aufwand_min, version: e.version, status: e.status };
  }

  function teile() {
    return { inhalt: $('[data-inhalt]').value, aufgaben: z.daten.aufgaben, kurzfragen: z.daten.kurzfragen, meta: metaAusEinstellungen() };
  }

  /* ---------- Speichern, Vorschau ---------- */

  function speichern() {
    if (!z.seite || z.beschaeftigt) { return; }
    var seite = z.seite, nr = z.ladeNr, revision = z.revision, pfad = seitePfad();
    var d = teile();
    d.stand = z.daten.stand;
    d.nachricht = $('[data-nachricht]').value.trim();
    z.beschaeftigt = true;
    api('POST', pfad + '/speichern', d).then(function (r) {
      melde(r.commit ? 'Gespeichert (Commit ' + r.commit.slice(0, 9) + ').' : 'Keine Änderung.', 'ok');
      if (nr !== z.ladeNr || z.seite !== seite) { return null; }
      $('[data-nachricht]').value = '';
      if (z.revision !== revision) {                 /* während des Speicherns weitergeschrieben: Eingaben behalten */
        z.daten.stand = r.stand;
        return null;
      }
      return api('GET', pfad).then(function (neu) {
        if (nr !== z.ladeNr || z.revision !== revision) { z.daten.stand = neu.stand; return; }
        setzeDaten(neu, neu.stand); ladeUebersicht(); vorschau();
      });
    }).catch(function (e) { melde(e.message, 'fehler'); }).then(function () { z.beschaeftigt = false; });
  }

  function vorschauBald() {
    clearTimeout(z.vorschauTimer);
    z.vorschauTimer = setTimeout(vorschau, 1500);
  }

  function vorschau() {
    var sx = z.sx;
    if (!sx && (!z.seite || !z.daten)) { return; }
    var fehler = $('[data-vorschau-fehler]');
    var nr = z.ladeNr;
    var anfrage;
    if (sx) {
      var name = sx.welche === 'allgemein' ? 'startseite' : sx.welche, sd = sxSeite(name);
      anfrage = api('POST', '/api/seiten/vorschau', { seite: name, kopf: sd.kopf, text: sd.text, recht: sx.d.recht, allgemein: sx.d.allgemein });
    } else {
      anfrage = api('POST', seitePfad() + '/vorschau', teile());
    }
    anfrage.then(function (r) {
      if (nr !== z.ladeNr || (sx && z.sx !== sx)) { return; }
      fehler.hidden = true;
      $('[data-vorschau]').src = r.url;
      var tab = $('[data-vorschau-tab]');
      tab.href = r.url;
      tab.hidden = false;
    }).catch(function (e) {
      fehler.textContent = 'Noch nicht gültig: ' + e.message;
      fehler.hidden = false;
    });
  }

  /* ---------- Seiten: feste und freie Seiten, Angaben, Fuß ---------- */

  var KOPFFELDER_FREI = [['fussmenue', 'Link im Fuß der Website']];

  function ladeSeitenListe() {
    return api('GET', '/api/seiten').then(function (d) {
      z.seitenListe = d.seiten.map(function (s) { return { name: s.name, label: s.label, fest: s.fest }; });
      zeichneListe();
      return d;
    }).catch(function (e) { melde(e.message, 'fehler'); });
  }

  function oeffneSeiten(welche) {
    if (z.sx) { zeigeSeiten(welche); return; }                 /* gleiche Daten, andere Seite */
    if (!verwerfenOk()) { return; }
    var nr = ++z.ladeNr;
    z.beschaeftigt = true;
    api('GET', '/api/seiten').then(function (d) {
      if (nr !== z.ladeNr) { return; }
      z.seite = null;
      ansicht('seiten');
      z.sx = { d: d, welche: welche, dirty: { seiten: {}, recht: false, allgemein: false } };
      z.seitenListe = d.seiten.map(function (s) { return { name: s.name, label: s.label, fest: s.fest }; });
      geaendert(false);
      zeigeSeiten(welche);
    }).catch(function (e) { melde(e.message, 'fehler'); }).then(function () {
      if (nr === z.ladeNr) { z.beschaeftigt = false; }
    });
  }

  function sxSeite(name) {
    return z.sx.d.seiten.filter(function (s) { return s.name === name; })[0];
  }

  function sxMarkiere(was, name) {
    if (was === 'seite') { z.sx.dirty.seiten[name] = true; } else { z.sx.dirty[was] = true; }
    geaendert(true);
  }

  function sxHinweise() {
    var d = z.sx.d, box = $('[data-sx-warnungen]');
    leeren(box);
    d.warnungen.forEach(function (w) { box.appendChild(el('li', { text: w })); });
    box.hidden = !d.warnungen.length;
  }

  function zeigeSeiten(welche) {
    var sx = z.sx, d = sx.d;
    sx.welche = welche;
    zeichneListe();
    var istAllg = welche === 'allgemein';
    $('[data-sx-seite]').hidden = istAllg;
    $('[data-sx-allgemein]').hidden = !istAllg;
    sxHinweise();
    if (istAllg) {
      $('[data-sx-titel]').textContent = 'Fuß und Hinweise';
      zeichneAllgemein();
    } else {
      var s = sxSeite(welche);
      $('[data-sx-titel]').textContent = s.label;
      $('[data-sx-adresse]').textContent = s.url;
      var kopf = $('[data-sx-kopf]');
      leeren(kopf);
      d.kopf_felder.forEach(function (f) {
        kopf.appendChild(feld(f.beschriftung + (f.pflicht ? ' *' : ''), s.kopf[f.name] || '', function (v) {
          s.kopf[f.name] = v; sxMarkiere('seite', welche);
        }, { max: f.max, breit: true }));
      });
      if (!s.fest) {
        kopf.appendChild(feld('Link im Fuß der Website', s.kopf.fussmenue === 'ja' ? 'ja' : 'nein', function (v) {
          s.kopf.fussmenue = v === 'ja' ? 'ja' : ''; sxMarkiere('seite', welche);
        }, { auswahl: [['nein', 'nein'], ['ja', 'ja']] }));
      }
      var ang = $('[data-sx-angaben]');
      leeren(ang);
      var gruppe = welche === 'impressum' ? 'impressum' : (welche === 'datenschutz' ? 'datenschutz' : null);
      if (gruppe) {
        ang.appendChild(el('h2', { text: 'Angaben (als Variablen im Text nutzbar)' }));
        d.felder[gruppe].forEach(function (f) {
          ang.appendChild(feld(f.beschriftung + (f.pflicht ? ' *' : ''), d.recht[gruppe][f.name], function (v) {
            d.recht[gruppe][f.name] = v; sxMarkiere('recht');
          }, { max: f.max, zeilen: f.mehrzeilig ? 4 : 0, breit: true, typ: f.name === 'email' ? 'email' : 'text' }));
        });
        ang.appendChild(el('p', { klasse: 'ed-hilfe', text: '* Pflichtangabe: leer erscheint im Text [AUSFÜLLEN]. Leere optionale Angaben lassen ihre Zeile im Text weg.' }));
      }
      ang.hidden = !gruppe;
      var text = $('[data-sx-text]');
      text.value = s.text;
      text.maxLength = d.text_max;
      var plat = d.platzhalter[welche] || [];
      $('[data-sx-hilfe]').textContent = 'Markdown. ## Überschrift beginnt einen Abschnitt, Text davor ist die Einleitung. '
        + 'Erlaubtes HTML nur mit sicheren Elementen. Variablen: ' + d.variablen.map(function (v) { return '{{' + v + '}}'; }).join(' ')
        + (plat.length ? '. Baustein: ' + plat.map(function (p) { return '[[' + p + ']]'; }).join(' ') + ' (setzt die Liste der verwendeten Bibliotheken ein)' : '')
        + '. [AUSFÜLLEN] erscheint als Platzhalter.';
    }
    $$('[data-aktion="seiten"]').forEach(function (b) {
      var aktiv = b.getAttribute('data-welche') === welche;
      b.className = 'ed-thema' + (aktiv ? ' aktiv' : '');
      b.setAttribute('aria-current', aktiv ? 'page' : 'false');
    });
    vorschau();
  }

  function zeichneAllgemein() {
    var a = z.sx.d.allgemein, wurzel = $('[data-sx-allg]');
    leeren(wurzel);
    wurzel.appendChild(feld('Text im Fuß jeder Seite (z. B. Hinweis zur TU Braunschweig)', a.fuss_text, function (v) {
      a.fuss_text = v; sxMarkiere('allgemein');
    }, { zeilen: 3, max: 500, breit: true }));
    var links = el('div', { klasse: 'ed-formular' });
    var zeichneLinks = function () {
      leeren(links);
      a.fuss_links.forEach(function (l, i) {
        links.appendChild(el('div', { klasse: 'ed-zeile' }, [
          feld('Link-Text', l.text, function (v) { l.text = v; sxMarkiere('allgemein'); }, { max: 40 }),
          feld('Adresse (http(s), mailto, /de/…)', l.url, function (v) { l.url = v; sxMarkiere('allgemein'); }, { max: 200, mono: true }),
          knopf('Entfernen', function () { a.fuss_links.splice(i, 1); sxMarkiere('allgemein'); zeichneLinks(); }, 'sekundaer')
        ]));
      });
      links.appendChild(knopf('Link hinzufügen', function () {
        a.fuss_links.push({ text: '', url: '' }); sxMarkiere('allgemein'); zeichneLinks();
      }, 'sekundaer'));
    };
    wurzel.appendChild(el('h2', { text: 'Links im Fuß' }));
    zeichneLinks();
    wurzel.appendChild(links);
    wurzel.appendChild(el('p', { klasse: 'ed-hilfe', text: 'Freie Seiten mit „Link im Fuß“ kommen automatisch dazu. Wer Impressum- oder Datenschutz-Link entfernt, bekommt nur einen Hinweis.' }));
    wurzel.appendChild(feld('Entwurfs-Hinweis auf Themenseiten ({version} = Version; leer = kein Hinweis)', a.entwurf_hinweis, function (v) {
      a.entwurf_hinweis = v; sxMarkiere('allgemein');
    }, { zeilen: 3, max: 500, breit: true }));
  }

  function sxDaten() {
    var sx = z.sx, d = sx.d, aus = { seiten: {} };
    Object.keys(sx.dirty.seiten).forEach(function (n) { var s = sxSeite(n); aus.seiten[n] = { kopf: s.kopf, text: s.text }; });
    if (sx.dirty.recht) { aus.recht = d.recht; }
    if (sx.dirty.allgemein) { aus.allgemein = d.allgemein; }
    return aus;
  }

  function speichereSeiten() {
    var sx = z.sx;
    if (!sx || z.beschaeftigt) { return; }
    var nr = z.ladeNr, revision = z.revision;
    var d = sxDaten();
    d.stand = sx.d.stand;
    d.nachricht = $('[data-sx-nachricht]').value.trim();
    z.beschaeftigt = true;
    api('POST', '/api/seiten/speichern', d).then(function (res) {
      melde(res.commit ? 'Gespeichert (Commit ' + res.commit.slice(0, 9) + ').' : 'Keine Änderung.', 'ok');
      if (nr !== z.ladeNr || z.sx !== sx) { return; }
      $('[data-sx-nachricht]').value = '';
      sx.d.stand = res.stand;
      if (z.revision === revision) {
        sx.dirty = { seiten: {}, recht: false, allgemein: false };
        geaendert(false);
      }
      return api('GET', '/api/seiten').then(function (neu) {      /* Hinweise und Beschriftungen aktualisieren */
        if (z.sx !== sx || z.revision !== revision) { sx.d.warnungen = neu.warnungen; sxHinweise(); return; }
        sx.d = neu;
        z.seitenListe = neu.seiten.map(function (s) { return { name: s.name, label: s.label, fest: s.fest }; });
        zeigeSeiten(sx.welche);
      });
    }).catch(function (e) { melde(e.message, 'fehler'); }).then(function () { z.beschaeftigt = false; });
  }

  /* ---------- Verlauf ---------- */

  function ladeVerlauf() {
    var wurzel = $('[data-verlauf]');
    leeren(wurzel);
    var nr = z.ladeNr, pfad = seitePfad();
    api('GET', pfad + '/verlauf').then(function (r) {
      if (nr !== z.ladeNr) { return; }
      r.verlauf.forEach(function (v, i) {
        var zeit = new Date(v.zeit);
        var li = el('li', { klasse: 'ed-verlauf-eintrag' }, [
          el('div', {}, [el('strong', { text: v.nachricht }), el('br'),
            el('span', { klasse: 'mono ed-klein', text: zeit.toLocaleString('de-DE') + ' · ' + v.autor + ' · ' + v.commit.slice(0, 9) })])
        ]);
        if (i > 0) {
          li.appendChild(el('div', { klasse: 'ed-zeilenknoepfe' }, [
            knopf('In den Editor laden', function () {
              if (!verwerfenOk()) { return; }
              api('GET', pfad + '/stand/' + v.commit).then(function (alt) {
                if (nr !== z.ladeNr) { return; }
                var stand = z.daten.stand;
                setzeDaten({ meta: alt.meta || z.daten.meta, inhalt: alt.inhalt, aufgaben: alt.aufgaben, kurzfragen: alt.kurzfragen, widget: z.daten.widget }, stand);
                geaendert(true); reiter('text');
                melde('Alter Stand geladen. Speichern übernimmt ihn als neuen Stand.', 'ok');
              }).catch(function (e) { melde(e.message, 'fehler'); });
            }),
            knopf('Zurücksetzen', function () {
              if (!window.confirm('Seite auf diesen Stand zurücksetzen? Das wird sofort als neuer Commit gespeichert.')) { return; }
              if (nr !== z.ladeNr || z.beschaeftigt) { return; }
              api('POST', pfad + '/zuruecksetzen', { commit: v.commit }).then(function () {
                melde('Zurückgesetzt.', 'ok');
                z.geaendert = false;
                oeffneSeite(z.seite.modul, z.seite.thema);
              }).catch(function (e) { melde(e.message, 'fehler'); });
            }, 'warn')
          ]));
        } else {
          li.appendChild(el('span', { klasse: 'tag leise', text: 'aktuell' }));
        }
        wurzel.appendChild(li);
      });
    }).catch(function (e) { melde(e.message, 'fehler'); });
  }

  /* ---------- Bilder ---------- */

  function zeichneBilder() {
    var wurzel = $('[data-bilder]');
    leeren(wurzel);
    (z.uebersicht.bilder || []).forEach(function (name) {
      var pfad = '/static/img/uploads/' + name;
      wurzel.appendChild(el('li', {}, [
        el('img', { src: pfad, alt: '', loading: 'lazy', klasse: 'ed-bild-mini' }),
        el('span', { klasse: 'mono ed-klein', text: name }),
        knopf('Einfügen', function () { einfuegen('![Beschreibung](' + pfad + ')'); }, 'sekundaer klein')
      ]));
    });
  }

  function einfuegen(text) {
    var t = $('[data-inhalt]');
    var a = t.selectionStart || t.value.length;
    t.value = t.value.slice(0, a) + '\n\n' + text + '\n\n' + t.value.slice(t.selectionEnd || a);
    reiter('text');
    t.focus();
    geaendert(true);
  }

  function bildHochladen(datei) {
    if (!datei) { return; }
    if (datei.size > 5 * 1024 * 1024) { melde('Datei zu groß (höchstens 5 MB).', 'fehler'); return; }
    var leser = new FileReader();
    leser.onload = function () {
      var b64 = String(leser.result).split(',')[1] || '';
      api('POST', '/api/bild', { name: datei.name, daten: b64 }).then(function (r) {
        melde('Bild gespeichert: ' + r.name, 'ok');
        return ladeUebersicht().then(function () { if (z.seite) { einfuegen('![Beschreibung](' + r.pfad + ')'); } });
      }).catch(function (e) { melde(e.message, 'fehler'); });
    };
    leser.readAsDataURL(datei);
  }

  /* ---------- Landkarte ---------- */

  function zeigeLandkarte() {
    if (!verwerfenOk()) { return; }
    z.geaendert = false;
    api('GET', '/api/uebersicht').then(function (u) {
      z.uebersicht = u;
      z.landkarte = { stand: u.module_stand, module: JSON.parse(JSON.stringify(u.module)) };
      zeichneLandkarte();
      ansicht('landkarte');
    }).catch(function (e) { melde(e.message, 'fehler'); });
  }

  function zeichneLandkarte() {
    var wurzel = $('[data-landkarte]');
    leeren(wurzel);
    var status = [['verfuegbar', 'verfügbar'], ['in Vorbereitung', 'in Vorbereitung']];
    z.landkarte.module.forEach(function (m, i) {
      var kasten = el('fieldset', { klasse: 'ed-kasten' }, [el('legend', { klasse: 'mono', text: m.id })]);
      kasten.appendChild(listenknoepfeOhneEntfernen(z.landkarte.module, i, zeichneLandkarte));
      kasten.appendChild(feld('Titel', m.titel, function (v) { m.titel = v; }, { max: 160, breit: true }));
      kasten.appendChild(feld('Kurztext', m.kurz, function (v) { m.kurz = v; }, { zeilen: 2, breit: true, max: 600 }));
      kasten.appendChild(feld('Status', m.status, function (v) { m.status = v; }, { auswahl: status }));
      var themen = el('ol', { klasse: 'ed-landkarte-themen' });
      m.themen.forEach(function (t, j) {
        var zeile = el('li', { klasse: 'ed-reihe' }, [
          el('span', { klasse: 'mono ed-klein', text: t.id }),
          feld('Titel', t.titel, function (v) { t.titel = v; }, { max: 200 }),
          feld('Status', t.status, function (v) { t.status = v; }, { auswahl: status }),
          listenknoepfeOhneEntfernen(m.themen, j, zeichneLandkarte)
        ]);
        if (!t.artefakt) {
          zeile.appendChild(knopf('Entfernen', function () { m.themen.splice(j, 1); zeichneLandkarte(); }, 'warn klein', 'Nur Einträge ohne Seite'));
        }
        themen.appendChild(zeile);
      });
      kasten.appendChild(themen);
      kasten.appendChild(knopf('Geplantes Thema hinzufügen', function () {
        var id = window.prompt('Kennung des Themas (a–z, 0–9, Bindestrich):');
        if (!id) { return; }
        m.themen.push({ id: id.trim(), titel: 'Neues Thema', status: 'in Vorbereitung' });
        zeichneLandkarte();
      }));
      wurzel.appendChild(kasten);
    });
  }

  function listenknoepfeOhneEntfernen(liste, i, neuZeichnen) {
    return el('div', { klasse: 'ed-zeilenknoepfe' }, [
      knopf('↑', function () { if (i > 0) { var t = liste[i - 1]; liste[i - 1] = liste[i]; liste[i] = t; neuZeichnen(); } }, 'sekundaer klein', 'nach oben'),
      knopf('↓', function () { if (i < liste.length - 1) { var t = liste[i + 1]; liste[i + 1] = liste[i]; liste[i] = t; neuZeichnen(); } }, 'sekundaer klein', 'nach unten')
    ]);
  }

  function landkarteSpeichern() {
    var module = z.landkarte.module.map(function (m) {
      return { id: m.id, titel: m.titel, kurz: m.kurz, status: m.status,
        themen: m.themen.map(function (t) { return { id: t.id, titel: t.titel, status: t.status }; }) };
    });
    api('POST', '/api/module', { module: module, stand: z.landkarte.stand }).then(function () {
      melde('Landkarte gespeichert.', 'ok');
      zeigeLandkarte();
      ladeUebersicht();
    }).catch(function (e) { melde(e.message, 'fehler'); });
  }

  /* ---------- Neu anlegen ---------- */

  function zeigeNeu(art) {
    if (!verwerfenOk()) { return; }
    z.geaendert = false;
    var f = $('[data-neu-formular]');
    leeren(f);
    var werte = {};
    var setze = function (k) { return function (v) { werte[k] = v; }; };
    if (art === 'seite') {
      $('[data-neu-titel]').textContent = 'Neue Seite';
      var module = z.uebersicht.module.map(function (m) { return [m.id, m.titel]; });
      werte.modul = module.length ? module[0][0] : '';
      f.appendChild(feld('Modul', werte.modul, setze('modul'), { auswahl: module }));
      f.appendChild(feld('Kennung (für die Adresse, a–z, 0–9, Bindestrich)', '', setze('thema'), { mono: true, max: 50 }));
      f.appendChild(feld('Titel', '', setze('titel'), { max: 160, breit: true }));
      f.appendChild(el('p', { klasse: 'ed-hilfe', text: 'Die Seite wird als Entwurf angelegt und in der Landkarte als „in Vorbereitung“ eingetragen.' }));
      f.appendChild(knopf('Anlegen', function () {
        api('POST', '/api/seite/neu', werte).then(function () {
          melde('Seite angelegt.', 'ok');
          return ladeUebersicht().then(function () { oeffneSeite(werte.modul, werte.thema); });
        }).catch(function (e) { melde(e.message, 'fehler'); });
      }, 'primaer'));
    } else if (art === 'frei') {
      $('[data-neu-titel]').textContent = 'Neue Info-Seite';
      werte.fussmenue = false;
      f.appendChild(feld('Adresse (a–z, 0–9, Bindestrich; erscheint als /de/<Adresse>/)', '', setze('name'), { mono: true, max: 50 }));
      f.appendChild(feld('Titel', '', setze('titel'), { max: 160, breit: true }));
      f.appendChild(feld('Link im Fuß der Website', 'nein', function (v) { werte.fussmenue = v === 'ja'; }, { auswahl: [['nein', 'nein'], ['ja', 'ja']] }));
      f.appendChild(knopf('Anlegen', function () {
        api('POST', '/api/seiten/neu', werte).then(function (r) {
          melde('Seite angelegt.', 'ok');
          z.sx = null;
          return ladeSeitenListe().then(function () { oeffneSeiten(r.name); });
        }).catch(function (e) { melde(e.message, 'fehler'); });
      }, 'primaer'));
    } else {
      $('[data-neu-titel]').textContent = 'Neues Modul';
      f.appendChild(feld('Kennung (a–z, 0–9, Bindestrich)', '', setze('id'), { mono: true, max: 50 }));
      f.appendChild(feld('Titel', '', setze('titel'), { max: 160, breit: true }));
      f.appendChild(feld('Kurztext', '', setze('kurz'), { zeilen: 2, breit: true, max: 600 }));
      f.appendChild(knopf('Anlegen', function () {
        api('POST', '/api/modul/neu', werte).then(function () {
          melde('Modul angelegt.', 'ok');
          ladeUebersicht();
          ansicht('start');
        }).catch(function (e) { melde(e.message, 'fehler'); });
      }, 'primaer'));
    }
    ansicht('neu');
  }

  /* ---------- Veröffentlichen ---------- */

  function zeigeVeroeffentlichen() {
    if (!verwerfenOk()) { return; }
    z.geaendert = false;
    ansicht('veroeffentlichen');
    ladeLauf();
  }

  function zeichneLauf(s) {
    var status = $('[data-lauf-status]');
    if (s.laeuft) { status.textContent = 'Läuft …'; } else if (s.ok === true) {
      status.textContent = 'Veröffentlicht.';
    } else if (s.ok === false) { status.textContent = 'Abgebrochen: nicht veröffentlicht.'; } else { status.textContent = 'Noch kein Lauf seit dem Start des Editors.'; }
    status.className = 'ed-lauf' + (s.ok === true ? ' ok' : s.ok === false ? ' fehler' : '');
    var liste = $('[data-protokoll]');
    leeren(liste);
    (s.schritte || []).forEach(function (sch) {
      liste.appendChild(el('li', { klasse: sch.ok ? 'ok' : 'fehler' }, [
        el('details', { open: sch.ok ? null : true }, [
          el('summary', { text: (sch.ok ? '✓ ' : '✗ ') + sch.name + ' (' + sch.dauer + ' s)' }),
          el('pre', { klasse: 'mono', text: sch.ausgabe || '' })
        ])
      ]));
    });
    clearTimeout(z.laufTimer);
    if (s.laeuft) { z.laufTimer = setTimeout(ladeLauf, 2000); }
  }

  function ladeLauf() {
    api('GET', '/api/veroeffentlichen').then(zeichneLauf).catch(function (e) { melde(e.message, 'fehler'); });
  }

  function veroeffentlichen() {
    if (!window.confirm('Jetzt bauen, prüfen und bei grünem Ergebnis veröffentlichen?')) { return; }
    api('POST', '/api/veroeffentlichen', {}).then(zeichneLauf).catch(function (e) { melde(e.message, 'fehler'); });
  }

  /* ---------- Start ---------- */

  function start() {
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-aktion]');
      if (b) {
        var a = b.getAttribute('data-aktion');
        if (a === 'speichern') { speichern(); }
        if (a === 'vorschau') { vorschau(); }
        if (a === 'seiten') { oeffneSeiten(b.getAttribute('data-welche')); }
        if (a === 'seiten-speichern') { speichereSeiten(); }
        if (a === 'neue-freie-seite') { zeigeNeu('frei'); }
        if (a === 'landkarte') { zeigeLandkarte(); }
        if (a === 'landkarte-speichern') { landkarteSpeichern(); }
        if (a === 'neue-seite') { zeigeNeu('seite'); }
        if (a === 'neues-modul') { zeigeNeu('modul'); }
        if (a === 'veroeffentlichen-zeigen') { zeigeVeroeffentlichen(); }
        if (a === 'veroeffentlichen') { veroeffentlichen(); }
        if (a === 'aufgabe-neu') {
          z.daten.aufgaben.aufgaben.push({ titel: 'Aufgabe', text: '', schritte: [], antworten: [] });
          geaendert(true); zeichneAufgaben();
        }
        if (a === 'kurzfrage-neu') {
          z.daten.kurzfragen.fragen.push({ frage: '', optionen: ['', ''], richtig: 0, erklaerung: '' });
          geaendert(true); zeichneKurzfragen();
        }
      }
      var r = e.target.closest('[data-reiter]');
      if (r) { reiter(r.getAttribute('data-reiter')); }
    });
    $('[data-inhalt]').addEventListener('input', function () { geaendert(true); });
    $('[data-sx-text]').addEventListener('input', function (e) {
      if (z.sx && z.sx.welche !== 'allgemein') { sxSeite(z.sx.welche).text = e.target.value; sxMarkiere('seite', z.sx.welche); }
    });
    $('[data-bild-datei]').addEventListener('change', function (e) { bildHochladen(e.target.files[0]); e.target.value = ''; });
    document.addEventListener('keydown', function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        if (z.seite && !$('[data-ansicht="seite"]').hidden) { e.preventDefault(); speichern(); }
        if (z.sx && !$('[data-ansicht="seiten"]').hidden) { e.preventDefault(); speichereSeiten(); }
      }
    });
    ladeUebersicht();
    ladeSeitenListe();
  }

  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', start); } else { start(); }
}());
