/* Krudo moderator page: add, edit, hide and delete the brands' promos. Made by Dunong (https://dunong.org). */
(function () {
  var P = window.Py, $ = function (id) { return document.getElementById(id); };
  if (!P || !$('promos-mod')) return;
  var F = ['brand', 'kind', 'title', 'what', 'who', 'area', 'start', 'end', 'until', 'src', 'srcname', 'checked'];
  var KINDS = { discount: 'Discount sa gas', card: 'Card o bank discount', raffle: 'Raffle', service: 'Libreng PMS o serbisyo', freebie: 'Libreng item', points: 'Rewards points', other: 'Iba pa' };
  var rows = [], today = '';
  function key() { return sessionStorage.getItem('presyo.mod') || ''; }
  function api(path, body) { return P.call('/api/mod' + path, { key: key(), body: body }); }
  function manila() { return new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10); }

  function clearForm() {
    $('pf-id').value = ''; F.forEach(function (f) { $('pf-' + f).value = ''; });
    $('pf-kind').value = 'discount'; $('pf-checked').value = manila();
    $('pf-go').textContent = 'Idagdag ang promo'; $('pf-new').hidden = true; $('pf-err').textContent = '';
  }
  function fill(x) {
    $('pf-id').value = x.id; F.forEach(function (f) { $('pf-' + f).value = x[f] || ''; });
    $('pf-go').textContent = 'I-save ang pagbabago'; $('pf-new').hidden = false; $('pf-err').textContent = '';
    $('promos-h').scrollIntoView({ behavior: 'smooth' });
  }
  function load() {
    if (!key()) return;
    api('/promos').then(function (d) {
      rows = d.promos || []; today = d.today || manila();
      $('pf-list').innerHTML = rows.map(function (x) {
        var over = x.end && x.end < today, st = x.status === 'hidden' ? 'nakatago' : over ? 'tapos na' : x.start && x.start > today ? 'parating' : 'nasa Krudo';
        return '<div class="it"' + (over || x.status === 'hidden' ? ' style="opacity:.6"' : '') + '><b>' + P.esc(x.brand) + ': ' + P.esc(x.title) + '</b> <span class="kv">' +
          P.esc(KINDS[x.kind] || x.kind) + ' · ' + P.esc((x.start || '') + (x.end ? ' hanggang ' + x.end : '') + (x.until ? ' (' + x.until + ')' : '')) + ' · ' + st + '</span>' +
          '<br><span class="kv">' + P.esc(x.what || '') + '</span><br><a class="kv" href="' + P.esc(x.src) + '" target="_blank" rel="noopener nofollow">' + P.esc(x.srcname || x.src) + '</a>' +
          '<div class="actions"><button class="btn sm" type="button" data-pe="' + P.esc(x.id) + '">Baguhin</button>' +
          (x.status === 'hidden' ? '<button class="btn sm line" type="button" data-pa="show" data-pid="' + P.esc(x.id) + '">Ipakita</button>' : '<button class="btn sm line" type="button" data-pa="hide" data-pid="' + P.esc(x.id) + '">Itago</button>') +
          '<button class="btn sm red" type="button" data-pa="delete" data-pid="' + P.esc(x.id) + '">Burahin</button></div></div>';
      }).join('') || '<p class="muted">Wala pang promo. I-tap ang "I-load ang promos mula sa site".</p>';
    }).catch(function (e) { $('pf-list').innerHTML = '<p class="err">' + P.esc(e.message) + '</p>'; });
  }
  $('pf').addEventListener('submit', function (e) {
    e.preventDefault();
    var b = { id: $('pf-id').value || undefined };
    F.forEach(function (f) { b[f] = $('pf-' + f).value.trim(); });
    ['start', 'end', 'checked'].forEach(function (f) { if (!b[f]) b[f] = null; });
    $('pf-go').disabled = true; $('pf-err').textContent = '';
    api('/promos', b).then(function () { P.toast(b.id ? 'Na-save ang promo.' : 'Naidagdag ang promo.'); clearForm(); load(); })
      .catch(function (e2) { $('pf-err').textContent = e2.message; }).then(function () { $('pf-go').disabled = false; });
  });
  $('pf-new').addEventListener('click', clearForm);
  $('pf-list').addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.hasAttribute('data-pe')) { var id = b.getAttribute('data-pe'); fill(rows.filter(function (x) { return x.id === id; })[0]); return; }
    var a = b.getAttribute('data-pa'); if (!a) return;
    if (a === 'delete' && !confirm('Burahin ang promo? Hindi na ito babalik kahit i-load ulit mula sa site.')) return;
    b.disabled = true;
    api('/promo/' + b.getAttribute('data-pid'), { action: a }).then(load).catch(function (e2) { P.toast(e2.message, 4000); b.disabled = false; });
  });
  $('pf-import').addEventListener('click', function () {
    P.json('/data/promos.json').then(function (d) { return api('/promos/import', { promos: d.promos }); })
      .then(function (j) { $('pf-impres').textContent = j.added + ' bagong promo ang naidagdag.' + (j.bad && j.bad.length ? ' May ' + j.bad.length + ' na hindi tinanggap.' : ''); load(); })
      .catch(function (e) { P.toast(e.message, 4000); });
  });
  clearForm();
  /* the page's own login shows #app; load the promos whenever it does */
  new MutationObserver(function () { if (!$('app').hidden) load(); }).observe($('app'), { attributes: true, attributeFilter: ['hidden'] });
  if (!$('app').hidden) load();
})();
