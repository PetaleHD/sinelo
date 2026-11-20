/* Prüft jede <lp-formel> der gebauten GET-Seiten mit dem lokalen KaTeX (throwOnError).
   Aufruf (Node nur zum Prüfen, nicht für den Build): node tools/formeln_pruefen.js [dist] */
const fs = require('fs'), path = require('path');
const katex = require(path.join(__dirname, '../vendor/katex/katex.min.js'));
const dist = process.argv[2] || 'dist';
const un = s => s.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&amp;/g, '&');
let n = 0, fehler = 0;
for (const seite of fs.readdirSync(path.join(dist, 'de/get'))) {
  const html = fs.readFileSync(path.join(dist, 'de/get', seite, 'index.html'), 'utf8');
  for (const m of html.matchAll(/<lp-formel( anzeige)?>(.*?)<\/lp-formel>/gs)) {
    n++;
    try { katex.renderToString(un(m[2]), { displayMode: !!m[1], throwOnError: true, trust: false }); }
    catch (e) { fehler++; console.log('FEHLER', seite, '::', un(m[2]).slice(0, 90), '::', e.message.slice(0, 120)); }
  }
}
console.log(`${n} Formeln geprüft, ${fehler} Fehler`);
process.exit(fehler ? 1 : 0);
