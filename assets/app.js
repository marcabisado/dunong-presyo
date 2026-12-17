/* Krudo, the gas price app of Dunong Presyo (presyo.dunong.org/krudo/). Made by Dunong (https://dunong.org). */
(function () {
  var P = window.Py, C = window.PRESYO, $ = function (id) { return document.getElementById(id); };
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
  function showMap(items) {
    var box = $('kmap'); if (!km || !box) return;
    var was = box.hidden; box.hidden = !items;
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
    return sp && sp.length ? sp.map(function (s) { var x = Object.assign({ p: {} }, s); return { s: x, kind: 'none', doe: doeFor(x), est: doeEst(x) }; }) : null;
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
  function mapBtn(s) { return km && s.lat != null ? '<button class="btn sm soft" type="button" data-map="' + P.esc(s.id) + '">Sa mapa</button>' : ''; }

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
    el.textContent = n.length ? 'Tawag ng mga brand: ' + n.join(', ') + '.' : '';
  }
  function fillCities() {
    var keys = doe ? Object.keys(doe.cities) : ['paranaque'];
    if (keys.indexOf(city) < 0) city = keys.indexOf('paranaque') >= 0 ? 'paranaque' : keys[0];
    $('city').innerHTML = keys.map(function (k) {
      var n = doe ? doe.cities[k].name : 'Parañaque';
      return '<option value="' + k + '"' + (k === city ? ' selected' : '') + '>' + P.esc(n) + (reportCity(k) ? '' : ' (DOE range lang)') + '</option>';
    }).join('');
  }
  $('city').addEventListener('change', function () { city = this.value; P.pref('city', city); render(); loadBoard(); });
  function cityName(k) { return doe && doe.cities[k] ? doe.cities[k].name : (k === 'paranaque' ? 'Parañaque' : k); }

  /* ---------- DOE ---------- */
  function renderDoe() {
    $('doe-city').textContent = cityName(city);
    var tb = $('doe').tBodies[0];
    if (!doe) { tb.innerHTML = '<tr><td colspan="2">Hindi ma-load ang DOE data ngayon.</td></tr>'; return; }
    var row = doe.cities[city] && doe.cities[city].rows[fuel];
    $('doe-sum').textContent = 'DOE, presyo noong ' + (doe.checked || doe.label) + '. Saklaw ng ' + P.fuelName(fuel) + ' sa bawat brand.';
    if (!row || !Object.keys(row.brands).length) {
      tb.innerHTML = '<tr><td colspan="2">Walang nakuhang presyo ng ' + P.esc(P.fuelName(fuel)) + ' sa ' + P.esc(cityName(city)) + ' ngayong linggo.</td></tr>';
    } else {
      var bs = Object.keys(row.brands).sort(function (a, b) { return row.brands[a][0] - row.brands[b][0]; });
      tb.innerHTML = bs.map(function (b) { return '<tr><td>' + P.esc(b) + '</td><td class="n">' + P.range(row.brands[b]) + '</td></tr>'; }).join('') +
        (row.common ? '<tr class="common"><td>Common price</td><td class="n">' + P.peso(row.common) + '</td></tr>' : '') +
        (row.range ? '<tr><td>Overall range</td><td class="n">' + P.range(row.range) + '</td></tr>' : '');
    }
    var nk = (fuel === 'RON 97' || fuel === 'RON 100') && doe.ncr['RON 97/100'] ? 'RON 97/100' : fuel, n = doe.ncr[nk];
    $('ncr-sum').textContent = n ? 'Buong Metro Manila (' + (nk === 'RON 97/100' ? 'Gasolina 97 at 100' : P.fuelName(fuel)) + '): ' + P.range(n.range) + (n.common ? ', common price ' + P.peso(n.common) : '') + '.' : '';
    $('doe-src').innerHTML = 'Source: <a href="' + P.esc(doe.source) + '" target="_blank" rel="noopener">Department of Energy, NCR price monitoring, ' + P.esc(doe.label) + '</a>. <a href="/guides/paano-basahin-doe-price-monitoring/">Paano ito basahin ›</a>';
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
      list.innerHTML = ''; $('noreport').hidden = true; showMap(staticItems());
      sum.innerHTML = reports ? 'Wala pang listahan ng stations para sa ' + P.esc(cityName(city)) + '. Nagsisimula kami sa Parañaque; malapit na ang ibang lungsod. Nasa ibaba ang DOE range.' : 'Malapit na ang report ng drivers. Nasa ibaba ang DOE range.';
      return;
    }
    if (boardErr && (!board || boardCity !== city)) { list.innerHTML = ''; $('noreport').hidden = true; sum.textContent = boardErr + ' Nasa ibaba pa rin ang DOE range.'; showMap(staticItems()); return; }
    if (!board || boardCity !== city) { sum.textContent = 'Kinukuha ang reports…'; list.innerHTML = ''; showMap(staticItems()); return; }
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
      if (r.held) badges.push('<span class="badge held">Hinihintay ang kumpirmasyon</span>');
      else if (x.est) badges.push('<span class="badge est">Tantiya</span>');
      else if (x.old) badges.push('<span class="badge old">Luma na ang report</span>');
      else if (x.before) badges.push('<span class="badge old">Bago ang price change</span>');
      if (r.trusted) badges.push('<span class="badge trust">Reporter ng Dunong</span>');
      if (r.photo) badges.push('<a class="badge" href="' + P.esc(P.img(r.photo)) + '" target="_blank" rel="noopener">May larawan</a>');
      var d = doeFor(s);
      var who = r.confirms ? (r.confirms + 1) + ' phone ang nag-report' : '1 report';
      var estNote = r.est ? '<span>Na-report na ' + P.peso(r.reported) + ', ' + P.esc(P.signed(r.adj)) + ' ayon sa anunsiyo ng oil companies</span>' : '';
      return '<li class="' + (x.rankable && rank === 1 ? 'top' : '') + '">' +
        '<div><div class="nm">' + (x.rankable ? '<span class="rank">' + rank + '</span>' : '') + P.esc(s.name) + '</div><div class="st">' + P.esc([s.brand, s.street].filter(Boolean).join(' · ')) + '</div></div>' +
        '<div class="pr">' + (r.est ? '≈ ' : '') + P.peso(r.price) + '<small>' + P.esc(P.fuelLabel(s.brand, fuel)) + ' · ' + P.esc(P.ago(r.at)) + '</small></div>' +
        '<div class="meta">' + badges.join('') + estNote + '<span>' + who + (r.nick ? ', unang nag-report: ' + P.esc(r.nick) : '') + '</span>' + (d ? '<span>· DOE ' + P.esc(s.brand) + ': ' + P.range(d) + '</span>' : '') + '</div>' +
        '<div class="acts">' + (r.est ? '' : '<button class="btn sm" type="button" data-ok="' + r.id + '">Tama ito</button>') + '<button class="btn sm line" type="button" data-bad="' + r.id + '" data-st="' + P.esc(s.id) + '">Mali ang presyo</button><button class="btn sm soft" type="button" data-rep="' + P.esc(s.id) + '">I-report</button>' + mapBtn(s) + boardBtn(s) + '</div></li>';
    }).join('');
    renderLeader();
    showMap(rows.map(function (x) {
      return { s: x.s, r: x.r, kind: x.rankable ? (x.rank <= 3 ? 'top' : 'ok') : x.est ? 'est' : 'weak', rank: x.rank, old: x.old, doe: doeFor(x.s), est: doeEst(x.s) };
    }).concat(none.map(function (s) { return { s: s, kind: 'none', doe: doeFor(s), est: doeEst(s) }; })));
    var fresh = rows.filter(function (x) { return x.rankable; }).length, ests = rows.filter(function (x) { return x.est; }).length;
    sum.textContent = (rows.length ? (fresh ? fresh + ' station ang may bagong report ng ' + P.fuelName(fuel) + ' ngayong linggo. Pinakamura ang nasa itaas.' : 'Wala pang bagong report ngayong linggo. Makakatulong ka: i-report ang presyo na nakita mo.')
      : 'Wala pang report ng ' + P.fuelName(fuel) + ' sa ' + cityName(city) + '. Ikaw na ang mauna!') + weekLine(change, ests);
    $('noreport').hidden = !none.length;
    $('noreport-sum').textContent = none.length + ' station na wala pang report ng ' + P.fuelName(fuel);
    list2.innerHTML = none.map(function (s) {
      var e = doeEst(s);
      var pr = !e ? 'Wala pang report' : e.adj ? '≈ ' + P.range([e.lo, e.hi]) + '<small>Tantiya: DOE ' + P.esc(e.label) + ', ' + P.esc(P.signed(e.adj)) + ' mula noon</small>' : 'DOE ' + P.range(e.raw) + '<small>' + P.esc(e.label) + '</small>';
      return '<li class="none"><div><div class="nm">' + P.esc(s.name) + '</div><div class="st">' + P.esc([s.brand, s.street].filter(Boolean).join(' · ')) + '</div></div><div class="pr">' + pr + '</div><div class="acts"><button class="btn sm soft" type="button" data-rep="' + P.esc(s.id) + '">I-report</button>' + mapBtn(s) + '</div></li>';
    }).join('');
  }
  /* the week's announced change for this fuel, from the report server (entered by the moderator each Monday or Tuesday) */
  var GROUP = { 'RON 100': 'gasoline', 'RON 97': 'gasoline', 'RON 95': 'gasoline', 'RON 91': 'gasoline', 'Diesel': 'diesel', 'Diesel Plus': 'diesel', 'Kerosene': 'kerosene' };
  function weekLine(change, ests) {
    var a = board && board.adjust && board.adjust[0];
    if (!a || a.eff < change) return '';
    var v = a[GROUP[fuel]];
    if (v == null) return '';
    return ' Ngayong linggo, ' + (v === 0 ? 'walang galaw ang presyo ng ' + P.fuelName(fuel) : P.signed(v) + ' kada litro ang ' + P.fuelName(fuel)) + ' ayon sa anunsiyo ng oil companies' +
      (ests ? ', kaya tantiya ang presyo ng ' + ests + ' station na na-report bago nito hanggang may bagong report.' : '.');
  }
  function render() { fuelNames(); renderDoe(); renderBoard(); }

  function loadBoard() {
    if (!reportCity(city)) return;
    var c = city;
    P.call('/api/board?city=' + encodeURIComponent(c)).then(function (j) { if (c !== city) return; board = j; boardCity = c; boardErr = ''; addAreas(); photoField(j.photos !== false); renderBoard(); openLinked(); })
      .catch(function (e) { if (c !== city) return; boardErr = 'Hindi ma-load ang reports ngayon (' + e.message + ').'; renderBoard(); });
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

  var tsR = P.turnstile($('rp-ts')), tsA = P.turnstile($('ad-ts')), tsF = P.turnstile($('fl-ts')), chosen = null, near = null, photo = null;
  /* the fuel list follows the chosen station: its brand's own names first, then the other grades */
  function fillReportFuels(s, want) {
    var sel = $('rp-fuel'), mine = s ? P.stationFuels(s, false) : [], have = {};
    mine.forEach(function (f) { have[f.grade] = 1; });
    var opt = function (g, label) { return '<option value="' + P.esc(g) + '">' + P.esc(label) + '</option>'; };
    var rest = P.FUELS.filter(function (f) { return !have[f[0]]; });
    sel.innerHTML = s ? '<optgroup label="' + P.esc(s.brand && s.brand !== 'Independent' ? 'Gas ng ' + s.brand : 'Gas sa station na ito') + '">' +
      mine.map(function (f) { return opt(f.grade, f.product ? f.name + ' (' + f.plain + ')' : f.name); }).join('') + '</optgroup>' +
      (rest.length ? '<optgroup label="Iba pa (kung wala sa listahan)">' + rest.map(function (f) { return opt(f[0], f[1]); }).join('') + '</optgroup>' : '')
      : P.FUELS.map(function (f) { return opt(f[0], f[1]); }).join('');
    sel.value = want; if (sel.value !== want) sel.selectedIndex = 0;
  }
  fillReportFuels(null, fuel);
  $('rp-nick').value = P.pref('nick') || '';

  function stationList() {
    var q = $('rp-q').value.trim().toLowerCase(), all = board ? board.stations.slice() : [];
    if (near) all.forEach(function (s) { s._km = s.lat != null ? P.km(near[0], near[1], s.lat, s.lng) : 1e9; });
    var hits = all.filter(function (s) { return !q || (s.name + ' ' + s.brand + ' ' + (s.street || '')).toLowerCase().indexOf(q) >= 0; });
    if (near) hits.sort(function (a, b) { return a._km - b._km; });
    $('rp-list').innerHTML = hits.slice(0, 30).map(function (s) {
      return '<button type="button" role="option" data-pick="' + P.esc(s.id) + '" aria-selected="' + (chosen === s.id) + '">' + P.esc(s.name) + '<small>' + P.esc([s.brand, s.street, near && s._km < 1e8 ? s._km.toFixed(1) + ' km' : ''].filter(Boolean).join(' · ')) + '</small></button>';
    }).join('') || '<p class="empty" style="padding:10px 12px">Walang tugma. <a href="#" id="rp-add">Idagdag ang station ›</a></p>';
  }
  function pick(id) {
    chosen = id; var s = findStation(id);
    fillReportFuels(s, $('rp-fuel').value || fuel);
    $('rp-chosen').hidden = !s; $('rp-chosen').textContent = s ? 'Napili: ' + s.name + (s.street ? ', ' + s.street : '') : '';
    $('rp-list').hidden = !!s; $('rp-q').value = '';
  }
  $('rp-list').addEventListener('click', function (e) {
    var b = e.target.closest('[data-pick]'); if (b) { pick(b.getAttribute('data-pick')); $('rp-price').focus(); return; }
    if (e.target.id === 'rp-add') { e.preventDefault(); $('dlg-report').close(); openAdd(); }
  });
  $('rp-q').addEventListener('input', function () { $('rp-list').hidden = false; stationList(); });
  $('rp-chosen').addEventListener('click', function () { $('rp-list').hidden = false; stationList(); });
  $('rp-near').addEventListener('click', function () {
    if (!navigator.geolocation) { P.toast('Walang location sa browser na ito.'); return; }
    $('rp-near').disabled = true;
    navigator.geolocation.getCurrentPosition(function (p) { near = [p.coords.latitude, p.coords.longitude]; $('rp-near').disabled = false; $('rp-list').hidden = false; stationList(); },
      function () { $('rp-near').disabled = false; P.toast('Hindi makuha ang lokasyon. Hanapin na lang ang pangalan.'); }, { timeout: 10000, maximumAge: 120000 });
  });
  $('rp-photo').addEventListener('change', function () {
    var f = this.files[0]; photo = null; $('rp-prev').style.display = 'none';
    if (!f) return;
    P.shrink(f, 1280, 0.8).then(function (b) { photo = b; $('rp-prev').src = URL.createObjectURL(b); $('rp-prev').style.display = 'block'; })
      .catch(function (e) { P.toast(e.message); });
  });
  function openReport(stationId) {
    if (!board) { P.toast('Hinihintay pa ang listahan ng stations.'); return; }
    $('rp-err').textContent = ''; $('rp-price').value = ''; $('rp-photo').value = ''; photo = null; $('rp-prev').style.display = 'none';
    fillReportFuels(null, fuel); chosen = null; $('rp-chosen').hidden = true; $('rp-list').hidden = false;
    if (stationId) pick(stationId); else stationList();
    $('dlg-report').showModal();
  }
  $('btn-report').addEventListener('click', function () { openReport(''); });
  $('rp-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var err = $('rp-err'), price = parseFloat(String($('rp-price').value).replace(',', '.').replace(/[^\d.]/g, ''));
    if (!chosen) { err.textContent = 'Piliin muna ang station.'; return; }
    if (!(price >= 30 && price <= 200)) { err.textContent = 'Ilagay ang presyo kada litro, hal. 68.60.'; return; }
    var nick = $('rp-nick').value.trim(); P.pref('nick', nick);
    var f = $('rp-fuel').value, btn = $('rp-go'); btn.disabled = true; err.textContent = '';
    tsR.token().then(function (token) {
      return P.call('/api/reports', { body: { station: chosen, fuel: f, price: price, nick: nick, code: code, token: token } });
    }).then(function (j) {
      var up = photo && !j.confirmed ? P.call('/api/reports/' + j.id + '/photo', { method: 'PUT', body: photo }).catch(function (e) { P.toast('Na-send ang report, pero hindi ang larawan: ' + e.message, 5000); }) : Promise.resolve();
      return up.then(function () {
        $('dlg-report').close();
        P.toast(j.confirmed ? 'Salamat! Kinumpirma mo ang parehong presyo na na-report na.' : j.status === 'held' ? 'Salamat! Malayo ito sa DOE range, kaya lalabas ito bilang "Hinihintay ang kumpirmasyon" hanggang may ibang magkumpirma o may larawan.' : 'Salamat! Nasa listahan na ang report mo.', 5000);
        if (f !== fuel) { fuel = f; P.pref('fuel', fuel); fillFuels(); renderDoe(); }
        loadBoard();
      });
    }).catch(function (e) { err.textContent = e.message; }).then(function () { btn.disabled = false; tsR.reset(); });
  });

  function confirmReport(btn) {
    btn.disabled = true;
    tsF.token().then(function (token) { return P.call('/api/reports/' + btn.getAttribute('data-ok') + '/confirm', { body: { token: token } }); })
      .then(function () { P.toast('Salamat sa pagkumpirma!'); loadBoard(); })
      .catch(function (e) { P.toast(e.message, 4500); btn.disabled = false; }).then(function () { tsF.reset(); });
  }
  var flagId = null, flagSt = null;
  function openFlag(id, st) {
    flagId = id; flagSt = st; var s = findStation(st), r = s && s.p[fuel];
    $('fl-what').textContent = s ? s.name + ': ' + P.fuelLabel(s.brand, fuel) + ' ' + (r ? P.peso(r.price) : '') : '';
    $('fl-reason').value = ''; $('fl-err').textContent = ''; $('dlg-flag').showModal();
  }
  $('fl-report').addEventListener('click', function () { $('dlg-flag').close(); openReport(flagSt); });
  $('fl-form').addEventListener('submit', function (e) {
    e.preventDefault();
    tsF.token().then(function (token) { return P.call('/api/reports/' + flagId + '/flag', { body: { reason: $('fl-reason').value.trim(), token: token } }); })
      .then(function () { $('dlg-flag').close(); P.toast('Salamat. Titingnan ito.'); loadBoard(); })
      .catch(function (e2) { $('fl-err').textContent = e2.message; }).then(function () { tsF.reset(); });
  });

  function openAdd() { $('ad-err').textContent = ''; $('dlg-add').showModal(); }
  $('btn-add').addEventListener('click', openAdd);
  $('ad-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var name = $('ad-name').value.trim(), street = $('ad-street').value.trim();
    if (name.length < 3 || street.length < 3) { $('ad-err').textContent = 'Ilagay ang pangalan at kalye ng station.'; return; }
    tsA.token().then(function (token) {
      return P.call('/api/stations/suggest', { body: { city: city, name: name, brand: $('ad-brand').value, street: street, note: $('ad-note').value.trim(), token: token } });
    }).then(function () { $('dlg-add').close(); $('ad-form').reset(); P.toast('Salamat! Lalabas ito kapag natingnan na ng moderator.', 4500); })
      .catch(function (e2) { $('ad-err').textContent = e2.message; }).then(function () { tsA.reset(); });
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
    board.stations.forEach(function (s) { var r = s.p[fuel]; if (fresh(r, now)) all.push({ s: s, r: r, label: lbLabel(s) }); });
    all.sort(function (a, b) { return a.r.price - b.r.price || b.r.at - a.r.at; });
    /* barangays: from the station list; shown once the list has them */
    var areas = {};
    board.stations.forEach(function (s) { if (s.area) areas[s.area] = (areas[s.area] || 0) + 1; });
    var names = Object.keys(areas).sort(function (a, b) { return a.localeCompare(b); });
    if (names.indexOf(lbArea) < 0) lbArea = '';
    var sel = $('lb-area');
    sel.parentNode.hidden = !names.length;
    sel.innerHTML = '<option value="">Buong ' + P.esc(cityName(city)) + '</option>' + names.map(function (a) { return '<option value="' + P.esc(a) + '"' + (a === lbArea ? ' selected' : '') + '>' + P.esc(a) + '</option>'; }).join('');
    lbRows = all.filter(function (x) { return !lbArea || x.s.area === lbArea; });
    var place = lbArea ? lbArea + ', ' + cityName(city) : cityName(city);
    $('h-lb-place').textContent = place;
    $('lb-sum').textContent = lbRows.length ? 'Pinakamurang ' + P.fuelName(fuel) + ' sa ' + place + ', mula sa ' + lbRows.length + ' station na may report ngayong linggo.'
      : 'Wala pang bagong report ng ' + P.fuelName(fuel) + ' sa ' + place + ' ngayong linggo. I-report ang presyo na nakita mo para lumabas dito.';
    $('lb').innerHTML = lbRows.slice(0, 10).map(function (x, i) {
      var s = x.s, r = x.r;
      return '<li' + (i === 0 ? ' class="top"' : '') + '><span class="lb-n">' + (i + 1) + '</span><div class="lb-w"><b>' + P.esc(x.label) + '</b><span>' + P.esc([s.name !== s.brand ? s.name : '', s.street, lbArea ? '' : s.area].filter(Boolean).join(' · ')) + '</span>' +
        '<span class="lb-t"><i class="' + freshClass(r, now) + '"></i>' + P.esc(P.ago(r.at)) + (r.confirms ? ', ' + (r.confirms + 1) + ' phone ang nag-report' : '') + '</span></div>' +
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
      return '<tr><td>' + P.esc(a) + '</td><td>' + P.esc(x.label) + '<br><small>' + P.esc([x.s.name !== x.s.brand ? x.s.name : '', x.s.street].filter(Boolean).join(' · ')) + '</small></td><td class="n">' + P.peso(x.r.price) + '<br><small>' + P.esc(P.ago(x.r.at)) + '</small></td></tr>';
    }).join('');
  }
  $('lb-area').addEventListener('change', function () { lbArea = this.value; renderLeader(); });
  $('lb-share').addEventListener('click', function () {
    var place = lbArea ? lbArea + ', ' + cityName(city) : cityName(city);
    showImage(window.KrudoBoard.leaderboard(lbRows, 'Pinakamurang ' + P.fuelName(fuel), place), {
      title: 'Leaderboard: ' + P.fuelName(fuel) + ' sa ' + place,
      file: 'krudo-pinakamura-' + window.KrudoBoard.slug(P.fuelName(fuel) + ' ' + place) + '.png',
      text: 'Pinakamurang ' + P.fuelName(fuel) + ' sa ' + place + ' ngayong linggo, ayon sa report ng drivers sa Krudo.',
      url: (C.site || location.origin) + '/krudo/'
    });
  });

  /* ---------- price board picture of one station ---------- */
  var shown = null;
  function openBoard(id) {
    var s = findStation(id);
    if (!s) { s = (spots[city] || []).filter(function (x) { return x.id === id; })[0]; if (s) s = Object.assign({ p: {} }, s); }
    if (!s || !window.KrudoBoard) { P.toast('Hindi makita ang station.'); return; }
    var nm = [s.brand !== 'Independent' ? s.brand : '', s.name !== s.brand ? s.name : '', s.street].filter(Boolean).join(' ');
    showImage(window.KrudoBoard.station(s, cityName(city)), {
      title: 'Price board: ' + (s.name || s.brand),
      file: 'krudo-' + window.KrudoBoard.slug(nm) + '.png',
      text: 'Presyo ng gas sa ' + nm + ', ' + cityName(city) + ', ayon sa report ng drivers sa Krudo.',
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
      .catch(function (e) { $('pb-err').textContent = e.message || 'Hindi magawa ang larawan.'; });
  }
  $('pb-share').addEventListener('click', function () {
    if (!shown) return;
    window.KrudoBoard.share(shown.c, shown.o.file, shown.o.text, shown.o.url).catch(function (e) { if (e && e.name !== 'AbortError') $('pb-err').textContent = 'Hindi ma-share mula rito. I-download na lang ang larawan.'; });
  });
  $('pb-dl').addEventListener('click', function () { if (shown) window.KrudoBoard.download(shown.c, shown.o.file).then(function () { P.toast('Na-download ang larawan.'); }); });
  $('pb-copy').addEventListener('click', function () {
    if (!shown) return;
    var u = shown.o.url;
    (navigator.clipboard && navigator.clipboard.writeText ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { P.toast('Nakopya ang link.'); }, function () { window.prompt('Kopyahin ang link:', u); });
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
  P.json('/data/doe/latest.json').then(function (d) { doe = d; fillCities(); render(); }).catch(function () { renderDoe(); });
  loadBoard();
  setInterval(function () { if (!document.hidden && !document.querySelector('dialog[open]')) loadBoard(); }, REFRESH);
})();
