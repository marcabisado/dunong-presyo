/* Commute Mo as a phone app: offline saving, the install button and the store links. Made by Dunong (https://dunong.org).
   The offline work is done by /commute/sw.js; this file registers it and shows its state in the #c-app bar. */
(function () {
  var P = window.Py || { t: function (a) { return a; } };
  var t = function (tl, en) { return P.t(tl, en); };
  // Filled in once Commute Mo is on the stores. Empty = no store link is shown.
  var STORE = { play: '', ios: '' };
  var box = document.getElementById('c-app');
  if (!box) return;
  // Opened as the app: from the home screen, or the store app. A link tapped in Facebook, Gmail or the Google app also has an
  // android-app: referrer, so only Commute Mo's own app name counts.
  var standalone = document.documentElement.classList.contains('cm-am') || !!window.Capacitor || (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true || /^android-app:\/\/org\.dunong\.commutemo/.test(document.referrer);
  var ready = false, shownOk = false;
  var msg = document.createElement('div'), inst = document.createElement('div');
  box.appendChild(msg); box.appendChild(inst);

  // the install invite: the card all Dunong apps share (assets/install-card.js)
  var card = window.DunongInstall && !standalone ? DunongInstall({
    box: inst, app: 'Commute Mo', icon: '/assets/commute-icon-192.png', key: 'commute', store: STORE,
    lang: function () { return t('tl', 'en'); },
    why: { tl: 'May sariling icon, at gumagana kahit walang signal.', en: 'Its own icon, and it works with no signal.' }
  }) : null;

  function draw() {
    var parts = [];
    if (!navigator.onLine) {
      parts.push('<p class="cm-app-off" role="status">📴 ' + (ready
        ? t('Offline ka. Puwede pa ring magplano ng biyahe; ang mapa ay lalabas lang sa mga lugar na natingnan mo na.', 'You are offline. You can still plan trips; the map only shows places you have viewed before.')
        : t('Offline ka. Kailangan munang mabuksan ang Commute Mo nang may internet para gumana offline.', 'You are offline. Commute Mo has to be opened once with internet before it works offline.')) + '</p>');
    }
    var ok = ready && navigator.onLine && standalone && !shownOk;
    if (ok) parts.push('<p class="cm-app-ok">✅ ' + t('Handa nang gamitin offline.', 'Ready to use offline.') + '</p>');
    msg.innerHTML = parts.join('');
    if (ok) { shownOk = true; setTimeout(draw, 5000); }
    if (card) card.draw();
    box.hidden = false;
  }

  window.addEventListener('online', draw);
  window.addEventListener('offline', draw);
  document.addEventListener('presyo:lang', draw);

  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.addEventListener('message', function (e) { if (e.data && e.data.type === 'cm-ready') { ready = true; draw(); } });
    navigator.serviceWorker.register('/commute/sw.js', { scope: '/commute/' }).then(function (reg) {
      if (reg.active && navigator.serviceWorker.controller) ready = true;
      draw();
    }).catch(function () {});
  }
  draw();
})();

/* Options (passenger, time, traffic, priority, avoid) sit folded in one line; its label says what is set. */
(function () {
  var det = document.querySelector('.cm-optd'), sum = document.getElementById('c-optsum');
  if (!det || !sum) return;
  var P = window.Py || { t: function (a) { return a; } }, t = function (tl, en) { return P.t(tl, en); };
  var label = function () {
    var bits = [];
    det.querySelectorAll('.cm-opts select').forEach(function (s) { if (s.selectedIndex > 0) bits.push(s.options[s.selectedIndex].text); });
    var av = det.querySelectorAll('input[type=checkbox]:checked').length;
    if (av) bits.push(t('iwas ', 'avoid ') + av);
    sum.textContent = t('Mga opsyon', 'Options') + (bits.length ? ': ' + bits.join(' · ') : t(' (pasahero, oras, iwasan)', ' (passenger, time, avoid)'));
  };
  det.addEventListener('change', label); document.addEventListener('presyo:lang', label); window.addEventListener('load', label); label();
})();

/* App mode (html.cm-am, set in the page head when Commute Mo runs as an installed app): the planner first,
   results right under it, options folded away, and short links in place of the website's reading sections. */
(function () {
  var d = document.documentElement;
  if (!d.classList.contains('cm-am')) return;
  var P = window.Py || { t: function (a) { return a; } }, t = function (tl, en) { return P.t(tl, en); };
  var main = document.querySelector('main.wrap'); if (!main) return;
  var tag = function (sel, k) { var e = document.querySelector(sel); var s = e && e.closest('section'); if (s) s.classList.add('cm-amk', k); return s; };
  tag('#c-form', 'cm-amk-form'); var out = tag('#c-out', 'cm-amk-out'); tag('#c-status', 'cm-amk-st');
  // links to what the hidden sections held
  var links = document.createElement('nav'); links.className = 'cm-amlinks';
  var en = /^\/en\//.test(location.pathname) ? '/en' : '';
  var draw = function () {
    links.innerHTML = '<a href="' + en + '/commute/pamasahe/">' + t('Pamasahe at pinagkunan', 'Fares and sources') + '</a>' +
      '<a href="' + en + '/commute/ruta/">' + t('Mga sikat na ruta', 'Popular routes') + '</a>' +
      '<a href="/pangako/#commute">' + t('Privacy', 'Privacy') + '</a>';
  };
  draw(); document.addEventListener('presyo:lang', draw); main.appendChild(links);
  // after "Find a route", bring the results into view
  var want = false;
  var form = document.getElementById('c-form');
  if (form) form.addEventListener('submit', function () { want = true; });
  var go = document.getElementById('c-go'); if (go) go.addEventListener('click', function () { want = true; });
  if (out && window.MutationObserver) new MutationObserver(function () {
    if (!want || !document.querySelector('#c-out .cm-trip')) return;
    want = false;
    setTimeout(function () { out.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 60);
  }).observe(document.getElementById('c-out'), { childList: true, subtree: true });
})();
