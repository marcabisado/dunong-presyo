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

  /* ---- calls ---- */
  P.call = function (path, opt) {
    opt = opt || {};
    var h = { 'Accept': 'application/json' };
    if (opt.body && !(opt.body instanceof Blob)) { h['Content-Type'] = 'application/json'; opt.body = JSON.stringify(opt.body); }
    if (opt.body instanceof Blob) h['Content-Type'] = opt.body.type || 'image/jpeg';
    if (opt.key) h['Authorization'] = 'Bearer ' + opt.key;
    else if (opt.body) h['X-Device'] = P.device();
    return fetch(P.api + path, { method: opt.method || (opt.body ? 'POST' : 'GET'), headers: h, body: opt.body }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.error || ('Error ' + r.status)); e.status = r.status; throw e; } return j; });
    }).catch(function (e) { if (e instanceof TypeError) throw new Error('Walang koneksyon sa server. Tingnan ang internet at subukan ulit.'); throw e; });
  };
  P.json = function (url) { return fetch(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }); };

  /* ---- time ---- */
  var MON3 = ['Ene', 'Peb', 'Mar', 'Abr', 'May', 'Hun', 'Hul', 'Ago', 'Set', 'Okt', 'Nob', 'Dis'];
  P.ago = function (ms) {
    var s = (Date.now() - ms) / 1000;
    if (s < 90) return 'ngayon lang';
    if (s < 3600) return Math.floor(s / 60) + ' min na ang nakalipas';
    if (s < 86400) { var h = Math.floor(s / 3600); return h + ' oras na ang nakalipas'; }
    var d = Math.floor(s / 86400); if (d < 7) return d === 1 ? 'kahapon' : d + ' araw na ang nakalipas';
    var t = new Date(ms); return MON3[t.getMonth()] + ' ' + t.getDate();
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
        c.toBlob(function (b) { b ? res(b) : rej(new Error('Hindi mabasa ang larawan.')); }, 'image/jpeg', quality);
      };
      im.onerror = function () { URL.revokeObjectURL(url); rej(new Error('Hindi mabasa ang larawan. Subukan ang ibang file.')); };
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
  P.turnstile = function (el) {
    if (!C.turnstile || !el) return { token: function () { return Promise.resolve(''); }, reset: function () {} };
    /* the token comes by callback; a send waits for it (up to 20 seconds) instead of going out without one */
    var id = null, tok = '', waiting = [];
    function give(t) { tok = t || ''; if (tok) waiting.splice(0).forEach(function (w) { w(tok); }); }
    var ready = new Promise(function (res) {
      function render() {
        id = window.turnstile.render(el, { sitekey: C.turnstile, size: 'flexible', language: 'tl', appearance: 'interaction-only',
          callback: give, 'expired-callback': function () { tok = ''; }, 'error-callback': function () { tok = ''; } });
        res();
      }
      tsLoad().then(render, function () { res(); });
    });
    return {
      token: function () {
        return ready.then(function () {
          if (id == null) return '';
          tok = tok || window.turnstile.getResponse(id) || '';
          if (tok) return tok;
          return new Promise(function (res) {
            waiting.push(res);
            setTimeout(function () { var i = waiting.indexOf(res); if (i >= 0) { waiting.splice(i, 1); res(''); } }, 20000);
          });
        });
      },
      reset: function () { tok = ''; if (id != null && window.turnstile) window.turnstile.reset(id); }
    };
  };

  /* ---- distance in km ---- */
  P.km = function (a, b, c, d) { var r = Math.PI / 180, x = (d - b) * r * Math.cos((a + c) / 2 * r), y = (c - a) * r; return Math.sqrt(x * x + y * y) * 6371; };

  /* ---- fuels ---- */
  P.FUELS = [['Diesel', 'Diesel'], ['RON 91', 'Gasolina 91'], ['RON 95', 'Gasolina 95'], ['RON 97', 'Gasolina 97'], ['RON 100', 'Gasolina 100'], ['Diesel Plus', 'Diesel Plus'], ['Kerosene', 'Gaas (Kerosene)']];
  P.fuelName = function (k) { for (var i = 0; i < P.FUELS.length; i++) if (P.FUELS[i][0] === k) return P.FUELS[i][1]; return k; };
})();
