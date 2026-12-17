/* Krudo price boards: a station's prices drawn like the lit price sign at a gas station, and the leaderboard,
   as 1080 × 1350 pictures (Facebook's 4:5 post size) to share or download. Made by Dunong (https://dunong.org).
   Everything is drawn on a canvas on the phone; brand names are plain text, with no logos or brand artwork. */
(function () {
  var P = window.Py, C = window.PRESYO || {};
  var W = 1080, H = 1350;
  var LED = '#ffb020', LED_OFF = 'rgba(255,176,32,0.09)', INK = '#f4f7fb', SOFT = '#a3b2c6', PANEL = '#05080c';
  var FONT = 'Outfit, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';

  /* Manila time, written out (a picture stays around, so "2 oras na ang nakalipas" would go stale).
     Every word drawn on a picture follows the language chosen on the page (Py.t). */
  function when(ms, withYear) {
    var d = new Date(ms + 8 * 3600e3), h = d.getUTCHours(), m = d.getUTCMinutes();
    return P.mon(d.getUTCMonth()) + ' ' + d.getUTCDate() + (withYear ? ', ' + d.getUTCFullYear() : '') + ', ' + ((h + 11) % 12 + 1) + ':' + (m < 10 ? '0' : '') + m + (h < 12 ? ' AM' : ' PM');
  }
  function day(ms) { var d = new Date(ms + 8 * 3600e3); return P.mon(d.getUTCMonth()) + ' ' + d.getUTCDate() + ', ' + d.getUTCFullYear(); }

  function fonts() {
    if (!document.fonts || !document.fonts.load) return Promise.resolve();
    return Promise.all(['700 40px Outfit', '600 40px Outfit', '500 40px Outfit'].map(function (f) { return document.fonts.load(f).catch(function () {}); }))
      .then(function () {}, function () {});
  }
  function canvas() { var c = document.createElement('canvas'); c.width = W; c.height = H; return c; }
  function rr(x, cx, cy, w, h, r) { x.beginPath(); x.moveTo(cx + r, cy); x.arcTo(cx + w, cy, cx + w, cy + h, r); x.arcTo(cx + w, cy + h, cx, cy + h, r); x.arcTo(cx, cy + h, cx, cy, r); x.arcTo(cx, cy, cx + w, cy, r); x.closePath(); }
  /* text that fits: shrink down to min size, then cut with … */
  function fit(x, text, maxW, size, min, weight) {
    text = String(text || '');
    for (; size >= min; size -= 2) { x.font = weight + ' ' + size + 'px ' + FONT; if (x.measureText(text).width <= maxW) return text; }
    x.font = weight + ' ' + min + 'px ' + FONT;
    while (text.length > 1 && x.measureText(text + '…').width > maxW) text = text.slice(0, -1);
    return text + '…';
  }
  function txt(x, text, px, py, maxW, size, min, weight, color, align) {
    var t = fit(x, text, maxW, size, min, weight); x.fillStyle = color; x.textAlign = align || 'left'; x.textBaseline = 'alphabetic'; x.fillText(t, px, py);
  }

  /* a station's brand on a yellow tag (the same tag as on the page), left edge at px, text baseline at py; returns its width */
  var TAG = '#ffd630', TAG_INK = '#1c1500';
  function brandTag(x, brand, px, py, maxW, size, min) {
    var t = fit(x, String(brand || '').toUpperCase(), maxW - size * 0.7, size, min, '700'), padX = Math.round(x.measureText('M').width * 0.45);
    var w = x.measureText(t).width + padX * 2, h = Math.round(parseFloat(/(\d+(?:\.\d+)?)px/.exec(x.font)[1]) * 1.32), top = py - Math.round(h * 0.76);
    rr(x, px, top, w, h, Math.round(h * 0.2)); x.fillStyle = TAG; x.fill();
    x.fillStyle = TAG_INK; x.textAlign = 'left'; x.textBaseline = 'alphabetic'; x.fillText(t, px + padX, py);
    return w;
  }

  /* ---------- seven-segment price, like the LED numbers on a station's price sign ---------- */
  var SEGS = { '0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg', '-': 'g' };
  function segPath(x, s, cx, cy, w, h, t) {
    var g = t * 0.18, hh = h / 2;
    function hz(y) { var x1 = cx + g, x2 = cx + w - g; x.moveTo(x1, y); x.lineTo(x1 + t / 2, y - t / 2); x.lineTo(x2 - t / 2, y - t / 2); x.lineTo(x2, y); x.lineTo(x2 - t / 2, y + t / 2); x.lineTo(x1 + t / 2, y + t / 2); x.closePath(); }
    function vt(px, y1, y2) { y1 += g; y2 -= g; x.moveTo(px, y1); x.lineTo(px + t / 2, y1 + t / 2); x.lineTo(px + t / 2, y2 - t / 2); x.lineTo(px, y2); x.lineTo(px - t / 2, y2 - t / 2); x.lineTo(px - t / 2, y1 + t / 2); x.closePath(); }
    if (s === 'a') hz(cy + t / 2);
    if (s === 'g') hz(cy + hh);
    if (s === 'd') hz(cy + h - t / 2);
    if (s === 'f') vt(cx + t / 2, cy + t / 2, cy + hh);
    if (s === 'b') vt(cx + w - t / 2, cy + t / 2, cy + hh);
    if (s === 'e') vt(cx + t / 2, cy + hh, cy + h - t / 2);
    if (s === 'c') vt(cx + w - t / 2, cy + hh, cy + h - t / 2);
  }
  function digit(x, ch, cx, cy, w, h, on) {
    var t = Math.max(4, w * 0.2), lit = on ? SEGS[ch] || '' : '';
    'abcdefg'.split('').forEach(function (s) {
      x.beginPath(); segPath(x, s, cx, cy, w, h, t);
      var isOn = lit.indexOf(s) >= 0;
      x.fillStyle = isOn ? LED : LED_OFF; x.shadowColor = isOn ? 'rgba(255,176,32,0.75)' : 'transparent'; x.shadowBlur = isOn ? w * 0.28 : 0; x.fill();
    });
    x.shadowBlur = 0;
  }
  /* "68.60" (or null for no price) right-aligned at (right, top), digits h tall */
  function ledPrice(x, price, right, top, h) {
    var w = h * 0.5, gap = h * 0.12, dot = h * 0.16;
    var s = price == null ? '--.--' : Number(price).toFixed(2);
    var widths = s.split('').map(function (c) { return c === '.' ? dot + gap : w + gap; });
    var total = widths.reduce(function (a, b) { return a + b; }, 0) - gap;
    x.save();
    var left = right - total;
    x.translate(left + h * 0.08, top); x.transform(1, 0, -0.08, 1, 0, 0); /* a slight lean, like the signs */
    var px = 0;
    s.split('').forEach(function (c, i) {
      if (c === '.') {
        x.beginPath(); x.fillStyle = price == null ? LED_OFF : LED; x.shadowColor = 'rgba(255,176,32,0.75)'; x.shadowBlur = price == null ? 0 : w * 0.28;
        x.fillRect(px, h - dot, dot, dot); x.shadowBlur = 0;
      } else digit(x, c, px, 0, w, h, price != null);
      px += widths[i];
    });
    x.restore();
    /* peso sign */
    x.font = '700 ' + Math.round(h * 0.42) + 'px ' + FONT; x.textAlign = 'right'; x.fillStyle = price == null ? 'rgba(255,176,32,0.25)' : LED;
    x.fillText('₱', left - h * 0.06, top + h * 0.46);
    return left;
  }

  function frame(x) {
    var g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#101a26'); g.addColorStop(1, '#070b10');
    x.fillStyle = g; x.fillRect(0, 0, W, H);
    rr(x, 28, 28, W - 56, H - 56, 34); x.fillStyle = '#141f2c'; x.fill(); x.lineWidth = 6; x.strokeStyle = '#33414f'; x.stroke();
    /* the small bolts at the corners of a sign */
    [[58, 58], [W - 58, 58], [58, H - 58], [W - 58, H - 58]].forEach(function (p) { x.beginPath(); x.arc(p[0], p[1], 7, 0, 7); x.fillStyle = '#3d4b5a'; x.fill(); });
  }
  function footer(x, line) {
    x.fillStyle = '#33414f'; x.fillRect(80, H - 190, W - 160, 3);
    txt(x, line, 80, H - 140, W - 160, 26, 20, '500', SOFT);
    txt(x, (C.site || 'https://presyo.dunong.org').replace(/^https?:\/\//, '') + '/krudo', 80, H - 88, 640, 40, 28, '700', LED);
    txt(x, 'Made by Dunong', W - 80, H - 88, 300, 28, 22, '600', SOFT, 'right');
  }
  function tag(x, text, px, py, color) {
    x.font = '700 22px ' + FONT; var w = x.measureText(text).width + 24;
    rr(x, px, py - 24, w, 32, 16); x.fillStyle = color; x.fill(); x.fillStyle = '#0b1118'; x.textAlign = 'left'; x.fillText(text, px + 12, py - 1);
    return w;
  }
  /* the tag beside a price: [text, color] */
  function stateOf(r, now) {
    if (!r) return null;
    if (r.held) return [P.t('Hinihintay ang kumpirmasyon', 'Waiting for confirmation'), '#f3c37a'];
    if (r.est) return [P.t('Tantiya', 'Estimate'), '#9cc6f5'];
    if (now - r.at > 7 * 864e5 || r.at < P.lastChange(now)) return [P.t('Luma na', 'Old report'), '#c9d2dc'];
    return null;
  }

  /* ---------- a station's board ---------- */
  function station(s, cityName) {
    return fonts().then(function () {
      var c = canvas(), x = c.getContext('2d'), now = Date.now();
      frame(x);
      txt(x, P.t('KRUDO · PRESYO NG GAS', 'KRUDO · GAS PRICES'), 80, 118, 600, 28, 22, '700', '#9cc6f5');
      txt(x, 'as of ' + day(now), W - 80, 118, 380, 26, 20, '600', SOFT, 'right');
      /* the brand on a yellow tag, the branch (street) big under it, then the station's own name and the place */
      var p = P.stationParts(s), own = p.more.filter(function (m) { return m !== s.area; });
      brandTag(x, p.brand, 80, 214, W - 160, 58, 34);
      txt(x, p.branch || ' ', 80, 296, W - 160, 64, 34, '700', INK);
      txt(x, own.concat([[s.street ? s.area : '', cityName].filter(Boolean).join(', ')]).filter(Boolean).join(' · ') || ' ', 80, 342, W - 160, 30, 22, '500', SOFT);

      var fuels = P.stationFuels(s, true).slice(0, 6), top = 372, bottom = H - 220, n = Math.max(fuels.length, 3);
      var gap = 16, rowH = Math.min(176, (bottom - top - gap * (n - 1)) / n);
      fuels.forEach(function (f, i) {
        var y = top + i * (rowH + gap), r = s.p && s.p[f.grade];
        rr(x, 70, y, W - 140, rowH, 18); x.fillStyle = PANEL; x.fill(); x.lineWidth = 2; x.strokeStyle = '#1f2b38'; x.stroke();
        var ledH = Math.min(rowH * 0.6, 104), left = ledPrice(x, r ? r.price : null, W - 104, y + (rowH - ledH) / 2, ledH);
        var textW = left - 120 - 60;
        txt(x, f.name, 100, y + rowH * 0.46, textW, Math.min(52, rowH * 0.34), 26, '700', INK);
        var sub = f.product ? f.plain + (f.note ? ' (' + f.note + ')' : '') : '';
        var st = stateOf(r, now), sy = y + rowH * 0.46 + Math.min(40, rowH * 0.27);
        var tw = st ? tag(x, st[0], 100, sy, st[1]) + 10 : 0;
        txt(x, [sub, r ? when(r.at) : P.t('Wala pang report', 'No report yet')].filter(Boolean).join(' · '), 100 + tw, sy, textW - tw, 26, 18, '500', SOFT);
      });
      footer(x, P.t('Mula sa report ng drivers sa Krudo. Puwedeng nagbago na ang presyo sa station.', 'From drivers\' reports on Krudo. The price at the station may have changed.'));
      return c;
    });
  }

  /* ---------- the leaderboard: rows [{s, r, label}] already ranked ---------- */
  function leaderboard(rows, title, place) {
    return fonts().then(function () {
      var c = canvas(), x = c.getContext('2d'), now = Date.now();
      frame(x);
      txt(x, P.t('KRUDO · PINAKAMURA NGAYON', 'KRUDO · CHEAPEST NOW'), 80, 118, 640, 28, 22, '700', '#9cc6f5');
      txt(x, 'as of ' + day(now), W - 80, 118, 380, 26, 20, '600', SOFT, 'right');
      txt(x, title, 80, 222, W - 160, 84, 50, '700', INK);
      txt(x, place, 80, 278, W - 160, 40, 26, '600', '#dfe7ee');
      var top = 330, bottom = H - 220, n = 5, gap = 16, rowH = (bottom - top - gap * (n - 1)) / n;
      rows.slice(0, 5).forEach(function (it, i) {
        var y = top + i * (rowH + gap);
        rr(x, 70, y, W - 140, rowH, 18); x.fillStyle = PANEL; x.fill(); x.lineWidth = 2; x.strokeStyle = i === 0 ? '#8fd39a' : '#1f2b38'; x.stroke();
        x.beginPath(); x.arc(126, y + rowH / 2, 32, 0, 7); x.fillStyle = i === 0 ? '#8fd39a' : '#2a3a4c'; x.fill();
        x.font = '700 34px ' + FONT; x.textAlign = 'center'; x.fillStyle = i === 0 ? '#0b1118' : INK; x.fillText(String(i + 1), 126, y + rowH / 2 + 12);
        var left = ledPrice(x, it.r.price, W - 104, y + (rowH - 92) / 2, 92), tw = left - 180 - 50;
        /* brand tag + big branch on the first line, the fuel's own name and the rest under it */
        var p = P.stationParts(it.s), ty = y + rowH * 0.36, bw = brandTag(x, p.brand, 180, ty, Math.min(tw, 260), 26, 18);
        txt(x, p.branch || ' ', 180 + bw + 12, ty, Math.max(60, tw - bw - 12), 36, 20, '700', INK);
        txt(x, [P.fuelLabel(it.s.brand, it.fuel)].concat(p.more.filter(function (m) { return m !== it.s.area; }), [it.s.street ? it.s.area : '']).filter(Boolean).join(' · '), 180, ty + 38, tw, 26, 18, '500', '#dfe7ee');
        txt(x, P.t('Na-report ', 'Reported ') + when(it.r.at), 180, y + rowH * 0.36 + 72, tw, 24, 18, '500', SOFT);
      });
      if (!rows.length) txt(x, P.t('Wala pang bagong report ngayong linggo.', 'No new reports this week yet.'), W / 2, top + 200, W - 200, 40, 26, '600', SOFT, 'center');
      footer(x, P.t('Report ngayong linggo lang. Walang luma, tantiya o hindi pa kumpirmado.', 'This week\'s reports only. No old, estimated or unconfirmed prices.'));
      return c;
    });
  }

  /* ---------- sharing ---------- */
  function blob(c) { return new Promise(function (res, rej) { c.toBlob(function (b) { b ? res(b) : rej(new Error(P.t('Hindi magawa ang larawan.', "Can't make the picture."))); }, 'image/png'); }); }
  function canShareFiles() {
    try { return !!(navigator.canShare && navigator.canShare({ files: [new File([new Blob(['x'], { type: 'image/png' })], 'x.png', { type: 'image/png' })] })); } catch (e) { return false; }
  }
  function share(c, name, text, url) {
    return blob(c).then(function (b) {
      var f = new File([b], name, { type: 'image/png' });
      return navigator.share({ files: [f], title: 'Krudo', text: text + (url ? ' ' + url : '') });
    });
  }
  function download(c, name) {
    return blob(c).then(function (b) {
      var a = document.createElement('a'), u = URL.createObjectURL(b);
      a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(u); }, 4000);
    });
  }
  function slug(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 50) || 'station'; }

  window.KrudoBoard = { station: station, leaderboard: leaderboard, share: share, download: download, canShareFiles: canShareFiles, slug: slug, when: when, W: W, H: H };
})();
