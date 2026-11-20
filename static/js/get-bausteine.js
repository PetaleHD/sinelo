/* Gemeinsame Bausteine der GET-Seiten (Schaltzeichen, Regler, Kacheln, Tabellen, Diagramme, Schrittfolge).
   Nachbau der Hilfsfunktionen, auf denen die Lernvorlagen aufbauen; Farben nur über CSS-Klassen mit Tokens.
   Globale Namen: $, SC, controls, tiles, rows, plot, stepper, solve, matHTML, col, fmt, num, par, lin, logs, sub, setCls.
   Container werden über data-id gefunden: $("#u11-c") sucht [data-id="u11-c"]. */
(function () {
  'use strict';

  /* ---------- Zahlen ---------- */
  var SUP = { '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻' };
  function num(v, d) {
    d = d || 3;
    if (v === Infinity) { return '∞'; }
    if (v === -Infinity) { return '−∞'; }
    if (typeof v !== 'number' || !isFinite(v)) { return '–'; }
    if (v === 0) { return '0'; }
    var a = Math.abs(v), s;
    if (a >= 1e6 || a < 1e-3) {
      var e = Math.floor(Math.log10(a)), m = v / Math.pow(10, e);
      if (Math.abs(m) >= 10 - 0.5 * Math.pow(10, 1 - d)) { m /= 10; e += 1; }
      s = parseFloat(m.toPrecision(d)).toString().replace('.', ',') + '·10' +
        String(e).split('').map(function (c) { return SUP[c]; }).join('');
    } else {
      s = parseFloat(v.toPrecision(d)).toString().replace('.', ',');
    }
    return s.replace('-', '−');
  }
  function fmt(v, unit, d) {
    d = d || 3;
    if (v === Infinity) { return '∞ ' + unit; }
    if (v === -Infinity) { return '−∞ ' + unit; }
    if (typeof v !== 'number' || !isFinite(v)) { return '– ' + unit; }
    if (v === 0) { return '0 ' + unit; }
    var a = Math.abs(v);
    var P = [[1e12, 'T'], [1e9, 'G'], [1e6, 'M'], [1e3, 'k'], [1, ''], [1e-3, 'm'], [1e-6, 'µ'], [1e-9, 'n'], [1e-12, 'p']];
    var p = P[P.length - 1], i;
    for (i = 0; i < P.length; i++) { if (a >= P[i][0] * 0.9995) { p = P[i]; break; } }
    return num(v / p[0], d) + ' ' + p[1] + unit;
  }
  function par() {
    var g = 0, i, r;
    for (i = 0; i < arguments.length; i++) {
      r = arguments[i];
      if (r === 0) { return 0; }
      if (r !== Infinity) { g += 1 / r; }
    }
    return g === 0 ? Infinity : 1 / g;
  }
  function lin(a, b, n) {
    n = n || 100;
    var o = [], i;
    for (i = 0; i < n; i++) { o.push(a + (b - a) * i / (n - 1)); }
    return o;
  }
  function logs(a, b, n) {
    n = n || 160;
    var la = Math.log10(a), lb = Math.log10(b), o = [], i;
    for (i = 0; i < n; i++) { o.push(Math.pow(10, la + (lb - la) * i / (n - 1))); }
    return o;
  }
  function solve(A, b) {
    var n = b.length, m = A.map(function (z, i) { return z.concat([b[i]]); }), s, i, j, p, q, t;
    for (s = 0; s < n; s++) {
      p = s;
      for (i = s + 1; i < n; i++) { if (Math.abs(m[i][s]) > Math.abs(m[p][s])) { p = i; } }
      t = m[s]; m[s] = m[p]; m[p] = t;
      for (i = s + 1; i < n; i++) {
        q = m[i][s] / m[s][s];
        for (j = s; j <= n; j++) { m[i][j] -= q * m[s][j]; }
      }
    }
    var x = new Array(n).fill(0);
    for (i = n - 1; i >= 0; i--) {
      t = m[i][n];
      for (j = i + 1; j < n; j++) { t -= m[i][j] * x[j]; }
      x[i] = t / m[i][i];
    }
    return x;
  }
  function col(a) { return a.map(function (x) { return [x]; }); }

  /* ---------- DOM ---------- */
  function $(sel) {
    return document.querySelector(sel.replace(/#([\w-]+)/g, '[data-id="$1"]'));
  }
  function esc(t) {
    return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  /* "R_{vor}" und "U_2" -> tiefgestellt (tspan); Text wird maskiert */
  function sub(t) {
    return esc(t).replace(/_\{([^}]*)\}|_(\S)/g, function (m, a, b) {
      return '<tspan class="tsub" dy="4">' + (a !== undefined ? a : b) + '</tspan><tspan dy="-4"></tspan>';
    });
  }
  function setCls(svg, map) {
    Object.keys(map).forEach(function (id) {
      var e = svg.querySelector('#' + id);
      if (e) { e.setAttribute('class', 'el' + (map[id] ? ' ' + map[id] : '')); }
    });
  }

  /* ---------- Schaltzeichen (SVG-Zeichenketten) ---------- */
  var n1 = function (x) { return Math.round(x * 100) / 100; };
  function gid(id) { return id ? ' id="' + id + '"' : ''; }
  var SC = {
    w: function () {
      var pts = Array.prototype.map.call(arguments, function (p) { return n1(p[0]) + ',' + n1(p[1]); }).join(' ');
      return '<polyline class="w" points="' + pts + '"/>';
    },
    short: function () {
      var pts = Array.prototype.map.call(arguments, function (p) { return n1(p[0]) + ',' + n1(p[1]); }).join(' ');
      return '<polyline class="short" points="' + pts + '"/>';
    },
    txt: function (x, y, t, cls, anchor) {
      return '<text' + (cls ? ' class="' + cls + '"' : '') + ' x="' + n1(x) + '" y="' + n1(y) + '"' +
        (anchor ? ' text-anchor="' + anchor + '"' : '') + '>' + sub(t) + '</text>';
    },
    dot: function (x, y) { return '<circle class="dot" cx="' + x + '" cy="' + y + '" r="3.5"/>'; },
    term: function (x, y, lab, dx, dy) {
      var s = '<circle class="term" cx="' + x + '" cy="' + y + '" r="4"/>';
      if (lab) { s += SC.txt(x + (dx === undefined ? -4 : dx), y + (dy === undefined ? -10 : dy), lab, 'node'); }
      return s;
    },
    R: function (x, y, o, lab, id, lx, ly, anchor) {
      var h = o === 'h', s = '<g class="el"' + gid(id) + '><rect class="r" x="' + (h ? x - 25 : x - 7) + '" y="' + (h ? y - 7 : y - 25) +
        '" width="' + (h ? 50 : 14) + '" height="' + (h ? 14 : 50) + '"/></g>';
      if (lab) { s += SC.txt(lx === undefined ? (h ? x - 8 : x + 13) : lx, ly === undefined ? (h ? y - 14 : y + 4) : ly, lab, '', anchor); }
      return s;
    },
    Rvar: function (x, y, lab, id) {
      return '<g class="el"' + gid(id) + '><rect class="r" x="' + (x - 7) + '" y="' + (y - 25) + '" width="14" height="50"/>' +
        '<line class="pfeil-var" x1="' + (x - 16) + '" y1="' + (y + 18) + '" x2="' + (x + 16) + '" y2="' + (y - 18) + '"/></g>' +
        SC.txt(x + 18, y + 4, lab);
    },
    C: function (x, y, o, lab, id, lx, ly) {
      var h = o === 'h', s = '<g class="el"' + gid(id) + '>' + (h
        ? '<line class="plate" x1="' + (x - 4) + '" y1="' + (y - 12) + '" x2="' + (x - 4) + '" y2="' + (y + 12) + '"/><line class="plate" x1="' + (x + 4) + '" y1="' + (y - 12) + '" x2="' + (x + 4) + '" y2="' + (y + 12) + '"/>'
        : '<line class="plate" x1="' + (x - 12) + '" y1="' + (y - 4) + '" x2="' + (x + 12) + '" y2="' + (y - 4) + '"/><line class="plate" x1="' + (x - 12) + '" y1="' + (y + 4) + '" x2="' + (x + 12) + '" y2="' + (y + 4) + '"/>') + '</g>';
      if (lab) { s += SC.txt(lx === undefined ? (h ? x - 8 : x + 18) : lx, ly === undefined ? (h ? y - 18 : y + 4) : ly, lab); }
      return s;
    },
    V: function (x, y, o, lab, id, lx, ly) {
      var h = o === 'h', s = '<g class="el"' + gid(id) + '><circle class="src" cx="' + x + '" cy="' + y + '" r="16"/>' + (h
        ? '<line class="srcl" x1="' + (x - 16) + '" y1="' + y + '" x2="' + (x + 16) + '" y2="' + y + '"/>'
        : '<line class="srcl" x1="' + x + '" y1="' + (y - 16) + '" x2="' + x + '" y2="' + (y + 16) + '"/>') + '</g>';
      if (lab) { s += SC.txt(lx === undefined ? x - 8 : lx, ly === undefined ? y - 22 : ly, lab); }
      return s;
    },
    I: function (x, y, o, lab, id, lx, ly) {
      var h = o === 'h', s = '<g class="el"' + gid(id) + '><circle class="src" cx="' + x + '" cy="' + y + '" r="16"/>' + (h
        ? '<line class="srcl" x1="' + x + '" y1="' + (y - 16) + '" x2="' + x + '" y2="' + (y + 16) + '"/>'
        : '<line class="srcl" x1="' + (x - 16) + '" y1="' + y + '" x2="' + (x + 16) + '" y2="' + y + '"/>') + '</g>';
      if (lab) { s += SC.txt(lx === undefined ? x - 8 : lx, ly === undefined ? y - 22 : ly, lab); }
      return s;
    },
    M: function (x, y, letter, id) {
      return '<g class="el"' + gid(id) + '><circle class="src" cx="' + x + '" cy="' + y + '" r="15"/>' +
        '<text class="meter" x="' + x + '" y="' + (y + 5) + '" text-anchor="middle">' + esc(letter) + '</text></g>';
    },
    arr: function (x1, y1, x2, y2, lab, lx, ly, cls) {
      var a = Math.atan2(y2 - y1, x2 - x1), L = 8, W = 3.6, bx = x2 - Math.cos(a) * L, by = y2 - Math.sin(a) * L;
      var head = n1(x2) + ',' + n1(y2) + ' ' + n1(bx - Math.sin(a) * W) + ',' + n1(by + Math.cos(a) * W) + ' ' +
        n1(bx + Math.sin(a) * W) + ',' + n1(by - Math.cos(a) * W);
      return '<g class="' + (cls || 'ua') + '"><line x1="' + n1(x1) + '" y1="' + n1(y1) + '" x2="' + n1(bx) + '" y2="' + n1(by) +
        '"/><polygon points="' + head + '"/></g>' + (lab ? SC.txt(lx, ly, lab) : '');
    },
    meshArrow: function (cx, cy, r, lab) {
      var a0 = -2.4, a1 = 2.0, x0 = cx + r * Math.cos(a0), y0 = cy + r * Math.sin(a0), x1 = cx + r * Math.cos(a1), y1 = cy + r * Math.sin(a1);
      var t = a1 + Math.PI / 2, hx = x1 + Math.cos(t) * 7, hy = y1 + Math.sin(t) * 7;
      return '<g class="mesh"><path d="M' + n1(x0) + ',' + n1(y0) + ' A' + r + ',' + r + ' 0 1 1 ' + n1(x1) + ',' + n1(y1) + '"/>' +
        '<polygon points="' + n1(x1) + ',' + n1(y1) + ' ' + n1(x1 + Math.cos(t) * 8 - Math.cos(a1) * 4) + ',' + n1(y1 + Math.sin(t) * 8 - Math.sin(a1) * 4) +
        ' ' + n1(x1 + Math.cos(t) * 8 + Math.cos(a1) * 4) + ',' + n1(y1 + Math.sin(t) * 8 + Math.sin(a1) * 4) + '"/></g>' +
        SC.txt(cx, cy + 4, lab, 'node', 'middle') + (hx ? '' : '');
    }
  };

  /* ---------- Kacheln und Tabellen ---------- */
  function tiles(el, list) {
    el.innerHTML = '<div class="kacheln">' + list.map(function (t) {
      return '<div class="kachel"><div class="k">' + t[0] + '</div><div class="v">' + t[1] + '</div></div>';
    }).join('') + '</div>';
  }
  function rows(el, data, heads) {
    var h = heads ? '<thead><tr>' + heads.map(function (x) { return '<th scope="col">' + x + '</th>'; }).join('') + '</tr></thead>' : '';
    el.innerHTML = '<table class="vals">' + h + '<tbody>' + data.map(function (r) {
      return '<tr>' + r.map(function (c) { return '<td>' + c + '</td>'; }).join('') + '</tr>';
    }).join('') + '</tbody></table>';
  }
  function matHTML(A, f) {
    f = f || function (v) { return num(v, 3); };
    return '<span class="mat"><span class="mat-in" data-spalten="' + A[0].length + '">' + A.map(function (r) {
      return r.map(function (v) { return '<span>' + f(v) + '</span>'; }).join('');
    }).join('') + '</span></span>';
  }

  /* ---------- Bedienelemente ---------- */
  var zaehler = 0;
  function controls(el, specs, cb) {
    var st = {}, pre = 'c' + (++zaehler), ctl = {}, k;
    function lesen(sp) {
      var e = ctl[sp.k];
      if (sp.type === 'seg') { return e.dataset.wert; }
      if (sp.type === 'check') { return e.checked; }
      if (sp.type === 'number') {
        var v = parseFloat(String(e.value).replace(',', '.'));
        return (isFinite(v) ? v : sp.val) * (sp.scale || 1);
      }
      var x = parseFloat(e.value);
      return sp.log ? Math.pow(10, x) : x;
    }
    function zeige(sp) {
      var o = ctl[sp.k + '-out'];
      if (!o) { return; }
      var v = st[sp.k];
      o.textContent = sp.show ? sp.show(v) : (sp.unit ? (sp.log ? fmt(v, sp.unit) : num(v, 3) + ' ' + sp.unit) : num(v, 3));
    }
    function alle() { specs.forEach(function (sp) { st[sp.k] = lesen(sp); zeige(sp); }); }
    var html = '<div class="steuerung">' + specs.map(function (sp) {
      var id = pre + '-' + sp.k, lab = sp.label;
      if (sp.type === 'seg') {
        return '<div class="seg-zeile"><span class="seg-label">' + lab + '</span><div class="seg" role="group" aria-label="' + esc(lab) + '">' +
          sp.options.map(function (o) { return '<button type="button" class="seg-knopf" data-k="' + sp.k + '" data-wert="' + o[0] + '" aria-pressed="' + (o[0] === sp.val) + '">' + o[1] + '</button>'; }).join('') + '</div></div>';
      }
      if (sp.type === 'check') {
        return '<label class="check-zeile" for="' + id + '"><input type="checkbox" id="' + id + '"' + (sp.val ? ' checked' : '') + '><span>' + lab + '</span></label>';
      }
      if (sp.type === 'number') {
        return '<label class="zahl-zeile" for="' + id + '"><span>' + lab + (sp.unit ? ' in ' + sp.unit : '') + '</span><input type="number" step="any" id="' + id + '" value="' + sp.val + '"></label>';
      }
      var mn = sp.min, mx = sp.max, v = sp.log ? Math.log10(sp.val) : sp.val;
      return '<div class="regler-zeile2"><div class="regler-kopf"><label for="' + id + '">' + lab + '</label><output id="' + id + '-out" for="' + id + '"></output></div>' +
        '<input type="range" id="' + id + '" min="' + mn + '" max="' + mx + '" step="' + sp.step + '" value="' + v + '"></div>';
    }).join('') + '</div>';
    el.innerHTML = html;
    specs.forEach(function (sp) {
      var id = pre + '-' + sp.k;
      if (sp.type === 'seg') {
        ctl[sp.k] = el.querySelector('.seg-knopf[data-k="' + sp.k + '"]').parentNode;
        ctl[sp.k].dataset.wert = sp.val;
        Array.prototype.forEach.call(ctl[sp.k].querySelectorAll('.seg-knopf'), function (b) {
          b.addEventListener('click', function () {
            ctl[sp.k].dataset.wert = b.dataset.wert;
            Array.prototype.forEach.call(ctl[sp.k].querySelectorAll('.seg-knopf'), function (c) { c.setAttribute('aria-pressed', String(c === b)); });
            alle(); cb(st);
          });
        });
      } else {
        ctl[sp.k] = el.querySelector('#' + id);
        ctl[sp.k + '-out'] = el.querySelector('#' + id + '-out');
        ctl[sp.k].addEventListener('input', function () { alle(); cb(st); });
        ctl[sp.k].addEventListener('change', function () { alle(); cb(st); });
      }
    });
    st.set = function (key, wert) {
      var sp = specs.filter(function (s) { return s.k === key; })[0], e = ctl[key];
      if (!sp) { return; }
      if (sp.type === 'check') { e.checked = !!wert; }
      else if (sp.type === 'seg') { e.dataset.wert = wert; }
      else if (sp.type === 'number') { e.value = wert / (sp.scale || 1); }
      else { e.value = sp.log ? Math.log10(wert) : wert; }
      alle(); cb(st);
    };
    st.el = function (key) { return ctl[key]; };
    alle(); cb(st);
    return st;
  }

  /* ---------- Schrittfolge ---------- */
  function stepper(el, texte, onStep) {
    var i = 0;
    el.innerHTML = '<div class="schrittfolge"><div class="schritt-knoepfe"><button type="button" class="knopf sekundaer" data-r="z">◀ zurück</button>' +
      '<span class="schritt-zaehler" aria-live="polite"></span><button type="button" class="knopf primaer" data-r="v">weiter ▶</button></div><p class="schritt-text"></p></div>';
    var z = el.querySelector('.schritt-zaehler'), t = el.querySelector('.schritt-text');
    function ein() {
      z.textContent = 'Schritt ' + i + ' von ' + (texte.length - 1);
      t.innerHTML = texte[i]();
      el.querySelector('[data-r="z"]').disabled = i === 0;
      el.querySelector('[data-r="v"]').disabled = i === texte.length - 1;
      onStep(i);
    }
    el.querySelector('[data-r="z"]').addEventListener('click', function () { if (i > 0) { i--; ein(); } });
    el.querySelector('[data-r="v"]').addEventListener('click', function () { if (i < texte.length - 1) { i++; ein(); } });
    ein();
    return { refresh: ein, set: function (k) { i = Math.max(0, Math.min(texte.length - 1, k)); ein(); } };
  }

  /* ---------- Diagramm ---------- */
  function schritt(max) {
    var roh = max / 5, mag = Math.pow(10, Math.floor(Math.log10(roh))), k = [1, 2, 2.5, 5, 10], i;
    for (i = 0; i < k.length; i++) { if (k[i] * mag >= roh) { return k[i] * mag; } }
    return 10 * mag;
  }
  function ticks(a, b, log) {
    var o = [], v;
    if (log) {
      for (v = Math.ceil(Math.log10(a) - 1e-9); v <= Math.log10(b) + 1e-9; v++) { o.push(Math.pow(10, v)); }
      return o;
    }
    var s = schritt(b - a), n = 0;
    if (!(s > 0)) { return o; }
    var k0 = Math.ceil(a / s - 1e-9), k;
    for (k = k0; k * s <= b + 1e-9 * s && n < 60; k++, n++) { o.push(k * s); }
    return o;
  }
  function plot(svg, o) {
    var W = 480, H = 240, ml = 54, mr = 16, mt = 14, mb = 34, bw = W - ml - mr, bh = H - mt - mb;
    var x0 = o.x[0], x1 = o.x[1], y0 = o.y[0], y1 = o.y[1];
    if (!(x1 > x0)) { x1 = x0 + 1; }
    if (!(y1 > y0)) { y1 = y0 + 1; }
    var fx = function (x) { return ml + (o.xlog ? (Math.log10(x) - Math.log10(x0)) / (Math.log10(x1) - Math.log10(x0)) : (x - x0) / (x1 - x0)) * bw; };
    var fy = function (y) { return mt + bh - (y - y0) / (y1 - y0) * bh; };
    var xf = o.xf || function (v) { return num(v, 3); }, yf = o.yf || function (v) { return num(v, 3); };
    var s = '', t, i;
    ticks(x0, x1, o.xlog).forEach(function (v) {
      s += '<line class="p-raster" x1="' + n1(fx(v)) + '" y1="' + mt + '" x2="' + n1(fx(v)) + '" y2="' + (mt + bh) + '"/><text class="p-text" x="' + n1(fx(v)) + '" y="' + (H - 16) + '" text-anchor="middle">' + esc(xf(v)) + '</text>';
    });
    ticks(y0, y1, false).forEach(function (v) {
      s += '<line class="p-raster" x1="' + ml + '" y1="' + n1(fy(v)) + '" x2="' + (ml + bw) + '" y2="' + n1(fy(v)) + '"/><text class="p-text" x="' + (ml - 6) + '" y="' + n1(fy(v) + 4) + '" text-anchor="end">' + esc(yf(v)) + '</text>';
    });
    s += '<line class="p-achse" x1="' + ml + '" y1="' + (mt + bh) + '" x2="' + (ml + bw) + '" y2="' + (mt + bh) + '"/><line class="p-achse" x1="' + ml + '" y1="' + mt + '" x2="' + ml + '" y2="' + (mt + bh) + '"/>';
    (o.hl || []).forEach(function (h) {
      s += '<line class="p-hilf" x1="' + ml + '" y1="' + n1(fy(h.y)) + '" x2="' + (ml + bw) + '" y2="' + n1(fy(h.y)) + '"/>' +
        (h.label ? '<text class="p-text p-text-stark" x="' + (ml + bw - 4) + '" y="' + n1(fy(h.y) - 5) + '" text-anchor="end">' + esc(h.label) + '</text>' : '');
    });
    (o.vl || []).forEach(function (v) {
      if (v.x < x0 || v.x > x1) { return; }
      s += '<line class="p-hilf" x1="' + n1(fx(v.x)) + '" y1="' + mt + '" x2="' + n1(fx(v.x)) + '" y2="' + (mt + bh) + '"/>' +
        (v.label ? '<text class="p-text p-text-stark" x="' + n1(fx(v.x) + 4) + '" y="' + (mt + 11) + '">' + esc(v.label) + '</text>' : '');
    });
    (o.series || []).forEach(function (se, k) {
      var cls = se.cls || 's' + (k === 0 ? 0 : k);
      var pts = se.pts.filter(function (p) { return isFinite(p[0]) && isFinite(p[1]); }).map(function (p) { return n1(fx(p[0])) + ',' + n1(Math.max(mt - 4, Math.min(mt + bh + 4, fy(p[1])))); }).join(' ');
      s += '<polyline class="p-serie ' + cls + '" points="' + pts + '"/>';
      if (se.label && se.pts[se.lp || 0]) {
        t = se.pts[se.lp || 0];
        s += '<text class="p-text p-text-stark" x="' + n1(fx(t[0]) + 6) + '" y="' + n1(fy(t[1]) - 6) + '">' + esc(se.label) + '</text>';
      }
    });
    (o.marks || []).forEach(function (m) {
      if (!isFinite(m.x) || !isFinite(m.y)) { return; }
      s += '<circle class="p-marke ' + (m.cls || 'mk1') + '" cx="' + n1(fx(m.x)) + '" cy="' + n1(fy(m.y)) + '" r="4.5"/>' +
        (m.label ? '<text class="p-text p-text-stark" x="' + n1(fx(m.x) + 8) + '" y="' + n1(fy(m.y) + (m.dy || -8)) + '">' + esc(m.label) + '</text>' : '');
    });
    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    svg.setAttribute('role', 'img');
    svg.innerHTML = s;
    i = 0;
  }

  /* Fragenliste (Markdown-Liste): Kästchen je Durchgang und Nummer vor jede Frage */
  function kaesten(ol) {
    if (!ol) { return; }
    ol.classList.add('q');
    Array.prototype.forEach.call(ol.children, function (li, i) {
      var text = document.createElement('span'), boxes = document.createElement('span'), nr = document.createElement('span'), n;
      text.className = 'text';
      while (li.firstChild) { text.appendChild(li.firstChild); }
      boxes.className = 'boxes';
      for (n = 1; n <= 3; n++) {
        var c = document.createElement('input');
        c.type = 'checkbox';
        c.setAttribute('aria-label', 'Frage ' + (i + 1) + ', Durchgang ' + n);
        boxes.appendChild(c);
      }
      nr.className = 'nr';
      nr.textContent = (i + 1) + '.';
      li.appendChild(boxes); li.appendChild(nr); li.appendChild(text);
    });
  }

  /* Seiten starten erst, wenn das DOM steht */
  function bereit(fn) {
    if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', fn); } else { fn(); }
  }

  var api = { $: $, SC: SC, controls: controls, tiles: tiles, rows: rows, plot: plot, stepper: stepper, solve: solve, matHTML: matHTML,
    col: col, fmt: fmt, num: num, par: par, lin: lin, logs: logs, sub: sub, setCls: setCls, bereit: bereit, kaesten: kaesten, esc: esc };
  window.GET = api;
  Object.keys(api).forEach(function (k) { window[k] = api[k]; });
}());
