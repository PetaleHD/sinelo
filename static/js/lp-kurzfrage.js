/* <lp-kurzfrage nr>: Einfachauswahl mit Erklärung nach dem Prüfen.
   Inhalt: <p>Frage</p>, <ol><li>Antwort</li><li data-richtig>…</li></ol>, <p data-erklaerung>.
   Meldet "beantwortet" (bubbles, detail: {richtig}) für die Auswertung der Seite. */
(function () {
  'use strict';
  var zaehler = 0;
  class LpKurzfrage extends HTMLElement {
    connectedCallback() {
      if (this._feld) { return; }
      var id = 'lp-kf-' + (++zaehler);
      var frage = this.querySelector(':scope > p:not([data-erklaerung])');
      var liste = this.querySelector(':scope > ol');
      var erkl = this.querySelector(':scope > p[data-erklaerung]');
      var feld = document.createElement('fieldset');
      feld.className = 'kf-feld';
      var legende = document.createElement('legend');
      legende.className = 'kf-frage';
      var nr = this.getAttribute('nr');
      legende.textContent = (nr ? nr + '. ' : '') + (frage ? frage.textContent : '');
      feld.appendChild(legende);
      var richtigIndex = -1;
      Array.prototype.forEach.call(liste.children, function (li, i) {
        var l = document.createElement('label');
        l.className = 'kf-option';
        var r = document.createElement('input');
        r.type = 'radio';
        r.name = id;
        r.value = String(i);
        var t = document.createElement('span');
        t.textContent = li.textContent;
        l.appendChild(r);
        l.appendChild(t);
        feld.appendChild(l);
        if (li.hasAttribute('data-richtig')) { richtigIndex = i; }
      });
      var knopf = document.createElement('button');
      knopf.type = 'button';
      knopf.className = 'knopf primaer';
      knopf.textContent = 'Prüfen';
      var rueck = document.createElement('div');
      rueck.className = 'kf-rueckmeldung';
      rueck.setAttribute('role', 'status');
      var erklaerungText = erkl ? erkl.textContent : '';
      this.textContent = '';
      this.appendChild(feld);
      this.appendChild(knopf);
      this.appendChild(rueck);
      this._feld = feld;
      var self = this;
      knopf.addEventListener('click', function () {
        var gewaehlt = feld.querySelector('input:checked');
        rueck.className = 'kf-rueckmeldung';
        rueck.textContent = '';
        if (!gewaehlt) {
          rueck.classList.add('falsch');
          rueck.textContent = 'Wähle zuerst eine Antwort.';
          return;
        }
        var ok = parseInt(gewaehlt.value, 10) === richtigIndex;
        var kopf = document.createElement('strong');
        if (ok) {
          rueck.classList.add('richtig');
          var punkt = document.createElement('span');
          punkt.className = 'ok-punkt';
          punkt.setAttribute('aria-hidden', 'true');
          rueck.appendChild(punkt);
          kopf.textContent = 'Richtig. ';
        } else {
          rueck.classList.add('falsch');
          kopf.textContent = 'Nicht ganz. ';
        }
        rueck.appendChild(kopf);
        rueck.appendChild(document.createTextNode(erklaerungText));
        self.dispatchEvent(new CustomEvent('beantwortet', { bubbles: true, detail: { richtig: ok, nr: nr } }));
      });
    }
  }
  if (!customElements.get('lp-kurzfrage')) { customElements.define('lp-kurzfrage', LpKurzfrage); }
}());
