/* Dunong Presyo — shared helpers. Made by Dunong (https://dunong.org). */
(function () {
  var C = window.PRESYO || {};
  var P = window.Py = {};
  P.api = (C.api || '').replace(/\/$/, '');
  P.reportCities = C.reportCities || [];

  P.esc = function (v) { return String(v == null ? '' : v).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  P.peso = function (n) { return n == null || n === '' || isNaN(n) ? '' : '₱' + Number(n).toFixed(2); };
  P.range = function (r) { if (!r) return '–'; return r[0] === r[1] ? P.peso(r[0]) : P.peso(r[0]) + ' – ' + P.peso(r[1]); };
  P.img = function (key) { return key ? P.api + '/img/' + key : ''; };

  /* ---- language: Tagalog (default) or English, remembered on this browser as presyo.lang ----
     Page text: an element with data-en="..." shows that English text (it may hold simple markup);
     data-en-ph / data-en-al / data-en-title give the English placeholder, aria-label and title;
     data-ab="tl" / data-ab="en" blocks show only in their language (hidden by CSS from html[data-l]).
     Script text: P.t('Tagalog', 'English'). Changing the language fires the 'presyo:lang' event. */
  /* with no saved choice, an English page (html lang="en", e.g. /en/commute/) starts in English */
  P.lang = (function () { try { var v = localStorage.getItem('presyo.lang'); if (v === 'en' || v === 'tl') return v; } catch (e) {} return document.documentElement.lang === 'en' ? 'en' : 'tl'; })();
  P.t = function (tl, en) { return P.lang === 'en' ? en : tl; };
  var ATTRS = [['data-en-ph', 'placeholder'], ['data-en-al', 'aria-label'], ['data-en-title', 'title']];
  P.applyLang = function (root) {
    var en = P.lang === 'en', d = document.documentElement;
    d.setAttribute('data-l', P.lang); d.lang = en ? 'en' : 'fil';
    root = root || document;
    root.querySelectorAll('[data-en]').forEach(function (el) {
      if (!el.hasAttribute('data-tl')) el.setAttribute('data-tl', el.tagName === 'TITLE' ? el.textContent : el.innerHTML);
      var v = el.getAttribute(en ? 'data-en' : 'data-tl');
      if (el.tagName === 'TITLE') document.title = v; else el.innerHTML = v;
    });
    ATTRS.forEach(function (a) {
      root.querySelectorAll('[' + a[0] + ']').forEach(function (el) {
        var keep = 'data-tl-' + a[1];
        if (!el.hasAttribute(keep)) el.setAttribute(keep, el.getAttribute(a[1]) || '');
        el.setAttribute(a[1], el.getAttribute(en ? a[0] : keep));
      });
    });
    document.querySelectorAll('.lgb[data-l]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-l') === P.lang)); });
  };
  P.setLang = function (l) {
    if (l !== 'en' && l !== 'tl') return;
    P.lang = l; try { localStorage.setItem('presyo.lang', l); } catch (e) {}
    P.applyLang();
    document.dispatchEvent(new CustomEvent('presyo:lang', { detail: l }));
  };
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.lgb[data-l]'); if (b) P.setLang(b.getAttribute('data-l'));
  });
  /* messages from the report server are written in Tagalog; these are the ones a visitor can see */
  var SERVER_EN = [
    [/^Hindi na makapag-report mula sa phone na ito\.$/, 'Reports from this phone are no longer accepted.'],
    [/^Marami nang report mula sa internet connection na ito ngayong araw\. Bukas ulit\.$/, 'Many reports have come from this internet connection today. Please try again tomorrow.'],
    [/^Hanggang (\d+) report lang bawat phone kada araw\. Salamat sa tulong!$/, 'Each phone can send up to $1 reports a day. Thanks for helping!'],
    [/^Walang laman ang report\.$/, 'The report is empty.'],
    [/^Tantiya lang ang presyong ito dahil nagbago ang presyo ngayong linggo\. Pakireport na lang ang presyong nakita mo\.$/, 'This price is only an estimate because prices changed this week. Please report the price you saw instead.'],
    [/^Hindi makita ang station\.$/, "We can't find that station."],
    [/^Hindi pumasa ang bot check\. Subukan ulit\.$/, "The bot check didn't pass. Please try again."],
    [/^Naka-report ka na sa station na ito para sa (.+) sa nakaraang 3 oras\. Salamat!$/, 'You already reported $1 at this station in the last 3 hours. Thanks!'],
    [/^Hindi makita ang report\.$/, "We can't find that report."],
    [/^Ikaw ang nag-report nito, kaya ibang phone ang kailangang kumumpirma\.$/, 'You sent this report, so another phone has to confirm it.'],
    [/^Nakapag-report o kumpirma ka na rito sa nakaraang 3 oras\. Salamat!$/, 'You already reported or confirmed here in the last 3 hours. Thanks!'],
    [/^Hindi pa bukas ang pag-upload ng larawan\.$/, 'Photo uploads are not open yet.'],
    [/^Ang nag-report lang ang puwedeng maglagay ng larawan\.$/, 'Only the person who sent the report can add a photo.'],
    [/^Lumampas na ang 30 minuto para sa larawan\.$/, 'The 30 minutes for adding a photo have passed.'],
    [/^May larawan na ang report na ito\.$/, 'This report already has a photo.'],
    [/^Masyadong malaki ang larawan\.$/, 'The photo is too big.'],
    [/^Ilagay ang pangalan at kalye ng station\.$/, "Enter the station's name and street."],
    [/^Wala na ang report\.$/, 'The report is no longer there.'],
    [/^Wala ang station\.$/, 'The station is not there.'],
    [/^Pumili kung ano ang mali\.$/, "Choose what's wrong."],
    [/^Isulat kung ano ang mali o kulang \(kahit isang pangungusap\)\.$/, "Write what's wrong or missing (one sentence is enough)."],
    [/^Masyadong maraming link sa report\.$/, 'Too many links in the report.'],
    [/^Masyadong mabilis\. Subukan ulit\.$/, 'That was too fast. Try again.'],
    [/^Hindi na makapag-report mula sa phone na ito\.$/, "Reports from this phone aren't accepted any more."]
  ];
  function serverMsg(m) {
    if (P.lang !== 'en' || !m) return m;
    for (var i = 0; i < SERVER_EN.length; i++) if (SERVER_EN[i][0].test(m)) return m.replace(SERVER_EN[i][0], SERVER_EN[i][1]);
    return m;
  }

  /* ---- calls ---- */
  P.call = function (path, opt) {
    opt = opt || {};
    var h = { 'Accept': 'application/json' };
    if (opt.body && !(opt.body instanceof Blob)) { h['Content-Type'] = 'application/json'; opt.body = JSON.stringify(opt.body); }
    if (opt.body instanceof Blob) h['Content-Type'] = opt.body.type || 'image/jpeg';
    if (opt.key) h['Authorization'] = 'Bearer ' + opt.key;
    else if (opt.body) h['X-Device'] = P.device();
    return fetch(P.api + path, { method: opt.method || (opt.body ? 'POST' : 'GET'), headers: h, body: opt.body }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(serverMsg(j.error) || ('Error ' + r.status)); e.status = r.status; e.retry = !!j.retry; e.bot = j.bot || ''; throw e; } return j; });
    }).catch(function (e) { if (e instanceof TypeError) throw new Error(P.t('Walang koneksyon sa server. Tingnan ang internet at subukan ulit.', "Can't reach the server. Check your internet and try again.")); throw e; });
  };
  P.json = function (url) { return fetch(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }); };

  /* ---- time ---- */
  var MON_TL = ['Ene', 'Peb', 'Mar', 'Abr', 'May', 'Hun', 'Hul', 'Ago', 'Set', 'Okt', 'Nob', 'Dis'];
  var MON_EN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  P.mon = function (i) { return (P.lang === 'en' ? MON_EN : MON_TL)[i]; };
  P.ago = function (ms) {
    var s = (Date.now() - ms) / 1000, en = P.lang === 'en';
    if (s < 90) return en ? 'just now' : 'ngayon lang';
    if (s < 3600) { var m = Math.floor(s / 60); return en ? m + ' min ago' : m + ' min na ang nakalipas'; }
    if (s < 86400) { var h = Math.floor(s / 3600); return en ? h + (h === 1 ? ' hour ago' : ' hours ago') : h + ' oras na ang nakalipas'; }
    var d = Math.floor(s / 86400); if (d < 7) return d === 1 ? (en ? 'yesterday' : 'kahapon') : (en ? d + ' days ago' : d + ' araw na ang nakalipas');
    var t = new Date(ms); return P.mon(t.getMonth()) + ' ' + t.getDate();
  };
  /* The weekly price change takes effect Tuesday 6 AM, Manila time (UTC+8, no daylight saving). */
  /* +₱1.20 / −₱4.00 */
  P.signed = function (v) { return (v > 0 ? '+' : v < 0 ? '−' : '') + '₱' + Math.abs(v).toFixed(2); };
  P.lastChange = function (now) {
    now = now || Date.now();
    var m = new Date(now + 8 * 3600e3);           /* Manila wall clock in UTC fields */
    var back = (m.getUTCDay() - 2 + 7) % 7;       /* days since Tuesday */
    var t = Date.UTC(m.getUTCFullYear(), m.getUTCMonth(), m.getUTCDate() - back, 6, 0, 0) - 8 * 3600e3;
    if (t > now) t -= 7 * 86400e3;
    return t;
  };

  /* ---- device id (random, kept on this phone only; used for the per-phone report limits) ---- */
  P.device = function () {
    try {
      var d = localStorage.getItem('presyo.dev');
      if (!d) { var a = new Uint8Array(16); crypto.getRandomValues(a); d = Array.from(a, function (b) { return b.toString(16).padStart(2, '0'); }).join(''); localStorage.setItem('presyo.dev', d); }
      return d;
    } catch (e) { return ''; }
  };
  /* reporter code from a personal link (?r=CODE), kept on this phone */
  P.code = function () {
    try {
      var m = /[?&]r=([A-Za-z0-9_-]{6,40})/.exec(location.search);
      if (m) { localStorage.setItem('presyo.code', m[1]); var q = location.search.replace(/([?&])r=[^&]*&?/, '$1').replace(/[?&]$/, ''); history.replaceState(null, '', location.pathname + q + location.hash); }
      return localStorage.getItem('presyo.code') || '';
    } catch (e) { return ''; }
  };
  P.pref = function (k, v) { try { if (v === undefined) return localStorage.getItem('presyo.' + k); localStorage.setItem('presyo.' + k, v); } catch (e) {} };

  /* ---- toast ---- */
  P.toast = function (msg, ms) { var t = document.createElement('div'); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = msg; document.body.appendChild(t); setTimeout(function () { t.remove(); }, ms || 2800); };

  /* ---- photo: shrink on the phone; redrawing on a canvas also drops the location data (EXIF) ---- */
  P.shrink = function (file, max, quality) {
    max = max || 1280; quality = quality || 0.8;
    return new Promise(function (res, rej) {
      var url = URL.createObjectURL(file), im = new Image();
      im.onload = function () {
        var w = im.naturalWidth, h = im.naturalHeight, k = Math.min(1, max / Math.max(w, h));
        var c = document.createElement('canvas'); c.width = Math.round(w * k); c.height = Math.round(h * k);
        var x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height);
        URL.revokeObjectURL(url);
        c.toBlob(function (b) { b ? res(b) : rej(new Error(P.t('Hindi mabasa ang larawan.', "Can't read the photo."))); }, 'image/jpeg', quality);
      };
      im.onerror = function () { URL.revokeObjectURL(url); rej(new Error(P.t('Hindi mabasa ang larawan. Subukan ang ibang file.', "Can't read the photo. Try another file."))); };
      im.src = url;
    });
  };

  /* ---- Turnstile (bot check). Without a site key nothing is shown and the server skips the check. ---- */
  var tsScript = null;   /* one script for all the widgets on a page */
  function tsLoad() {
    if (window.turnstile) return Promise.resolve();
    return tsScript || (tsScript = new Promise(function (res, rej) {
      var sc = document.createElement('script'); sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      sc.async = true; sc.onload = res; sc.onerror = rej; document.head.appendChild(sc);
    }));
  }
  /* A token lasts 5 minutes and works once. The widget is drawn when its form opens (lazy) or at page load, a token older than
     4.5 minutes is replaced before sending, and when the server says a token was old or used (retry), send() gets a new one
     and sends once more. */
  var TS_FRESH = 270e3, TS_WAIT = 30e3;
  P.turnstile = function (el, opt) {
    opt = opt || {};
    var none = function (fn) { return Promise.resolve(fn('')); };
    if (!C.turnstile || !el) return { token: function () { return Promise.resolve(''); }, reset: function () {}, prime: function () {}, send: none };
    var id = null, tok = '', at = 0, err = '', waiting = [], ready = null;
    function give(t) { tok = t || ''; at = Date.now(); err = ''; if (tok) waiting.splice(0).forEach(function (w) { w(tok); }); }
    function render() {
      return ready || (ready = new Promise(function (res) {
        tsLoad().then(function () {
          try {
            id = window.turnstile.render(el, { sitekey: C.turnstile, size: 'flexible', language: P.lang === 'en' ? 'en' : 'tl', appearance: 'interaction-only',
              callback: give, 'expired-callback': function () { tok = ''; }, 'error-callback': function (code) { tok = ''; err = String(code || 'error'); return true; } });
          } catch (e) { err = 'render'; }
          res();
        }, function () { err = 'load'; res(); });
      }));
    }
    function fresh() { return tok && Date.now() - at < TS_FRESH; }
    function reset() { tok = ''; err = ''; if (id != null && window.turnstile) try { window.turnstile.reset(id); } catch (e) {} }
    if (!opt.lazy) render();
    function token() {
      return render().then(function () {
        if (id == null) throw new Error(P.t('Hindi ma-load ang bot check. Tingnan ang internet, o i-off ang ad blocker para sa site na ito, tapos subukan ulit.', "The bot check didn't load. Check your internet, or turn off the ad blocker for this site, then try again."));
        if (fresh()) return tok;
        if (tok) reset();   /* older than 4.5 minutes: start a new check */
        else { var g = ''; try { g = window.turnstile.getResponse(id) || ''; } catch (e) {} if (g) { give(g); return g; } }
        return new Promise(function (res, rej) {
          waiting.push(res);
          setTimeout(function () {
            var i = waiting.indexOf(res); if (i < 0) return; waiting.splice(i, 1);
            rej(new Error(P.t('Hindi pa natapos ang bot check' + (err ? ' (' + err + ')' : '') + '. Kung may kahon sa itaas ng button, pindutin ito, tapos i-send ulit.', "The bot check hasn't finished" + (err ? ' (' + err + ')' : '') + '. If there is a box above the button, tap it, then send again.')));
          }, TS_WAIT);
        });
      });
    }
    return {
      token: token,
      reset: reset,
      /* call when the form opens: draws the widget, or starts a new check if the old token is too old */
      prime: function () { render().then(function () { if (id != null && !fresh() && (tok || err)) reset(); }); },
      /* fn(token) returns the call's promise; a "retry" answer from the server gets one more try with a new token */
      send: function (fn) {
        return token().then(fn).catch(function (e) {
          if (!e || !e.retry) throw e;
          reset();
          return token().then(fn).catch(function (e2) { if (e2 && e2.bot) e2.message += ' [' + e2.bot + ']'; throw e2; });
        }).then(function (v) { reset(); return v; }, function (e) { reset(); throw e; });
      }
    };
  };

  /* ---- distance in km ---- */
  P.km = function (a, b, c, d) { var r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.sqrt(x * x + y * y) * 6371; };

  /* ---- fuels ---- */
  /* [grade key, name]; the names follow the chosen language (P.FUELS is refilled by P.applyFuels on a change) */
  var FUELS_TL = [['Diesel', 'Diesel'], ['RON 91', 'Gasolina 91'], ['RON 95', 'Gasolina 95'], ['RON 97', 'Gasolina 97'], ['RON 100', 'Gasolina 100'], ['Diesel Plus', 'Diesel Plus'], ['Kerosene', 'Gaas (Kerosene)']];
  var FUELS_EN = [['Diesel', 'Diesel'], ['RON 91', 'Gasoline 91'], ['RON 95', 'Gasoline 95'], ['RON 97', 'Gasoline 97'], ['RON 100', 'Gasoline 100'], ['Diesel Plus', 'Diesel Plus'], ['Kerosene', 'Kerosene']];
  P.applyFuels = function () { P.FUELS = P.lang === 'en' ? FUELS_EN : FUELS_TL; };
  P.applyFuels();
  document.addEventListener('presyo:lang', P.applyFuels);
  P.fuelName = function (k) { for (var i = 0; i < P.FUELS.length; i++) if (P.FUELS[i][0] === k) return P.FUELS[i][1]; return k; };
  /* ---- a station's name, split the way drivers say it: brand + branch ("Petron" + "Doña Soledad Avenue") ----
     brand: the brand, or for an independent station its own name ("Aramco"), or "Independent" when it has none;
     branch: the street, or the barangay when the street isn't known; more: the station's own name when it
     differs from the brand ("Petron Gasul") and the barangay under a street. Plain text only, no logos. */
  P.stationParts = function (s) {
    s = s || {};
    var ind = !s.brand || s.brand === 'Independent', nm = (s.name || '').trim();
    var plain = !nm || /^gas station$/i.test(nm);
    var brand = !ind ? s.brand : !plain ? nm : 'Independent';
    var own = !ind && nm && nm.toLowerCase() !== s.brand.toLowerCase() ? nm : '';
    var branch = s.street || s.area || '';
    return { brand: brand, branch: branch, more: [own, s.street ? s.area : ''].filter(Boolean) };
  };
  P.stationText = function (s) { var p = P.stationParts(s); return [p.brand, p.branch].filter(Boolean).join(' '); };
  /* the yellow brand tag and the big branch name (class sname); small: a smaller version for pickers */
  P.stationHead = function (s, small) {
    var p = P.stationParts(s);
    return '<span class="sname' + (small ? ' sm' : '') + '"><span class="sbrand">' + P.esc(p.brand) + '</span>' +
      (p.branch ? '<span class="sbranch">' + P.esc(p.branch) + '</span>' : '') + '</span>';
  };
  /* page text in the chosen language once the page is read (scripts load at the end of the body) */
  P.applyLang();
})();
