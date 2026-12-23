/* Moderator page: Commute Mo route reports (wrong or missing routes, fares, stops). Made by Dunong (https://dunong.org). */
(function () {
  var P = window.Py, $ = function (id) { return document.getElementById(id); };
  if (!P || !$('rr-mod')) return;
  var KINDS = { 'wrong-route': 'Wala na o iba na ang ruta', 'missing-route': 'Kulang na ruta', 'wrong-fare': 'Mali ang pamasahe', 'wrong-stop': 'Mali ang sakayan, babaan o lugar', 'wrong-time': 'Mali ang tagal ng biyahe', other: 'Iba pa' };
  function key() { return sessionStorage.getItem('presyo.mod') || ''; }
  function api(path, body) { return P.call('/api/mod' + path, { key: key(), body: body }); }
  function when(ms) { return new Date(ms).toLocaleString('fil-PH', { timeZone: 'Asia/Manila', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }); }
  function safeLink(u) { return /^https:\/\/presyo\.dunong\.org\/|^http:\/\/(127\.0\.0\.1|localhost):8788\//.test(u || '') ? u : ''; }
  /* ride counts: the routes people rode most, from phones that chose to share (worker: /api/mod/ride-counts) */
  var MODES = { jeep: 'Jeep', bus: 'Bus', uv: 'UV Express', p2p: 'P2P', prov: 'Provincial bus', l1: 'LRT-1', l2: 'LRT-2', m3: 'MRT-3', pnr: 'PNR', ferry: 'Ferry', cr: 'EDSA Carousel' };
  function counts() {
    if (!$('rc-mod')) return;
    api('/ride-counts?days=' + ($('rc-year').checked ? 365 : 30)).then(function (d) {
      $('rc-sum').textContent = d.trips + ' biyahe mula ' + d.from + '.';
      $('rc-list').innerHTML = d.routes.length ? '<table style="width:100%;border-collapse:collapse"><tbody>' + d.routes.map(function (r) {
        var p = String(r.route).split('|');
        return '<tr style="border-top:1px solid var(--line)"><td style="padding:6px 8px 6px 0">' + P.esc(MODES[p[0]] || p[0]) + (p[1] ? ' <b>' + P.esc(p[1]) + '</b>' : '') + ' ' + P.esc(p[2] || '') + '</td><td style="text-align:right;font-weight:700">' + Number(r.n) + '</td></tr>';
      }).join('') + '</tbody></table>' : '<p class="muted">Wala pang bilang.</p>';
    }).catch(function (e) { $('rc-list').textContent = e.message; });
  }
  if ($('rc-year')) $('rc-year').addEventListener('change', counts);
  function load() {
    counts();
    api('/route-reports' + ($('rr-all').checked ? '?all=1' : '')).then(function (d) {
      var c = {}; (d.counts || []).forEach(function (x) { c[x.status] = x.n; });
      $('rr-sum').textContent = (c['new'] || 0) + ' bago · ' + (c.done || 0) + ' tapos na';
      $('rr-list').innerHTML = d.reports.map(function (r) {
        var link = safeLink(r.link);
        return '<div class="it"><b>' + P.esc(KINDS[r.kind] || r.kind) + '</b>' + (r.status !== 'new' ? ' <span class="chip">' + P.esc(r.status) + '</span>' : '') +
          ' <span class="kv">' + when(r.created) + ' · ' + P.esc(r.lang) + ' · phone ' + P.esc(String(r.dev || '').slice(0, 6)) + '</span>' +
          (r.route ? '<br>Ruta: <b>' + P.esc(r.route) + '</b>' : '') +
          '<p style="white-space:pre-wrap;margin:6px 0">' + P.esc(r.msg) + '</p>' +
          ((r.frm || r.dest) ? '<span class="kv">Biyahe: ' + P.esc((r.frm || '?') + ' → ' + (r.dest || '?')) + '</span>' : '') +
          (link ? ' <a href="' + P.esc(link) + '" target="_blank" rel="noopener">buksan sa Commute Mo</a>' : '') +
          (r.trip ? '<details><summary class="kv">Buong biyahe na nakita nila</summary><pre style="white-space:pre-wrap;font-size:13px">' + P.esc(r.trip) + '</pre></details>' : '') +
          (r.contact ? '<br><span class="kv">Contact: ' + P.esc(r.contact) + '</span>' : '') +
          (r.note ? '<br><span class="kv">Note: ' + P.esc(r.note) + '</span>' : '') +
          '<div class="actions">' + (r.status === 'new' ? '<button class="btn sm" data-rr="' + r.id + '" data-ra="done">Tapos na</button>' : '<button class="btn sm line" data-rr="' + r.id + '" data-ra="new">Ibalik sa bago</button>') +
          '<button class="btn sm red" data-rr="' + r.id + '" data-ra="delete">Burahin</button><button class="btn sm red" data-rr="' + r.id + '" data-ra="ban">Burahin at i-ban ang phone</button></div></div>';
      }).join('') || '<p class="muted">Wala.</p>';
    }).catch(function (e) { $('rr-list').textContent = e.message; });
  }
  $('rr-mod').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-rr]'); if (!b) return;
    var a = b.getAttribute('data-ra'), body = { action: a };
    if (a === 'done') { var n = prompt('Note (opsyonal), hal. "inayos sa PR 20":', ''); if (n === null) return; body.note = n; }
    if ((a === 'delete' || a === 'ban') && !confirm(a === 'ban' ? 'Burahin at i-ban ang phone na ito?' : 'Burahin ang report?')) return;
    b.disabled = true;
    api('/route-report/' + b.getAttribute('data-rr'), body).then(load).catch(function (e2) { P.toast(e2.message, 4000); b.disabled = false; });
  });
  $('rr-all').addEventListener('change', load);
  new MutationObserver(function () { if (!$('app').hidden) load(); }).observe($('app'), { attributes: true, attributeFilter: ['hidden'] });
  if (!$('app').hidden) load();
})();
