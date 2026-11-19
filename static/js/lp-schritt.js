/* <lp-schritt nr titel [hinweis] [offen]>: aufklappbarer Zwischenschritt.
   Zugeklappt zeigt er den Hinweis und den Button „Schritt anzeigen“.
   Der erste noch zugeklappte Schritt ist der aktuelle (Fläche hint-bg). */
(function () {
  'use strict';
  function aktualisiereAktuell(wurzel) {
    var schritte = Array.prototype.slice.call((wurzel || document).querySelectorAll('lp-schritt'));
    var gefunden = false;
    schritte.forEach(function (s) {
      var zu = !s.hasAttribute('offen');
      var aktuell = zu && !gefunden;
      if (aktuell) { gefunden = true; }
      s.classList.toggle('aktuell', aktuell);
    });
  }
  class LpSchritt extends HTMLElement {
    connectedCallback() {
      if (this._bereit) { return; }
      this._bereit = true;
      var inhalt = document.createElement('div');
      inhalt.className = 'schritt-inhalt';
      while (this.firstChild) { inhalt.appendChild(this.firstChild); }

      var badge = document.createElement('span');
      badge.className = 'schritt-badge';
      badge.setAttribute('aria-hidden', 'true');
      badge.textContent = this.getAttribute('nr') || '';

      var rumpf = document.createElement('div');
      rumpf.className = 'schritt-rumpf';
      var kopf = document.createElement('h4');
      kopf.className = 'schritt-titel';
      kopf.tabIndex = -1;
      kopf.textContent = 'Schritt ' + (this.getAttribute('nr') || '') + ': ' + (this.getAttribute('titel') || '');
      rumpf.appendChild(kopf);

      this._inhalt = inhalt;
      this._kopf = kopf;
      this._hinweisZeile = null;
      if (!this.hasAttribute('offen')) {
        inhalt.hidden = true;
        var zeile = document.createElement('div');
        zeile.className = 'schritt-hinweis';
        var p = document.createElement('p');
        p.textContent = 'Hinweis: ' + (this.getAttribute('hinweis') || 'Versuche den Schritt zuerst selbst.');
        var knopf = document.createElement('button');
        knopf.type = 'button';
        knopf.className = 'knopf sekundaer';
        knopf.textContent = 'Schritt anzeigen';
        var self = this;
        knopf.addEventListener('click', function () { self.oeffnen(true); });
        zeile.appendChild(p);
        zeile.appendChild(knopf);
        rumpf.appendChild(zeile);
        this._hinweisZeile = zeile;
      }
      rumpf.appendChild(inhalt);
      this.appendChild(badge);
      this.appendChild(rumpf);
      aktualisiereAktuell(this.closest('.loesung') || document);
    }
    oeffnen(fokus) {
      this.setAttribute('offen', '');
      this._inhalt.hidden = false;
      if (this._hinweisZeile) { this._hinweisZeile.remove(); this._hinweisZeile = null; }
      aktualisiereAktuell(this.closest('.loesung') || document);
      if (fokus) { this._kopf.focus(); }
    }
  }
  if (!customElements.get('lp-schritt')) { customElements.define('lp-schritt', LpSchritt); }
}());
