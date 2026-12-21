/* Commute Mo as a phone app: offline saving, the install button and the store links. Made by Dunong (https://dunong.org).
   The offline work is done by /commute/sw.js; this file registers it and shows its state in the #c-app bar. */
(function () {
  var P = window.Py || { t: function (a) { return a; } };
  var t = function (tl, en) { return P.t(tl, en); };
  // Filled in once Commute Mo is on the stores. Empty = no store link is shown.
  var STORE = { play: '', ios: '' };
  var box = document.getElementById('c-app');
  if (!box) return;
  var ua = navigator.userAgent || '';
  var isIOS = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/.test(ua);
  var standalone = document.documentElement.classList.contains('cm-am') || !!window.Capacitor || (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true || /^android-app:/.test(document.referrer);
  var hideKey = 'cm.installHide', hidden = false;
  try { hidden = Date.now() - Number(localStorage.getItem(hideKey) || 0) < 14 * 864e5; } catch (e) {}
  var prompt = null, ready = false, shownOk = false;

  function el(html) { var d = document.createElement('div'); d.innerHTML = html; return d.firstElementChild; }

  function draw() {
    var parts = [];
    if (!navigator.onLine) {
      parts.push('<p class="cm-app-off" role="status">📴 ' + (ready
        ? t('Offline ka. Puwede pa ring magplano ng biyahe; ang mapa ay lalabas lang sa mga lugar na natingnan mo na.', 'You are offline. You can still plan trips; the map only shows places you have viewed before.')
        : t('Offline ka. Kailangan munang mabuksan ang Commute Mo nang may internet para gumana offline.', 'You are offline. Commute Mo has to be opened once with internet before it works offline.')) + '</p>');
    }
    if (!standalone && !hidden) {
      var store = isAndroid && STORE.play ? STORE.play : isIOS && STORE.ios ? STORE.ios : '';
      var btn = '';
      if (store) btn = '<a class="btn sm" href="' + store + '" target="_blank" rel="noopener">' + (isIOS ? t('Kunin sa App Store', 'Get it on the App Store') : t('Kunin sa Google Play', 'Get it on Google Play')) + '</a>';
      else if (prompt) btn = '<button type="button" class="btn sm" data-cm-install>' + t('I-install', 'Install') + '</button>';
      var how = '';
      if (!btn && isIOS) how = t('Sa Safari, pindutin ang <b>Share</b> (kahon na may pataas na arrow), tapos <b>Add to Home Screen</b>.', 'In Safari, tap <b>Share</b> (the box with an up arrow), then <b>Add to Home Screen</b>.');
      if (btn || how) {
        parts.push('<div class="cm-app-inst"><img src="/assets/commute-icon-192.png" alt="" width="44" height="44"><div><b>' + t('Gawing app sa phone mo', 'Get it as a phone app') + '</b><span>' +
          (how || t('May sariling icon sa home screen, at gumagana kahit walang signal.', 'Its own home screen icon, and it works with no signal.')) + '</span></div>' + btn +
          '<button type="button" class="cm-app-x" data-cm-hide aria-label="' + t('Isara', 'Close') + '">×</button></div>');
      }
    }
    if (ready && navigator.onLine && standalone && !shownOk) parts.push('<p class="cm-app-ok">✅ ' + t('Handa nang gamitin offline.', 'Ready to use offline.') + '</p>');
    box.innerHTML = parts.join('');
    if (ready && navigator.onLine && standalone && !shownOk) { shownOk = true; setTimeout(draw, 5000); }
    box.hidden = !parts.length;
  }

  box.addEventListener('click', function (e) {
    if (e.target.closest('[data-cm-install]') && prompt) {
      prompt.prompt();
      prompt.userChoice.then(function () { prompt = null; draw(); });
    } else if (e.target.closest('[data-cm-hide]')) {
      hidden = true; try { localStorage.setItem(hideKey, String(Date.now())); } catch (err) {}
      draw();
    }
  });
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); prompt = e; draw(); });
  window.addEventListener('appinstalled', function () { prompt = null; hidden = true; draw(); });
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

/* App mode (html.cm-am, set in the page head when Commute Mo runs as an installed app): the planner first,
   results right under it, options folded away, and short links in place of the website's reading sections. */
(function () {
  var d = document.documentElement;
  if (!d.classList.contains('cm-am')) return;
  var P = window.Py || { t: function (a) { return a; } }, t = function (tl, en) { return P.t(tl, en); };
  var main = document.querySelector('main.wrap'); if (!main) return;
  var tag = function (sel, k) { var e = document.querySelector(sel); var s = e && e.closest('section'); if (s) s.classList.add('cm-amk', k); return s; };
  tag('#c-form', 'cm-amk-form'); var out = tag('#c-out', 'cm-amk-out'); tag('#c-status', 'cm-amk-st');
  // options (passenger, time, traffic, priority, avoid) folded into one line
  var opts = document.querySelector('.cm-opts');
  if (opts) {
    var det = document.createElement('details'); det.className = 'cm-optd';
    var sum = document.createElement('summary'); det.appendChild(sum);
    opts.parentNode.insertBefore(det, opts); det.appendChild(opts);
    var avoid = document.querySelector('.cm-avoid'); if (avoid) det.appendChild(avoid);
    var label = function () {
      var bits = [];
      opts.querySelectorAll('select').forEach(function (s) { if (s.selectedIndex > 0) bits.push(s.options[s.selectedIndex].text); });
      var av = det.querySelectorAll('input[type=checkbox]:checked').length;
      if (av) bits.push(t('iwas ', 'avoid ') + av);
      sum.textContent = t('Mga opsyon', 'Options') + (bits.length ? ': ' + bits.join(' · ') : t(' (pasahero, oras, iwasan)', ' (passenger, time, avoid)'));
    };
    det.addEventListener('change', label); document.addEventListener('presyo:lang', label); label();
  }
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
