/* <lp-schaltbild>: Stub. Soll später Schaltungsskizzen aus einer Netzliste zeichnen.
   Bis dahin zeigt der Baustein nur einen gekennzeichneten Platzhalter. */
(function () {
  'use strict';
  class LpSchaltbild extends HTMLElement {
    connectedCallback() {
      if (this.dataset.stub) { return; }
      this.dataset.stub = '1';
      this.setAttribute('role', 'img');
      this.setAttribute('aria-label', this.getAttribute('beschriftung') || 'Schaltbild (noch nicht verfügbar)');
      this.textContent = 'Schaltbild folgt';
    }
  }
  if (!customElements.get('lp-schaltbild')) { customElements.define('lp-schaltbild', LpSchaltbild); }
}());
