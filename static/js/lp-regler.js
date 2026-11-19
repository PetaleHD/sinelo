/* <lp-regler name min max step wert [nachkomma] [einheit]>: beschrifteter Schieberegler.
   Der Inhalt des Elements ist die Beschriftung. Ändert sich der Wert, geht das Ereignis
   "regler" (bubbles, detail: {name, wert}) hoch. Eigenschaft .wert lesen und setzen. */
(function () {
  'use strict';
  var zaehler = 0;
  class LpRegler extends HTMLElement {
    connectedCallback() {
      if (this._input) { return; }
      var id = 'lp-regler-' + (++zaehler);
      var label = document.createElement('label');
      label.setAttribute('for', id);
      while (this.firstChild) { label.appendChild(this.firstChild); }
      var input = document.createElement('input');
      input.type = 'range';
      input.id = id;
      ['min', 'max', 'step'].forEach(function (a, i) {
        input.setAttribute(a, this.getAttribute(a) || ['0', '1', '0.1'][i]);
      }, this);
      input.value = this.getAttribute('wert') || input.min;
      var out = document.createElement('output');
      out.className = 'regler-wert';
      out.setAttribute('for', id);
      this.appendChild(label);
      this.appendChild(input);
      this.appendChild(out);
      this._input = input;
      this._out = out;
      var self = this;
      input.addEventListener('input', function () { self._anzeigen(); self._melden(); });
      this._anzeigen();
    }
    _anzeigen() {
      var nk = parseInt(this.getAttribute('nachkomma') || '1', 10);
      var einheit = this.getAttribute('einheit');
      this._out.textContent = window.SineloZahl(this._input.value, nk) + (einheit ? ' ' + einheit : '');
    }
    _melden() {
      this.dispatchEvent(new CustomEvent('regler', {
        bubbles: true, detail: { name: this.getAttribute('name'), wert: this.wert }
      }));
    }
    get wert() { return parseFloat(this._input.value); }
    set wert(v) { this._input.value = v; this._anzeigen(); this._melden(); }
  }
  if (!customElements.get('lp-regler')) { customElements.define('lp-regler', LpRegler); }
}());
