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
  var standalone = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true || /^android-app:/.test(document.referrer);
  var hideKey = 'cm.installHide', hidden = false;
  try { hidden = Date.now() - Number(localStorage.getItem(hideKey) || 0) < 14 * 864e5; } catch (e) {}
  var prompt = null, ready = false;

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
    if (ready && navigator.onLine && standalone) parts.push('<p class="cm-app-ok">✅ ' + t('Handa nang gamitin offline.', 'Ready to use offline.') + '</p>');
    box.innerHTML = parts.join('');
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
