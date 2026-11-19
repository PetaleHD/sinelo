/* <lp-eingabe richtig toleranz einheit [hinweis-falsch]>: Zahleneingabe mit Toleranzprüfung.
   Inhalt des Elements = Beschriftung. toleranz in Prozent des richtigen Werts.
   Akzeptiert Dezimalkomma und die angehängte Einheit (z. B. "3,16 V"). */
(function () {
  'use strict';
  var zaehler = 0;

  /* Text -> Zahl, oder null wenn keine Zahl; entfernt die Einheit am Ende */
  function leseZahl(text, einheit) {
    var t = text.trim().replace(/\s+/g, '').replace(',', '.');
    if (einheit) {
      var e = einheit.replace(/\s+/g, '').toLowerCase();
      if (t.toLowerCase().slice(-e.length) === e) { t = t.slice(0, t.length - e.length); }
    }
    t = t.replace('−', '-');
    if (!/^[+-]?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(t)) { return null; }
    return parseFloat(t);
  }
  window.SineloLeseZahl = leseZahl;

  class LpEingabe extends HTMLElement {
    connectedCallback() {
      if (this._input) { return; }
      var id = 'lp-eingabe-' + (++zaehler);
      var einheit = this.getAttribute('einheit') || '';
      var tol = this.getAttribute('toleranz') || '1';

      var label = document.createElement('label');
      label.setAttribute('for', id);
      label.className = 'eingabe-label';
      while (this.firstChild) { label.appendChild(this.firstChild); }

      var zeile = document.createElement('div');
      zeile.className = 'eingabe-zeile';
      var input = document.createElement('input');
      input.type = 'text';
      input.id = id;
      input.className = 'eingabe-feld';
      input.setAttribute('inputmode', 'decimal');
      input.setAttribute('autocomplete', 'off');
      input.setAttribute('aria-describedby', id + '-info');
      input.placeholder = 'z. B. 1,5';
      var einh = document.createElement('span');
      einh.className = 'eingabe-einheit';
      einh.textContent = einheit;
      var knopf = document.createElement('button');
      knopf.type = 'button';
      knopf.className = 'knopf primaer';
      knopf.textContent = 'Prüfen';
      zeile.appendChild(input);
      if (einheit) { zeile.appendChild(einh); }
      zeile.appendChild(knopf);

      var info = document.createElement('p');
      info.id = id + '-info';
      info.className = 'eingabe-info';
      info.textContent = 'Toleranz ±' + tol.replace('.', ',') + ' %' + (einheit ? ', Einheit ' + einheit : '') + '.';
      var rueck = document.createElement('p');
      rueck.className = 'eingabe-rueckmeldung';
      rueck.setAttribute('role', 'status');

      this.appendChild(label);
      this.appendChild(zeile);
      this.appendChild(info);
      this.appendChild(rueck);
      this._input = input;
      this._rueck = rueck;
      var self = this;
      knopf.addEventListener('click', function () { self.pruefen(); });
      input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); self.pruefen(); }
      });
    }
    pruefen() {
      var soll = parseFloat(this.getAttribute('richtig'));
      var tol = parseFloat(this.getAttribute('toleranz') || '1') / 100;
      var x = leseZahl(this._input.value, this.getAttribute('einheit'));
      var r = this._rueck;
      r.className = 'eingabe-rueckmeldung';
      r.textContent = '';
      if (x === null) {
        r.classList.add('falsch');
        r.textContent = 'Bitte eine Zahl eingeben, z. B. 1,5.';
        return false;
      }
      var ok = Math.abs(x - soll) <= tol * Math.abs(soll);
      if (ok) {
        r.classList.add('richtig');
        var punkt = document.createElement('span');
        punkt.className = 'ok-punkt';
        punkt.setAttribute('aria-hidden', 'true');
        r.appendChild(punkt);
        r.appendChild(document.createTextNode('Richtig. Dein Wert liegt innerhalb der Toleranz.'));
      } else {
        r.classList.add('falsch');
        r.textContent = 'Noch nicht. ' + (this.getAttribute('hinweis-falsch') || 'Prüfe die Zwischenschritte.');
      }
      this.dispatchEvent(new CustomEvent('geprueft', { bubbles: true, detail: { richtig: ok } }));
      return ok;
    }
  }
  if (!customElements.get('lp-eingabe')) { customElements.define('lp-eingabe', LpEingabe); }
}());
