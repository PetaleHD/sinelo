/* <lp-plot>: eigenes SVG-Diagramm. Farben und Linien kommen aus CSS-Klassen, die nur Tokens
   nutzen (plot-1 bis plot-4, plot-grid, plot-axis). Aufruf: element.zeichne({...}).
   Optionen: xmax, ymax, serien [{punkte:[[x,y],...], farbe:1..4, strich:''|'gestrichelt'|'gepunktet'}],
   linien [{von:[x,y], bis:[x,y], farbe, strich, text, textPos:[x,y], textAnker}],
   marken [{x, y, text, lotAufX:true}]. Beschriftung: Attribute x-label, y-label. */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';

  function el(name, attr, text) {
    var e = document.createElementNS(NS, name);
    Object.keys(attr || {}).forEach(function (k) { e.setAttribute(k, attr[k]); });
    if (text !== undefined) { e.textContent = text; }
    return e;
  }
  function zahl(x) {
    var s = String(Math.round(x * 1000) / 1000);
    return s.replace('.', ',');
  }
  /* Schrittweite für etwa fünf Teilstriche */
  function schrittweite(max) {
    var roh = max / 5, mag = Math.pow(10, Math.floor(Math.log10(roh)));
    var kand = [1, 2, 2.5, 5, 10];
    for (var i = 0; i < kand.length; i++) {
      if (kand[i] * mag >= roh) { return kand[i] * mag; }
    }
    return 10 * mag;
  }
  /* Nächstes „schönes“ Maximum ≥ v */
  function schoenesMaximum(v) {
    var mag = Math.pow(10, Math.floor(Math.log10(v)));
    var kand = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10];
    for (var i = 0; i < kand.length; i++) {
      if (kand[i] * mag >= v - 1e-12) { return kand[i] * mag; }
    }
    return 10 * mag;
  }

  class LpPlot extends HTMLElement {
    connectedCallback() {
      if (this._svg) { return; }
      this._svg = el('svg', { role: 'img', 'class': 'lp-plot__svg' });
      this.appendChild(this._svg);
      this._opt = null;
      var self = this;
      if (window.ResizeObserver) {
        this._ro = new ResizeObserver(function () { self._neu(); });
        this._ro.observe(this);
      }
      this._neu();
    }
    disconnectedCallback() {
      if (this._ro) { this._ro.disconnect(); }
    }
    zeichne(opt) {
      this._opt = opt;
      this._neu();
    }
    _neu() {
      var o = this._opt;
      if (!o || !this._svg) { return; }
      var B = Math.max(280, Math.round(this.clientWidth || 540));
      var H = Math.max(200, Math.min(300, Math.round(B * 0.45)));
      var ml = 46, mr = 24, mt = 26, mb = 40;
      var bw = B - ml - mr, bh = H - mt - mb;
      var sx = function (x) { return ml + (x / o.xmax) * bw; };
      var sy = function (y) { return mt + bh - (y / o.ymax) * bh; };
      var svg = this._svg;
      while (svg.firstChild) { svg.removeChild(svg.firstChild); }
      svg.setAttribute('viewBox', '0 0 ' + B + ' ' + H);
      svg.setAttribute('width', B);
      svg.setAttribute('height', H);
      svg.setAttribute('aria-label', this.getAttribute('aria-label-live') || this.getAttribute('beschriftung') || 'Diagramm');

      var xs = schrittweite(o.xmax), ys = schrittweite(o.ymax), v;
      for (v = 0; v <= o.xmax + 1e-9; v += xs) {
        svg.appendChild(el('line', { 'class': 'p-raster', x1: sx(v), y1: mt, x2: sx(v), y2: mt + bh }));
        svg.appendChild(el('text', { 'class': 'p-text', x: sx(v), y: mt + bh + 16, 'text-anchor': 'middle' }, zahl(v)));
      }
      for (v = 0; v <= o.ymax + 1e-9; v += ys) {
        svg.appendChild(el('line', { 'class': 'p-raster', x1: ml, y1: sy(v), x2: ml + bw, y2: sy(v) }));
        svg.appendChild(el('text', { 'class': 'p-text', x: ml - 8, y: sy(v) + 4, 'text-anchor': 'end' }, zahl(v)));
      }
      svg.appendChild(el('line', { 'class': 'p-achse', x1: ml, y1: mt + bh, x2: ml + bw + 4, y2: mt + bh }));
      svg.appendChild(el('line', { 'class': 'p-achse', x1: ml, y1: mt - 8, x2: ml, y2: mt + bh }));
      svg.appendChild(el('text', { 'class': 'p-text', x: ml + bw + 4, y: H - 6, 'text-anchor': 'end' }, this.getAttribute('x-label') || ''));
      svg.appendChild(el('text', { 'class': 'p-text', x: ml, y: 12, 'text-anchor': 'middle' }, this.getAttribute('y-label') || ''));

      (o.linien || []).forEach(function (l) {
        svg.appendChild(el('line', {
          'class': 'p-linie p-farbe-' + (l.farbe || 2) + (l.strich ? ' p-' + l.strich : ''),
          x1: sx(l.von[0]), y1: sy(l.von[1]), x2: sx(l.bis[0]), y2: sy(l.bis[1])
        }));
        if (l.text) {
          svg.appendChild(el('text', {
            'class': 'p-text p-text-stark', x: sx(l.textPos[0]), y: sy(l.textPos[1]),
            'text-anchor': l.textAnker || 'start'
          }, l.text));
        }
      });
      (o.serien || []).forEach(function (s) {
        var pts = s.punkte.map(function (p) { return sx(p[0]).toFixed(1) + ',' + sy(p[1]).toFixed(1); }).join(' ');
        svg.appendChild(el('polyline', {
          'class': 'p-serie p-farbe-' + (s.farbe || 1) + (s.strich ? ' p-' + s.strich : ''), points: pts
        }));
      });
      (o.marken || []).forEach(function (m) {
        if (m.lotAufX) {
          svg.appendChild(el('line', { 'class': 'p-lot', x1: sx(m.x), y1: sy(m.y), x2: sx(m.x), y2: mt + bh }));
        }
        svg.appendChild(el('circle', { 'class': 'p-marke', cx: sx(m.x), cy: sy(m.y), r: 4.5 }));
        if (m.text) {
          svg.appendChild(el('text', { 'class': 'p-text p-text-stark', x: sx(m.x) + 10, y: sy(m.y) + 18 }, m.text));
        }
      });
    }
  }
  LpPlot.schoenesMaximum = schoenesMaximum;
  window.LpPlot = LpPlot;
  if (!customElements.get('lp-plot')) { customElements.define('lp-plot', LpPlot); }
}());
