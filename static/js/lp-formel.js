/* <lp-formel>: setzt TeX mit dem lokal eingebundenen KaTeX. Attribut "anzeige" = abgesetzt.
   Ohne KaTeX bleibt der TeX-Text lesbar stehen. */
(function () {
  'use strict';
  class LpFormel extends HTMLElement {
    connectedCallback() {
      if (this.dataset.gesetzt) { return; }
      var tex = this.textContent;
      this.dataset.tex = tex;
      this.dataset.gesetzt = '1';
      if (!window.katex) { return; }
      try {
        window.katex.render(tex, this, {
          displayMode: this.hasAttribute('anzeige'),
          throwOnError: false,
          trust: false,
          output: 'htmlAndMathml'
        });
      } catch (e) {
        this.textContent = tex;
      }
    }
  }
  if (!customElements.get('lp-formel')) { customElements.define('lp-formel', LpFormel); }
}());
