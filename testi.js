// Mostra il testo pubblicato dal pannello (registro nel database). Se non si riesce, resta il testo scritto nella pagina.
(function () {
  var box = document.querySelector('[data-testo]'); if (!box) return;
  var me = document.currentScript, base = me.getAttribute('data-url'), key = me.getAttribute('data-key'), tipo = box.getAttribute('data-testo');
  var legale = tipo === 'termini' || tipo === 'privacy', col = legale ? tipo + '_text' : 'body';
  var q = legale ? 'legal_versions?select=version,' + col : 'legal_docs?select=version,body&kind=eq.' + tipo;
  function esc(s) { return s.replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function link(s) {
    return esc(s).replace(/(https?:\/\/[^\s<>()]+[^\s<>().,;:])|([A-Za-z0-9._+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+)|((frogsapp\.com\/)?(termini|privacy|contatti-dsa|elimina-account)\.html)/g, function (x, url, mail, d, pagina, sito, nome) {
      if (url) return '<a href="' + url + '" rel="noopener">' + url + '</a>';
      if (mail) return '<a href="mailto:' + mail + '">' + mail + '</a>';
      return '<a href="' + nome + '.html">' + x + '</a>';
    });
  }
  function pagina(testo) {
    var righe = testo.split('\n'), h = '', elenco = false;
    // il piè di pagina è già scritto nella pagina
    while (righe.length && (!righe[righe.length - 1].trim() || /^Titolare del trattamento: .*·/.test(righe[righe.length - 1]))) righe.pop();
    righe.forEach(function (r) {
      r = r.trim();
      var li = r.indexOf('- ') === 0;
      if (elenco && !li) { h += '</ul>'; elenco = false; }
      if (!r) return;
      if (li) { if (!elenco) { h += '<ul>'; elenco = true; } h += '<li>' + link(r.slice(2)) + '</li>'; }
      else if (r.indexOf('## ') === 0) h += '<h2>' + link(r.slice(3)) + '</h2>';
      else if (r.indexOf('# ') === 0) h += '<h1>' + link(r.slice(2)) + '</h1>';
      else h += (/^Versione( del)? \d{1,2} [a-zì]+ \d{4}$/.test(r) ? '<p class="meta">' : '<p>') + link(r) + '</p>';
    });
    return h + (elenco ? '</ul>' : '');
  }
  fetch(base + '/rest/v1/' + q + '&order=version.desc&limit=1', { headers: { apikey: key }, cache: 'no-store' })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (d) { var t = d && d[0] && d[0][col]; if (typeof t === 'string' && t.trim().length >= 200) box.innerHTML = pagina(t); })
    .catch(function () { });
})();
