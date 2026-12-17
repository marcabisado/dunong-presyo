/* Krudo, the gas price app of Dunong Presyo (presyo.dunong.org/krudo/). Made by Dunong (https://dunong.org). */
(function () {
  var P = window.Py, C = window.PRESYO, $ = function (id) { return document.getElementById(id); }, t = P.t;
  var DAY = 86400e3, FRESH_DAYS = 7, REFRESH = 60e3;
  var doe = null, board = null, boardCity = '', boardErr = '';
  var city = P.pref('city') || 'paranaque', fuel = P.pref('fuel') || 'Diesel';
  var code = P.code();
  if (code) $('reporter').classList.add('on');
  var reports = !!C.api;

  function reportCity(c) { return reports && C.reportCities.indexOf(c) >= 0; }

  /* ---------- map (assets/map.js) ---------- */
  var km = window.KrudoMap ? window.KrudoMap.init($('kmap'), { reportOn: function () { return reportCity(city) && board && boardCity === city; } }) : null;
  var spots = {}; /* station lists from data/stations/<city>.json, shown on the map when reports can't load */
  function showMap(items, ref) {
    var box = $('kmap'); if (!km || !box) return;
    var was = box.hidden; box.hidden = !items;
    avgLine(items ? ref : null);
    if (!items) return;
    if (was) km.resize();
    km.update(items, fuel, city);
  }
  function staticItems() {
    var sp = spots[city];
    if (sp === undefined) {
      var c = city; spots[c] = null;
      P.json('/data/stations/' + c + '.json').then(function (d) { spots[c] = d.stations || []; if (c === city) { addAreas(); renderBoard(); } }).catch(function () { spots[c] = []; });
      return null;
    }
    var ref = average([]);
    return sp && sp.length ? sp.map(function (s) { var x = Object.assign({ p: {} }, s), e = doeEst(x); return { s: x, kind: 'none', doe: doeFor(x), est: e, cmp: e && e.hi - e.lo <= 2 ? compare((e.lo + e.hi) / 2, ref) : null }; }) : null;
  }
  /* barangay of each station (the "area" field in data/stations/<city>.json), for the leaderboard */
  function addAreas() {
    if (!board) return;
    var sp = spots[boardCity];
    if (sp === undefined) { var c = city; if (c === boardCity) staticItems(); return; }
    var by = {}; (sp || []).forEach(function (s) { if (s.area) by[s.id] = s.area; });
    board.stations.forEach(function (s) { if (!s.area && by[s.id]) s.area = by[s.id]; });
  }
  function boardBtn(s) { return '<button class="btn sm soft" type="button" data-pb="' + P.esc(s.id) + '">Price board</button>'; }
  /* the line under a station's name: its own name if it differs from the brand, and the barangay */
  function stMore(s) { var m = P.stationParts(s).more; return m.length ? '<div class="st">' + P.esc(m.join(' · ')) + '</div>' : ''; }
  function mapBtn(s) { return km && s.lat != null ? '<button class="btn sm soft" type="button" data-map="' + P.esc(s.id) + '">' + t('Sa mapa', 'On the map') + '</button>' : ''; }

  /* ---------- controls ---------- */
  function fillFuels() {
    $('fuels').innerHTML = P.FUELS.map(function (f) {
      return '<button type="button" data-f="' + P.esc(f[0]) + '" aria-pressed="' + (f[0] === fuel) + '">' + P.esc(f[1]) + '</button>';
    }).join('');
  }
  $('fuels').addEventListener('click', function (e) {
    var b = e.target.closest('button[data-f]'); if (!b) return;
    fuel = b.getAttribute('data-f'); P.pref('fuel', fuel); fillFuels(); render();
  });
  function fuelNames() {
    var el = $('fuel-names'); if (!el) return;
    var n = P.gradeNames(fuel);
    el.textContent = n.length ? t('Tawag ng mga brand: ', 'What the brands call it: ') + n.join(', ') + '.' : '';
  }
  function fillCities() {
    var keys = doe ? Object.keys(doe.cities) : ['paranaque'];
    if (keys.indexOf(city) < 0) city = keys.indexOf('paranaque') >= 0 ? 'paranaque' : keys[0];
    $('city').innerHTML = keys.map(function (k) {
      var n = doe ? doe.cities[k].name : 'Parañaque';
      return '<option value="' + k + '"' + (k === city ? ' selected' : '') + '>' + P.esc(n) + (reportCity(k) ? '' : t(' (DOE range lang)', ' (DOE range only)')) + '</option>';
    }).join('');
  }
  $('city').addEventListener('change', function () { city = this.value; P.pref('city', city); render(); loadBoard(); });
  function cityName(k) { return doe && doe.cities[k] ? doe.cities[k].name : (k === 'paranaque' ? 'Parañaque' : k); }

  /* ---------- DOE ---------- */
  function renderDoe() {
    $('doe-city').textContent = cityName(city);
    var tb = $('doe').tBodies[0];
    if (!doe) { tb.innerHTML = '<tr><td colspan="2">' + t('Hindi ma-load ang DOE data ngayon.', "Can't load the DOE data right now.") + '</td></tr>'; return; }
    var row = doe.cities[city] && doe.cities[city].rows[fuel];
    $('doe-sum').textContent = t('DOE, presyo noong ' + (doe.checked || doe.label) + '. Saklaw ng ' + P.fuelName(fuel) + ' sa bawat brand.', 'DOE, prices on ' + (doe.checked || doe.label) + '. ' + P.fuelName(fuel) + ' range for each brand.');
    if (!row || !Object.keys(row.brands).length) {
      tb.innerHTML = '<tr><td colspan="2">' + P.esc(t('Walang nakuhang presyo ng ' + P.fuelName(fuel) + ' sa ' + cityName(city) + ' ngayong linggo.', 'No ' + P.fuelName(fuel) + ' prices for ' + cityName(city) + ' this week.')) + '</td></tr>';
    } else {
      var bs = Object.keys(row.brands).sort(function (a, b) { return row.brands[a][0] - row.brands[b][0]; });
      tb.innerHTML = bs.map(function (b) { return '<tr><td>' + P.esc(b) + '</td><td class="n">' + P.range(row.brands[b]) + '</td></tr>'; }).join('') +
        (row.common ? '<tr class="common"><td>Common price</td><td class="n">' + P.peso(row.common) + '</td></tr>' : '') +
        (row.range ? '<tr><td>Overall range</td><td class="n">' + P.range(row.range) + '</td></tr>' : '');
    }
    var nk = (fuel === 'RON 97' || fuel === 'RON 100') && doe.ncr['RON 97/100'] ? 'RON 97/100' : fuel, n = doe.ncr[nk];
    $('ncr-sum').textContent = n ? t('Buong Metro Manila (', 'All of Metro Manila (') + (nk === 'RON 97/100' ? t('Gasolina 97 at 100', 'Gasoline 97 and 100') : P.fuelName(fuel)) + '): ' + P.range(n.range) + (n.common ? ', common price ' + P.peso(n.common) : '') + '.' : '';
    $('doe-src').innerHTML = 'Source: <a href="' + P.esc(doe.source) + '" target="_blank" rel="noopener">Department of Energy, NCR price monitoring, ' + P.esc(doe.label) + '</a>. <a href="/guides/paano-basahin-doe-price-monitoring/">' + t('Paano ito basahin ›', 'How to read it (in Tagalog) ›') + '</a>';
  }

  /* ---------- stations ---------- */
  function doeFor(st) {
    var row = doe && doe.cities[city] && doe.cities[city].rows[fuel];
    if (!row) return null;
    return row.brands[st.brand] || row.brands.Independent && st.brand && doe.brands.indexOf(st.brand) < 0 && row.brands.Independent || null;
  }
  /* DOE monitors early in its week, after that week's Tuesday change, so only the changes announced after that Tuesday move its range */
  function doeBase(week) { var t = Date.parse(week + 'T06:00:00+08:00'), dow = new Date(t + 8 * 3600e3).getUTCDay(); return t + ((2 - dow + 7) % 7) * 864e5; }
  function doeAdj() {
    if (!doe || !doe.week || !board || boardCity !== city || !board.adjust) return 0;
    var from = doeBase(doe.week), now = Date.now(), g = GROUP[fuel], t = 0;
    board.adjust.forEach(function (a) { if (a.eff > from && a.eff <= now && a[g] != null) t += a[g]; });
    return Math.round(t * 100) / 100;
  }
  /* this week's estimate for a station: its brand's DOE range from last week, moved by the changes announced since */
  function doeEst(st) {
    var d = doeFor(st); if (!d) return null;
    var t = doeAdj(), r2 = function (v) { return Math.round((v + t) * 100) / 100; };
    return { lo: r2(d[0]), hi: r2(d[1]), adj: t, raw: d, label: doe.label, brand: st.brand };
  }
  function renderBoard() {
    var list = $('board'), list2 = $('board2'), sum = $('st-sum');
    var on = reportCity(city);
    $('st-actions').hidden = !on; $('osm-credit').hidden = !on;
    if (!on || !board || boardCity !== city) renderLeader();
    if (!on) {
      list.innerHTML = ''; $('noreport').hidden = true; showMap(staticItems(), average([]));
      sum.textContent = reports ? t('Wala pang listahan ng stations para sa ' + cityName(city) + '. Nagsisimula kami sa Parañaque; malapit na ang ibang lungsod. Nasa ibaba ang DOE range.', 'There is no station list for ' + cityName(city) + ' yet. We are starting with Parañaque; other cities are coming soon. The DOE range is below.') : t('Malapit na ang report ng drivers. Nasa ibaba ang DOE range.', "Drivers' reports are coming soon. The DOE range is below.");
      return;
    }
    if (boardErr && (!board || boardCity !== city)) { list.innerHTML = ''; $('noreport').hidden = true; sum.textContent = boardErr + t(' Nasa ibaba pa rin ang DOE range.', ' The DOE range is still below.'); showMap(staticItems(), average([])); return; }
    if (!board || boardCity !== city) { sum.textContent = t('Kinukuha ang reports…', 'Getting the reports…'); list.innerHTML = ''; showMap(staticItems(), average([])); return; }
    var now = Date.now(), change = P.lastChange(now), rows = [], none = [];
    board.stations.forEach(function (s) {
      var r = s.p[fuel];
      if (!r) { none.push(s); return; }
      var old = now - r.at > FRESH_DAYS * DAY, before = r.at < change && !r.est, est = !!r.est && !r.held && !old;
      rows.push({ s: s, r: r, rankable: !r.held && !old && !before && !r.est, est: est, old: old, before: before });
    });
    /* fresh driver prices first, then estimates (older reports moved by the week's announced change), then the rest */
    function tier(x) { return x.rankable ? 0 : x.est ? 1 : 2; }
    rows.sort(function (a, b) { return (tier(a) - tier(b)) || (a.r.held - b.r.held) || (a.old - b.old) || (a.r.price - b.r.price); });
    var rank = 0;
    rows.forEach(function (x) { x.rank = x.rankable ? ++rank : 0; });
    list.innerHTML = rows.map(function (x) {
      var s = x.s, r = x.r, badges = [], rank = x.rank;
      if (r.held) badges.push('<span class="badge held">' + t('Hinihintay ang kumpirmasyon', 'Waiting for confirmation') + '</span>');
      else if (x.est) badges.push('<span class="badge est">' + t('Tantiya', 'Estimate') + '</span>');
      else if (x.old) badges.push('<span class="badge old">' + t('Luma na ang report', 'Old report') + '</span>');
      else if (x.before) badges.push('<span class="badge old">' + t('Bago ang price change', 'Before the price change') + '</span>');
      if (r.trusted) badges.push('<span class="badge trust">' + t('Reporter ng Dunong', 'Dunong reporter') + '</span>');
      if (r.photo) badges.push('<a class="badge" href="' + P.esc(P.img(r.photo)) + '" target="_blank" rel="noopener">' + t('May larawan', 'Has a photo') + '</a>');
      var d = doeFor(s);
      var who = r.confirms ? (r.confirms + 1) + t(' phone ang nag-report', ' phones reported it') : '1 report';
      var estNote = r.est ? '<span>' + t('Na-report na ' + P.peso(r.reported) + ', ' + P.signed(r.adj) + ' ayon sa anunsiyo ng oil companies', 'Reported at ' + P.peso(r.reported) + ', ' + P.signed(r.adj) + ' per the oil companies\' announcement') + '</span>' : '';
      return '<li class="' + (x.rankable && rank === 1 ? 'top' : '') + '">' +
        '<div><div class="nm">' + (x.rankable ? '<span class="rank">' + rank + '</span>' : '') + P.stationHead(s) + '</div>' + stMore(s) + '</div>' +
        '<div class="pr">' + (r.est ? '≈ ' : '') + P.peso(r.price) + '<small>' + P.esc(P.fuelLabel(s.brand, fuel)) + ' · ' + P.esc(P.ago(r.at)) + '</small></div>' +
        '<div class="meta">' + badges.join('') + estNote + '<span>' + who + (r.nick ? t(', unang nag-report: ', ', first reported by ') + P.esc(r.nick) : '') + '</span>' + (d ? '<span>· DOE ' + P.esc(s.brand) + ': ' + P.range(d) + '</span>' : '') + '</div>' +
        '<div class="acts">' + (r.est ? '' : '<button class="btn sm" type="button" data-ok="' + r.id + '">' + t('Tama ito', "It's correct") + '</button>') + '<button class="btn sm line" type="button" data-bad="' + r.id + '" data-st="' + P.esc(s.id) + '">' + t('Mali ang presyo', 'Wrong price') + '</button><button class="btn sm soft" type="button" data-rep="' + P.esc(s.id) + '">' + t('I-report', 'Report') + '</button>' + mapBtn(s) + boardBtn(s) + '</div></li>';
    }).join('');
    renderLeader();
    var ref = average(rows);
    showMap(rows.map(function (x) {
      var kind = x.rankable ? (x.rank <= 3 ? 'top' : 'ok') : x.est ? 'est' : 'weak';
      return { s: x.s, r: x.r, kind: kind, rank: x.rank, old: x.old, doe: doeFor(x.s), est: doeEst(x.s), cmp: kind === 'weak' ? null : compare(x.r.price, ref) };
    }).concat(none.map(function (s) { var e = doeEst(s); return { s: s, kind: 'none', doe: doeFor(s), est: e, cmp: e && e.hi - e.lo <= 2 ? compare((e.lo + e.hi) / 2, ref) : null }; })), ref);
    var fresh = rows.filter(function (x) { return x.rankable; }).length, ests = rows.filter(function (x) { return x.est; }).length;
    sum.textContent = (rows.length ? (fresh ? t(fresh + ' station ang may bagong report ng ' + P.fuelName(fuel) + ' ngayong linggo. Pinakamura ang nasa itaas.', fresh + (fresh === 1 ? ' station has' : ' stations have') + ' a new ' + P.fuelName(fuel) + ' report this week. The cheapest is on top.') : t('Wala pang bagong report ngayong linggo. Makakatulong ka: i-report ang presyo na nakita mo.', 'No new reports this week yet. You can help: report the price you saw.'))
      : t('Wala pang report ng ' + P.fuelName(fuel) + ' sa ' + cityName(city) + '. Ikaw na ang mauna!', 'No ' + P.fuelName(fuel) + ' reports in ' + cityName(city) + ' yet. Be the first!')) + weekLine(change, ests);
    $('noreport').hidden = !none.length;
    $('noreport-sum').textContent = t(none.length + ' station na wala pang report ng ' + P.fuelName(fuel), none.length + (none.length === 1 ? ' station' : ' stations') + ' with no ' + P.fuelName(fuel) + ' report yet');
    list2.innerHTML = none.map(function (s) {
      var e = doeEst(s);
      var pr = !e ? t('Wala pang report', 'No report yet') : e.adj ? '≈ ' + P.range([e.lo, e.hi]) + '<small>' + t('Tantiya: DOE ', 'Estimate: DOE ') + P.esc(e.label) + ', ' + P.esc(P.signed(e.adj)) + t(' mula noon', ' since then') + '</small>' : 'DOE ' + P.range(e.raw) + '<small>' + P.esc(e.label) + '</small>';
      return '<li class="none"><div><div class="nm">' + P.stationHead(s) + '</div>' + stMore(s) + '</div><div class="pr">' + pr + '</div><div class="acts"><button class="btn sm soft" type="button" data-rep="' + P.esc(s.id) + '">' + t('I-report', 'Report') + '</button>' + mapBtn(s) + '</div></li>';
    }).join('');
  }
  /* ---------- pin colors ----------
     Each price is compared with this week's average for the chosen fuel in the city: the average of fresh driver reports
     (this week, after Tuesday's change, not waiting for confirmation, not estimates) once there are at least MIN_AVG of them;
     before that, the DOE's common price for the city (or the middle of its range), moved by the week's announced change.
     Within NEAR pesos of the average is "near" (yellow); lower is green, higher is red. Estimates get the same color, but pale.
     Old reports and prices waiting for confirmation stay gray: they aren't compared. */
  var MIN_AVG = 3, NEAR = 0.5;
  function average(rows) {
    var fresh = rows.filter(function (x) { return x.rankable; });
    if (fresh.length >= MIN_AVG) return { v: Math.round(fresh.reduce(function (a, x) { return a + x.r.price; }, 0) / fresh.length * 100) / 100, n: fresh.length, from: 'reports' };
    var row = doe && doe.cities[city] && doe.cities[city].rows[fuel];
    var base = row && (row.common || (row.range ? (row.range[0] + row.range[1]) / 2 : 0));
    if (!base) return null;
    return { v: Math.round((base + doeAdj()) * 100) / 100, n: fresh.length, from: 'doe' };
  }
  function compare(price, ref) {
    if (!ref || price == null) return null;
    var d = Math.round((price - ref.v) * 100) / 100;
    return { d: d, avg: ref.v, tone: d < -NEAR ? 'lo' : d > NEAR ? 'hi' : 'mid' };
  }
  function avgLine(ref) {
    var el = $('kmap-avg'); if (!el) return;
    el.textContent = !ref ? '' : ref.from === 'reports'
      ? t('Kulay ng pin: kumpara sa average ng ' + P.fuelName(fuel) + ' ngayong linggo, ' + P.peso(ref.v) + ', mula sa ' + ref.n + ' bagong report.', 'Pin colors: compared with this week\'s ' + P.fuelName(fuel) + ' average, ' + P.peso(ref.v) + ', from ' + ref.n + ' new reports.')
      : t('Kulay ng pin: kumpara sa common price ng DOE para sa ' + P.fuelName(fuel) + ', ' + P.peso(ref.v) + ', dahil kulang pa sa ' + MIN_AVG + ' ang bagong report ngayong linggo.', 'Pin colors: compared with the DOE\'s common ' + P.fuelName(fuel) + ' price, ' + P.peso(ref.v) + ', since there are fewer than ' + MIN_AVG + ' new reports this week.');
  }

  /* the week's announced change for this fuel, from the report server (entered by the moderator each Monday or Tuesday) */
  var GROUP = { 'RON 100': 'gasoline', 'RON 97': 'gasoline', 'RON 95': 'gasoline', 'RON 91': 'gasoline', 'Diesel': 'diesel', 'Diesel Plus': 'diesel', 'Kerosene': 'kerosene' };
  function weekLine(change, ests) {
    var a = board && board.adjust && board.adjust[0];
    if (!a || a.eff < change) return '';
    var v = a[GROUP[fuel]];
    if (v == null) return '';
    if (P.lang === 'en') return ' This week, ' + (v === 0 ? P.fuelName(fuel) + ' prices did not move' : P.fuelName(fuel) + ' moved ' + P.signed(v) + ' per liter') + ' per the oil companies\' announcement' +
      (ests ? ', so the price of ' + ests + (ests === 1 ? ' station' : ' stations') + ' reported before then is an estimate until a new report comes in.' : '.');
    return ' Ngayong linggo, ' + (v === 0 ? 'walang galaw ang presyo ng ' + P.fuelName(fuel) : P.signed(v) + ' kada litro ang ' + P.fuelName(fuel)) + ' ayon sa anunsiyo ng oil companies' +
      (ests ? ', kaya tantiya ang presyo ng ' + ests + ' station na na-report bago nito hanggang may bagong report.' : '.');
  }
  function render() { fuelNames(); renderDoe(); renderBoard(); }

  function loadBoard() {
    if (!reportCity(city)) return;
    var c = city;
    P.call('/api/board?city=' + encodeURIComponent(c)).then(function (j) { if (c !== city) return; board = j; boardCity = c; boardErr = ''; addAreas(); photoField(j.photos !== false); renderBoard(); openLinked(); })
      .catch(function (e) { if (c !== city) return; boardErr = t('Hindi ma-load ang reports ngayon (', "Can't load the reports right now (") + e.message + ').'; renderBoard(); });
  }
  /* the price board photo field shows only when the report server can keep photos */
  function photoField(on) { var f = $('rp-photo'); if (!f) return; f.closest('label').style.display = on ? '' : 'none'; if (!on) { f.value = ''; photo = null; $('rp-prev').style.display = 'none'; } }
  function findStation(id) { return board && board.stations.filter(function (s) { return s.id === id; })[0]; }

  /* ---------- dialogs ---------- */
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-close]'); if (t) { t.closest('dialog').close(); return; }
    t = e.target.closest('[data-rep]'); if (t) { openReport(t.getAttribute('data-rep')); return; }
    t = e.target.closest('[data-map]'); if (t) { if (km) km.focus(t.getAttribute('data-map')); return; }
    t = e.target.closest('[data-pb]'); if (t) { openBoard(t.getAttribute('data-pb')); return; }
    t = e.target.closest('[data-ok]'); if (t) { confirmReport(t); return; }
    t = e.target.closest('[data-bad]'); if (t) { openFlag(t.getAttribute('data-bad'), t.getAttribute('data-st')); }
  });

  /* the report and add-station checks start when their form opens; the flag one also serves the "Tama ito" button, so it starts at load */
  var tsR = P.turnstile($('rp-ts'), { lazy: true }), tsA = P.turnstile($('ad-ts'), { lazy: true }), tsF = P.turnstile($('fl-ts')), chosen = null, near = null, photo = null;
  /* one price box for each fuel the chosen station sells (its brand's own names), the other grades under "Iba pang gas";
     only the boxes with a price are sent, all in one report */
  var typed = {};
  function keepTyped() { document.querySelectorAll('#dlg-report [data-g]').forEach(function (i) { typed[i.getAttribute('data-g')] = i.value; }); }
  function fillReportFuels(s) {
    keepTyped();
    var mine = s ? P.stationFuels(s, false) : P.FUELS.map(function (f) { return { grade: f[0], name: f[1], plain: f[1], note: '', product: false }; }), have = {};
    mine.forEach(function (f) { have[f.grade] = 1; });
    var rest = s ? P.FUELS.filter(function (f) { return !have[f[0]]; }).map(function (f) { return { grade: f[0], name: f[1], plain: f[1], note: '', product: false }; }) : [];
    var row = function (f) {
      var id = 'rp-g-' + f.grade.replace(/\W+/g, '-').toLowerCase();
      return '<label class="rp-row" for="' + id + '"><span>' + P.esc(f.name) + (f.product ? '<small>' + P.esc(f.plain + (f.note ? ', ' + f.note : '')) + '</small>' : '') + '</span>' +
        '<input class="in" id="' + id + '" data-g="' + P.esc(f.grade) + '" inputmode="decimal" placeholder="' + P.esc(t('hal. 68.60', 'e.g. 68.60')) + '" autocomplete="off" value="' + P.esc(typed[f.grade] || '') + '"></label>';
    };
    $('rp-rows').innerHTML = mine.map(row).join('');
    $('rp-rows2').innerHTML = rest.map(row).join('');
    $('rp-more').hidden = !rest.length;
    $('rp-more').open = rest.some(function (f) { return typed[f.grade]; });
  }
  fillReportFuels(null);
  $('rp-nick').value = P.pref('nick') || '';

  function stationList() {
    var q = $('rp-q').value.trim().toLowerCase(), all = board ? board.stations.slice() : [];
    if (near) all.forEach(function (s) { s._km = s.lat != null ? P.km(near[0], near[1], s.lat, s.lng) : 1e9; });
    var hits = all.filter(function (s) { return !q || (s.name + ' ' + s.brand + ' ' + (s.street || '')).toLowerCase().indexOf(q) >= 0; });
    if (near) hits.sort(function (a, b) { return a._km - b._km; });
    $('rp-list').innerHTML = hits.slice(0, 30).map(function (s) {
      return '<button type="button" role="option" data-pick="' + P.esc(s.id) + '" aria-selected="' + (chosen === s.id) + '">' + P.stationHead(s, true) + '<small>' + P.esc(P.stationParts(s).more.concat(near && s._km < 1e8 ? [s._km.toFixed(1) + ' km'] : []).join(' · ')) + '</small></button>';
    }).join('') || '<p class="empty" style="padding:10px 12px">' + t('Walang tugma. <a href="#" id="rp-add">Idagdag ang station ›</a>', 'No match. <a href="#" id="rp-add">Add the station ›</a>') + '</p>';
  }
  function pick(id) {
    chosen = id; var s = findStation(id);
    fillReportFuels(s);
    $('rp-chosen').hidden = !s; $('rp-chosen').innerHTML = s ? '<span class="rp-lbl">' + t('Napili:', 'Chosen:') + '</span> ' + P.stationHead(s, true) : '';
    $('rp-list').hidden = !!s; $('rp-q').value = '';
  }
  $('rp-list').addEventListener('click', function (e) {
    var b = e.target.closest('[data-pick]'); if (b) { pick(b.getAttribute('data-pick')); var first = document.querySelector('#rp-rows [data-g="' + fuel + '"]') || document.querySelector('#rp-rows [data-g]'); if (first) first.focus(); return; }
    if (e.target.id === 'rp-add') { e.preventDefault(); $('dlg-report').close(); openAdd(); }
  });
  $('rp-q').addEventListener('input', function () { $('rp-list').hidden = false; stationList(); });
  $('rp-chosen').addEventListener('click', function () { $('rp-list').hidden = false; stationList(); });
  $('rp-near').addEventListener('click', function () {
    if (!navigator.geolocation) { P.toast(t('Walang location sa browser na ito.', 'This browser has no location.')); return; }
    $('rp-near').disabled = true;
    navigator.geolocation.getCurrentPosition(function (p) { near = [p.coords.latitude, p.coords.longitude]; $('rp-near').disabled = false; $('rp-list').hidden = false; stationList(); },
      function () { $('rp-near').disabled = false; P.toast(t('Hindi makuha ang lokasyon. Hanapin na lang ang pangalan.', "Can't get your location. Search for the name instead.")); }, { timeout: 10000, maximumAge: 120000 });
  });
  $('rp-photo').addEventListener('change', function () {
    var f = this.files[0]; photo = null; $('rp-prev').style.display = 'none';
    if (!f) return;
    P.shrink(f, 1280, 0.8).then(function (b) { photo = b; $('rp-prev').src = URL.createObjectURL(b); $('rp-prev').style.display = 'block'; })
      .catch(function (e) { P.toast(e.message); });
  });
  function openReport(stationId) {
    if (!board) { P.toast(t('Hinihintay pa ang listahan ng stations.', 'Still waiting for the station list.')); return; }
    $('rp-err').textContent = ''; $('rp-photo').value = ''; photo = null; $('rp-prev').style.display = 'none';
    typed = {}; document.querySelectorAll('#dlg-report [data-g]').forEach(function (i) { i.value = ''; });
    fillReportFuels(null); chosen = null; $('rp-chosen').hidden = true; $('rp-list').hidden = false;
    if (stationId) pick(stationId); else stationList();
    $('dlg-report').showModal(); tsR.prime();
  }
  $('btn-report').addEventListener('click', function () { openReport(''); });
  function parsePrice(v) { return parseFloat(String(v).replace(',', '.').replace(/[^\d.]/g, '')); }
  $('rp-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var err = $('rp-err'), prices = [], bad = [];
    document.querySelectorAll('#dlg-report [data-g]').forEach(function (i) {
      var row = i.closest('.rp-row'); row.classList.remove('bad');
      if (!i.value.trim()) return;
      var v = parsePrice(i.value), g = i.getAttribute('data-g');
      if (v >= 30 && v <= 200) prices.push({ fuel: g, price: v }); else { row.classList.add('bad'); bad.push(row.querySelector('span').firstChild.textContent); }
    });
    if (!chosen) { err.textContent = t('Piliin muna ang station.', 'Choose the station first.'); return; }
    if (bad.length) { err.textContent = t('Tingnan ang presyo ng ' + bad.join(', ') + ': dapat ₱30 hanggang ₱200 kada litro, hal. 68.60.', 'Check the price of ' + bad.join(', ') + ': it should be ₱30 to ₱200 per liter, e.g. 68.60.'); return; }
    if (!prices.length) { err.textContent = t('Ilagay kahit isang presyo kada litro, hal. 68.60.', 'Enter at least one price per liter, e.g. 68.60.'); return; }
    var nick = $('rp-nick').value.trim(); P.pref('nick', nick);
    var st = findStation(chosen), btn = $('rp-go'); btn.disabled = true; err.textContent = '';
    var label = function (g) { return st ? P.fuelLabel(st.brand, g) : P.fuelName(g); };
    tsR.send(function (token) {
      return P.call('/api/reports', { body: { station: chosen, prices: prices, nick: nick, code: code, token: token } });
    }).then(function (j) {
      var up = photo && !j.confirmed ? P.call('/api/reports/' + j.id + '/photo', { method: 'PUT', body: photo }).catch(function (e) { P.toast(t('Na-send ang report, pero hindi ang larawan: ', 'The report was sent, but not the photo: ') + e.message, 5000); }) : Promise.resolve();
      return up.then(function () {
        $('dlg-report').close();
        var res = j.results || [], n = res.length || 1, skip = (j.skipped || []).map(label);
        var msg = j.confirmed ? (n > 1 ? t('Salamat! Kinumpirma mo ang parehong mga presyo na na-report na.', 'Thank you! You confirmed the same prices that were already reported.') : t('Salamat! Kinumpirma mo ang parehong presyo na na-report na.', 'Thank you! You confirmed the same price that was already reported.'))
          : j.status === 'held' ? t('Salamat! Malayo sa DOE range ang ' + res.filter(function (x) { return x.status === 'held'; }).map(function (x) { return label(x.fuel); }).join(', ') + ', kaya lalabas ito bilang "Hinihintay ang kumpirmasyon" hanggang may ibang magkumpirma o may larawan.', 'Thank you! ' + res.filter(function (x) { return x.status === 'held'; }).map(function (x) { return label(x.fuel); }).join(', ') + ' is far from the DOE range, so it shows as "Waiting for confirmation" until someone else confirms it or there is a photo.')
          : n > 1 ? t('Salamat! Nasa listahan na ang ' + n + ' presyo na na-report mo.', 'Thank you! Your ' + n + ' prices are on the list.') : t('Salamat! Nasa listahan na ang report mo.', 'Thank you! Your report is on the list.');
        if (skip.length) msg += t(' Hindi na isinama ang ' + skip.join(', ') + ' dahil na-report mo na ito sa nakaraang 3 oras.', ' ' + skip.join(', ') + ' was left out because you reported it in the last 3 hours.');
        P.toast(msg, 6000);
        var sent = prices.map(function (x) { return x.fuel; });
        if (sent.indexOf(fuel) < 0) { fuel = sent[0]; P.pref('fuel', fuel); fillFuels(); renderDoe(); }
        loadBoard();
      });
    }).catch(function (e) { err.textContent = e.message; }).then(function () { btn.disabled = false; });
  });

  function confirmReport(btn) {
    btn.disabled = true;
    tsF.send(function (token) { return P.call('/api/reports/' + btn.getAttribute('data-ok') + '/confirm', { body: { token: token } }); })
      .then(function () { P.toast(t('Salamat sa pagkumpirma!', 'Thanks for confirming!')); loadBoard(); })
      .catch(function (e) { P.toast(e.message, 6000); btn.disabled = false; });
  }
  var flagId = null, flagSt = null;
  function openFlag(id, st) {
    flagId = id; flagSt = st; var s = findStation(st), r = s && s.p[fuel];
    $('fl-what').textContent = s ? P.stationText(s) + ': ' + P.fuelLabel(s.brand, fuel) + ' ' + (r ? P.peso(r.price) : '') : '';
    $('fl-reason').value = ''; $('fl-err').textContent = ''; $('dlg-flag').showModal(); tsF.prime();
  }
  $('fl-report').addEventListener('click', function () { $('dlg-flag').close(); openReport(flagSt); });
  $('fl-form').addEventListener('submit', function (e) {
    e.preventDefault();
    tsF.send(function (token) { return P.call('/api/reports/' + flagId + '/flag', { body: { reason: $('fl-reason').value.trim(), token: token } }); })
      .then(function () { $('dlg-flag').close(); P.toast(t('Salamat. Titingnan ito.', "Thank you. We'll look into it.")); loadBoard(); })
      .catch(function (e2) { $('fl-err').textContent = e2.message; });
  });

  function openAdd() { $('ad-err').textContent = ''; $('dlg-add').showModal(); tsA.prime(); }
  $('btn-add').addEventListener('click', openAdd);
  $('ad-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var name = $('ad-name').value.trim(), street = $('ad-street').value.trim();
    if (name.length < 3 || street.length < 3) { $('ad-err').textContent = t('Ilagay ang pangalan at kalye ng station.', "Enter the station's name and street."); return; }
    tsA.send(function (token) {
      return P.call('/api/stations/suggest', { body: { city: city, name: name, brand: $('ad-brand').value, street: street, note: $('ad-note').value.trim(), token: token } });
    }).then(function () { $('dlg-add').close(); $('ad-form').reset(); P.toast(t('Salamat! Lalabas ito kapag natingnan na ng moderator.', 'Thank you! It will show once a moderator has checked it.'), 4500); })
      .catch(function (e2) { $('ad-err').textContent = e2.message; });
  });

  /* ---------- leaderboard: cheapest fresh prices in the city and in each barangay ---------- */
  var lbArea = '', lbRows = [];
  /* only prices a driver saw this week, after Tuesday's price change, that aren't waiting for confirmation and aren't estimates */
  function fresh(r, now) { return r && !r.held && !r.est && now - r.at <= FRESH_DAYS * DAY && r.at >= P.lastChange(now); }
  function freshClass(r, now) { var h = (now - r.at) / 3600e3; return h < 24 ? 'f1' : h < 72 ? 'f2' : 'f3'; }
  function lbLabel(s) { var n = P.productName(s.brand, fuel); return s.brand && s.brand !== 'Independent' ? s.brand + ' · ' + (n || P.fuelName(fuel)) : P.fuelName(fuel); }
  function renderLeader() {
    var sec = $('leader'); if (!sec) return;
    if (!board || boardCity !== city || !reportCity(city)) { sec.hidden = true; return; }
    sec.hidden = false;
    var now = Date.now(), all = [];
    board.stations.forEach(function (s) { var r = s.p[fuel]; if (fresh(r, now)) all.push({ s: s, r: r, label: lbLabel(s), fuel: fuel }); });
    all.sort(function (a, b) { return a.r.price - b.r.price || b.r.at - a.r.at; });
    /* barangays: from the station list; shown once the list has them */
    var areas = {};
    board.stations.forEach(function (s) { if (s.area) areas[s.area] = (areas[s.area] || 0) + 1; });
    var names = Object.keys(areas).sort(function (a, b) { return a.localeCompare(b); });
    if (names.indexOf(lbArea) < 0) lbArea = '';
    var sel = $('lb-area');
    sel.parentNode.hidden = !names.length;
    sel.innerHTML = '<option value="">' + P.esc(t('Buong ' + cityName(city), 'All of ' + cityName(city))) + '</option>' + names.map(function (a) { return '<option value="' + P.esc(a) + '"' + (a === lbArea ? ' selected' : '') + '>' + P.esc(a) + '</option>'; }).join('');
    lbRows = all.filter(function (x) { return !lbArea || x.s.area === lbArea; });
    var place = lbArea ? lbArea + ', ' + cityName(city) : cityName(city);
    $('h-lb-place').textContent = place;
    $('lb-sum').textContent = lbRows.length ? t('Pinakamurang ' + P.fuelName(fuel) + ' sa ' + place + ', mula sa ' + lbRows.length + ' station na may report ngayong linggo.', 'Cheapest ' + P.fuelName(fuel) + ' in ' + place + ', from ' + lbRows.length + (lbRows.length === 1 ? ' station' : ' stations') + ' with a report this week.')
      : t('Wala pang bagong report ng ' + P.fuelName(fuel) + ' sa ' + place + ' ngayong linggo. I-report ang presyo na nakita mo para lumabas dito.', 'No new ' + P.fuelName(fuel) + ' reports in ' + place + ' this week yet. Report the price you saw so it shows here.');
    $('lb').innerHTML = lbRows.slice(0, 10).map(function (x, i) {
      var s = x.s, r = x.r;
      return '<li' + (i === 0 ? ' class="top"' : '') + '><span class="lb-n">' + (i + 1) + '</span><div class="lb-w">' + P.stationHead(s, true) + '<span>' + P.esc([P.fuelLabel(s.brand, fuel)].concat(P.stationParts(s).more.filter(function (m) { return !lbArea || m !== s.area; })).join(' · ')) + '</span>' +
        '<span class="lb-t"><i class="' + freshClass(r, now) + '"></i>' + P.esc(P.ago(r.at)) + (r.confirms ? ', ' + (r.confirms + 1) + t(' phone ang nag-report', ' phones reported it') : '') + '</span></div>' +
        '<div class="lb-p">' + P.peso(r.price) + '</div><div class="lb-a">' + boardBtn(s) + mapBtn(s) + '</div></li>';
    }).join('');
    $('lb-share').hidden = !lbRows.length;
    /* cheapest in each barangay */
    var best = {};
    all.forEach(function (x) { if (x.s.area && !best[x.s.area]) best[x.s.area] = x; });
    var bn = names.filter(function (a) { return best[a]; });
    $('lb-by').hidden = lbArea !== '' || !bn.length;
    $('lb-tbl').tBodies[0].innerHTML = bn.map(function (a) {
      var x = best[a];
      return '<tr><td>' + P.esc(a) + '</td><td>' + P.stationHead(x.s, true) + '<small>' + P.esc([P.fuelLabel(x.s.brand, fuel)].concat(P.stationParts(x.s).more.filter(function (m) { return m !== x.s.area; })).join(' · ')) + '</small></td><td class="n">' + P.peso(x.r.price) + '<br><small>' + P.esc(P.ago(x.r.at)) + '</small></td></tr>';
    }).join('');
  }
  $('lb-area').addEventListener('change', function () { lbArea = this.value; renderLeader(); });
  $('lb-share').addEventListener('click', function () {
    var place = lbArea ? lbArea + ', ' + cityName(city) : cityName(city);
    showImage(window.KrudoBoard.leaderboard(lbRows, t('Pinakamurang ', 'Cheapest ') + P.fuelName(fuel), place), {
      title: 'Leaderboard: ' + P.fuelName(fuel) + t(' sa ', ' in ') + place,
      file: t('krudo-pinakamura-', 'krudo-cheapest-') + window.KrudoBoard.slug(P.fuelName(fuel) + ' ' + place) + '.png',
      text: t('Pinakamurang ' + P.fuelName(fuel) + ' sa ' + place + ' ngayong linggo, ayon sa report ng drivers sa Krudo.', 'Cheapest ' + P.fuelName(fuel) + ' in ' + place + ' this week, from drivers\' reports on Krudo.'),
      url: (C.site || location.origin) + '/krudo/'
    });
  });

  /* ---------- price board picture of one station ---------- */
  var shown = null;
  function openBoard(id) {
    var s = findStation(id);
    if (!s) { s = (spots[city] || []).filter(function (x) { return x.id === id; })[0]; if (s) s = Object.assign({ p: {} }, s); }
    if (!s || !window.KrudoBoard) { P.toast(t('Hindi makita ang station.', "Can't find the station.")); return; }
    var nm = [s.brand !== 'Independent' ? s.brand : '', s.name !== s.brand ? s.name : '', s.street].filter(Boolean).join(' ');
    showImage(window.KrudoBoard.station(s, cityName(city)), {
      title: 'Price board: ' + P.stationText(s),
      file: 'krudo-' + window.KrudoBoard.slug(nm) + '.png',
      text: t('Presyo ng gas sa ' + nm + ', ' + cityName(city) + ', ayon sa report ng drivers sa Krudo.', 'Gas prices at ' + nm + ', ' + cityName(city) + ', from drivers\' reports on Krudo.'),
      url: (C.site || location.origin) + '/krudo/?s=' + encodeURIComponent(s.id)
    });
  }
  function showImage(made, o) {
    var d = $('dlg-board'), img = $('pb-img');
    $('pb-h').textContent = o.title; img.removeAttribute('src'); img.alt = o.title; $('pb-err').textContent = '';
    $('pb-share').hidden = !window.KrudoBoard.canShareFiles();
    $('pb-fb').href = 'https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(o.url);
    shown = null; if (!d.open) d.showModal();
    made.then(function (c) { shown = { c: c, o: o }; img.src = c.toDataURL('image/png'); })
      .catch(function (e) { $('pb-err').textContent = e.message || t('Hindi magawa ang larawan.', "Can't make the picture."); });
  }
  $('pb-share').addEventListener('click', function () {
    if (!shown) return;
    window.KrudoBoard.share(shown.c, shown.o.file, shown.o.text, shown.o.url).catch(function (e) { if (e && e.name !== 'AbortError') $('pb-err').textContent = t('Hindi ma-share mula rito. I-download na lang ang larawan.', "Can't share from here. Download the picture instead."); });
  });
  $('pb-dl').addEventListener('click', function () { if (shown) window.KrudoBoard.download(shown.c, shown.o.file).then(function () { P.toast(t('Na-download ang larawan.', 'Picture downloaded.')); }); });
  $('pb-copy').addEventListener('click', function () {
    if (!shown) return;
    var u = shown.o.url;
    (navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { P.toast(t('Nakopya ang link.', 'Link copied.')); }, function () { window.prompt(t('Kopyahin ang link:', 'Copy the link:'), u); });
  });
  /* a shared link (presyo.dunong.org/krudo/?s=STATION) opens that station's board once the stations load */
  var linked = (/[?&]s=([A-Za-z0-9_-]{3,60})/.exec(location.search) || [])[1] || '';
  function openLinked() {
    if (!linked || !board) return;
    var id = linked; linked = '';
    if (findStation(id)) { openBoard(id); if (km) km.focus(id); }
  }

  /* ---------- start ---------- */
  if (linked && C.reportCities && C.reportCities.length && C.reportCities.indexOf(city) < 0) city = C.reportCities[0];
  fillFuels(); fillCities(); render();
  /* the Tagalog / English buttons: redraw everything the script wrote */
  document.addEventListener('presyo:lang', function () {
    fillFuels(); fillCities(); render();
    var open = document.querySelector('dialog[open]');
    if (!open || open.id !== 'dlg-report') fillReportFuels(chosen ? findStation(chosen) : null);
  });
  P.json('/data/doe/latest.json').then(function (d) { doe = d; fillCities(); render(); }).catch(function () { renderDoe(); });
  loadBoard();
  setInterval(function () { if (!document.hidden && !document.querySelector('dialog[open]')) loadBoard(); }, REFRESH);
})();
