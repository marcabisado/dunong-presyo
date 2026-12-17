/* Krudo promos: fuel brands' published promos that are still running, from the report server (/api/promos),
   or from /data/promos.json when the server can't be reached. Made by Dunong (https://dunong.org). */
(function () {
  var P = window.Py, box = document.getElementById('promos');
  if (!P || !box) return;
  var list = document.getElementById('pr-list'), sum = document.getElementById('pr-sum'), kindsEl = document.getElementById('pr-kinds');
  var KINDS = { discount: 'Discount sa gas', card: 'Card o bank discount', raffle: 'Raffle', service: 'Libreng PMS o serbisyo', freebie: 'Libreng item', points: 'Rewards points', other: 'Iba pa' };
  var ORDER = ['discount', 'card', 'raffle', 'service', 'freebie', 'points', 'other'];
  var COLORS = { Petron: '#1d4f9c', Shell: '#d9a400', Caltex: '#d2232a', Phoenix: '#e8701a', Unioil: '#0a7d3e', Seaoil: '#1b75bb', PTT: '#2a4ea2', Total: '#e2001a', 'Flying V': '#c8102e', Cleanfuel: '#00964f', Jetti: '#f0a400', EcoOil: '#3c9a3c' };
  var MON = ['Ene', 'Peb', 'Mar', 'Abr', 'May', 'Hun', 'Hul', 'Ago', 'Set', 'Okt', 'Nob', 'Dis'];
  var items = [], kind = '';

  function today() { return new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10); }
  function days(a, b) { return Math.round((Date.parse(b + 'T00:00:00Z') - Date.parse(a + 'T00:00:00Z')) / 86400e3); }
  function d(s, yr) { var p = s.split('-'); return MON[+p[1] - 1] + ' ' + (+p[2]) + (yr ? ', ' + p[0] : ''); }
  function span(x) {
    if (x.start && x.end) return x.start.slice(0, 4) === x.end.slice(0, 4) ? d(x.start) + ' – ' + d(x.end, 1) : d(x.start, 1) + ' – ' + d(x.end, 1);
    if (x.end) return 'Hanggang ' + d(x.end, 1);
    return '';
  }
  /* what the driver needs first: is it running today, and until when */
  function when(x, t) {
    if (x.start && x.start > t) { var s = days(t, x.start); return { cls: 'blue', txt: s === 1 ? 'Magsisimula bukas' : 'Magsisimula sa ' + d(x.start) }; }
    if (x.end) {
      var n = days(t, x.end);
      if (n === 0) return { cls: 'red', txt: 'Huling araw ngayon' };
      if (n === 1) return { cls: 'red', txt: 'Matatapos bukas' };
      if (n <= 7) return { cls: 'red', txt: n + ' araw na lang' };
      return { cls: 'green', txt: 'Tuloy ngayon' };
    }
    return { cls: '', txt: 'Tuloy-tuloy' };
  }
  function card(x, t) {
    var w = when(x, t), c = COLORS[x.brand] || '#56657a';
    var dates = x.until && !x.end ? x.until : (span(x) + (x.until && x.until !== span(x) ? ' (' + x.until + ')' : ''));
    return '<li class="promo" style="--pc:' + c + '">' +
      '<div class="promo-top"><span class="promo-brand">' + P.esc(x.brand) + '</span><span class="chip">' + P.esc(KINDS[x.kind] || x.kind) + '</span>' +
      '<span class="chip ' + w.cls + '">' + P.esc(w.txt) + '</span></div>' +
      '<b class="promo-t">' + P.esc(x.title) + '</b>' +
      (x.what ? '<p>' + P.esc(x.what) + '</p>' : '') +
      '<p class="promo-when"><span aria-hidden="true">📅</span> ' + P.esc(dates || 'Walang nakasulat na petsa') + '</p>' +
      (x.area ? '<p class="promo-area"><span aria-hidden="true">📍</span> ' + P.esc(x.area) + '</p>' : '') +
      (x.who ? '<details><summary>Kondisyon</summary><p>' + P.esc(x.who) + '</p></details>' : '') +
      '<p class="src">Source: ' + (x.src ? '<a href="' + P.esc(x.src) + '" target="_blank" rel="noopener nofollow">' + P.esc(x.srcname || x.brand) + '</a>' : P.esc(x.srcname || '')) +
      (x.checked ? ' · huling tiningnan ' + P.esc(d(x.checked, 1)) : '') + '</p></li>';
  }
  function render() {
    var t = today();
    var live = items.filter(function (x) { return !x.end || x.end >= t; });
    live.sort(function (a, b) {
      var sa = a.start && a.start > t, sb = b.start && b.start > t;             /* running first, then upcoming, then ongoing programs */
      var ra = a.end ? (sa ? 1 : 0) : 2, rb = b.end ? (sb ? 1 : 0) : 2;
      if (ra !== rb) return ra - rb;
      return (a.end || a.start || '').localeCompare(b.end || b.start || '') || a.brand.localeCompare(b.brand);
    });
    var have = ORDER.filter(function (k) { return live.some(function (x) { return x.kind === k; }); });
    if (kind && have.indexOf(kind) < 0) kind = '';
    kindsEl.innerHTML = '<button type="button" data-k="" aria-pressed="' + !kind + '">Lahat (' + live.length + ')</button>' +
      have.map(function (k) { return '<button type="button" data-k="' + k + '" aria-pressed="' + (k === kind) + '">' + P.esc(KINDS[k]) + '</button>'; }).join('');
    var shown = kind ? live.filter(function (x) { return x.kind === kind; }) : live;
    var brands = []; live.forEach(function (x) { if (brands.indexOf(x.brand) < 0) brands.push(x.brand); });
    sum.textContent = live.length ? live.length + ' promo mula sa ' + brands.length + ' brand na tuloy pa ngayong ' + d(t, 1) + '. Ang petsa ay ayon sa opisyal na page ng brand, bangko o DOE.' : 'Wala pang nakalistang promo na tuloy ngayon.';
    list.innerHTML = shown.map(function (x) { return card(x, t); }).join('');
  }
  kindsEl.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-k]'); if (!b) return;
    kind = b.getAttribute('data-k'); render();
  });
  function fromFile() { return P.json('/data/promos.json').then(function (j) { return j.promos || []; }); }
  (P.api ? P.call('/api/promos').then(function (j) { return j.promos || []; }).catch(fromFile) : fromFile())
    .then(function (p) { items = p; box.hidden = false; render(); })
    .catch(function () { box.hidden = false; sum.textContent = 'Hindi ma-load ang promos ngayon. Subukan ulit mamaya.'; });
})();
