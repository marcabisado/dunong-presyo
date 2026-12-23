/* Commute Mo: trip mode ("Simulan ang biyahe") and route reports ("May mali o kulang na ruta").
   Made by Dunong (https://dunong.org).

   Trip mode follows the rider by GPS through the steps of one trip: walk to the stop, ride, get off, and so on.
   Before the stop where they get off, the phone vibrates, beeps and (if allowed) shows a notification twice:
   "Malapit na" (get ready) and "Bumaba na" (get off now). The trip is copied when it starts (steps, names and the
   route's line), so it keeps going after a reload and does not change if the planner is run again.
   A web page only gets GPS while it is open, so trip mode keeps the screen on (Wake Lock) where the browser allows it.

   Route reports go to the report server (POST /api/route-report) with a bot check; the moderator page lists them.
   Loaded before assets/commute.js, so it reads window.CommuteMo only when the rider taps something. */
(function () {
'use strict';
const P = window.Py || { t: (a) => a, lang: 'tl', esc: (s) => String(s) };
const t = (tl, en) => P.t(tl, en);
const esc = (s) => P.esc ? P.esc(s) : String(s);
const CM = () => window.CommuteMo || {};
const KEY = 'commute.trip', KEEP = 8 * 3600e3;
const out = () => document.getElementById('c-out');

/* ---------------- geometry: metres on a local flat projection ---------------- */
const R = 6371000, rad = Math.PI / 180;
function xy(p, o) { return [(p[1] - o[1]) * rad * Math.cos(o[0] * rad) * R, (p[0] - o[0]) * rad * R]; }
function dist(a, b) { const d = xy(b, a); return Math.hypot(d[0], d[1]); }
/* where the rider is along a line of points: {d: metres from the line, s: metres along it} */
function project(pts, cum, p) {
  let best = { d: Infinity, s: 0 };
  for (let i = 0; i < pts.length - 1; i++) {
    const a = xy(pts[i], p), b = xy(pts[i + 1], p), dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy;
    let k = L ? -(a[0] * dx + a[1] * dy) / L : 0; k = Math.max(0, Math.min(1, k));
    const d = Math.hypot(a[0] + k * dx, a[1] + k * dy);
    if (d < best.d) best = { d, s: cum[i] + k * (cum[i + 1] - cum[i]) };
  }
  if (pts.length === 1) best = { d: dist(pts[0], p), s: 0 };
  return best;
}
const cumOf = (pts) => { const c = [0]; for (let i = 1; i < pts.length; i++) c[i] = c[i - 1] + dist(pts[i - 1], pts[i]); return c; };
const fmtM = (m) => m < 950 ? Math.max(10, Math.round(m / 10) * 10) + ' m' : (m / 1000).toFixed(m < 9950 ? 1 : 0) + ' km';
const fmtMin = (m) => { m = Math.max(1, Math.round(m)); return m < 60 ? m + ' min' : Math.floor(m / 60) + ' ' + t('oras', 'hr') + (m % 60 ? ' ' + m % 60 + ' min' : ''); };

/* ---------------- a trip, copied into plain steps ---------------- */
const RAIL = { l1: 1, l2: 1, m3: 1, ferry: 1 };
/* when to warn ("Malapit na") and when to say "Bumaba na", in metres before the stop, by kind of ride */
function alertAt(step) {
  if (RAIL[step.mode] || step.sm === 'cr') {
    /* trains and the Carousel: warn once the second-to-last station is passed */
    const last = step.cum.length > 1 ? step.cum[step.cum.length - 1] - step.cum[step.cum.length - 2] : 1000;
    return { warn: Math.min(2500, last + 150), now: 300 };
  }
  if (step.mode === 'p2p' || step.mode === 'prov') return { warn: 2500, now: 500 };
  return { warn: 600, now: 200 };
}
function makeTrip(i) {
  const C = CM(), r = C.at && C.at(i);
  if (!r) return null;
  const { j, A, B } = r, stops = C.stops, routes = C.routes;
  const pt = (k) => k === -1 ? [A.lat, A.lng] : k === -2 ? [B.lat, B.lng] : [stops[k].lat, stops[k].lng];
  const name = (k) => k === -1 ? A.name : k === -2 ? B.name : C.where(k);
  /* each step's words in both languages: the planner's own text, written once with each language */
  const words = (l) => {
    const div = document.createElement('div');
    div.innerHTML = '<ol>' + C.legHTML(l) + '</ol>';
    div.querySelectorAll('q').forEach((q) => q.replaceWith('“' + q.textContent + '”'));
    return { what: div.querySelector('h3').textContent.trim(), detail: div.querySelector('p').textContent.trim(), mode: div.querySelector('.cm-mode').textContent.trim() };
  };
  const keep = P.lang, both = (fn) => { const o = {}; for (const l of ['tl', 'en']) { P.lang = l; o[l] = fn(); } P.lang = keep; return o; };
  const steps = j.legs.map((l) => {
    const ride = l.route != null, Rt = ride ? routes[l.route] : null;
    const ids = ride ? Rt.s.slice(l.b, l.i + 1) : null;
    const pts = ride ? ids.map((s) => [stops[s].lat, stops[s].lng]) : (l.path || [pt(l.from), pt(l.to)]);
    const w = both(() => words(l));
    const names = ride ? ids.map((s) => stops[s].name || '') : null;
    /* points on an expressway: their gaps are traced on the expressway map, not on the streets beside it (see traceTrip) */
    const xq = (s) => stops[s].xn || stops[s].xw || stops[s].xs ? 1 : 0, xp = ride && ids.some(xq) ? ids.map(xq) : null;
    const step = { mode: l.mode, sm: l.sm, km: l.km, min: l.min, fare: l.fare, pts, cum: cumOf(pts), w,
      on: both(() => name(l.from)), off: both(() => name(l.to)), names, rail: !!(Rt && Rt.line) };
    if (xp) step.xp = xp;
    /* which route this ride is, for the opt-in ride count (assets/commute-log.js): kind, number and name only */
    if (Rt) step.rk = Rt.mode + '|' + (Rt.ref || '') + '|' + Rt.name;
    step.at = l.mode === 'walk' ? null : alertAt(step);
    return step;
  });
  const sh = (n) => n.replace(/^📍 /, '').split(/ \(|, /)[0];
  return { v: 1, made: Date.now(), a: sh(A.name), b: sh(B.name), min: j.min, fare: j.fare, tr: r.O && r.O.tr || 'mod', link: C.shareURL ? C.shareURL() : location.href,
    hex: C.HEX || {}, steps, cur: 0, warned: {}, done: false };
}

/* ---------------- trip mode ---------------- */
let T = null, watch = null, lock = null, audio = null, last = null, map = null, layer = null, me = null, meRing = null, banner = null;
const save = () => { try { if (T) localStorage.setItem(KEY, JSON.stringify(T)); } catch (e) {} };
const forget = () => { try { localStorage.removeItem(KEY); } catch (e) {} };
const L2 = (o) => o[P.lang === 'en' ? 'en' : 'tl'];
const SPEED = { walk: 4.5, jeep: 14, tri: 18, bus: 18, cr: 24, uv: 22, p2p: 35, prov: 48, l1: 32, l2: 32, m3: 30, ferry: 14, jeepR: 25, busR: 28, uvR: 36 };

function el(html) { const d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstChild; }
let ui = null;
function buildUI() {
  if (ui) return ui;
  ui = el(`<dialog class="ct" id="c-trip" aria-labelledby="ct-h"><div class="ct-in">
    <div class="ct-top"><div><small id="ct-sub"></small><h3 id="ct-h"></h3></div><button type="button" class="btn sm line" id="ct-end"></button></div>
    <div class="ct-gps" id="ct-gps" role="status"></div>
    <div class="ct-alert" id="ct-alert" role="alert" hidden></div>
    <div class="ct-now" id="ct-now"></div>
    <div class="ct-nav"><button type="button" class="btn line" id="ct-prev"></button><button type="button" class="btn" id="ct-next"></button></div>
    <div class="ct-map" id="ct-map"></div>
    <ol class="ct-steps" id="ct-steps"></ol>
    <label class="switch"><input type="checkbox" id="ct-snd" checked><span id="ct-snd-l"></span></label>
    <p class="tiny" id="ct-note"></p>
    <p class="row"><button type="button" class="btn sm line" id="ct-rep"></button></p>
  </div></dialog>`);
  document.body.appendChild(ui);
  ui.addEventListener('cancel', (e) => { e.preventDefault(); });   /* Back/Escape does not end a trip by accident */
  ui.querySelector('#ct-end').addEventListener('click', () => { if (T && !T.done && !confirm(t('Tapusin ang biyahe?', 'End the trip?'))) return; stop(true); });
  ui.querySelector('#ct-prev').addEventListener('click', () => { if (!T) return; if (T.done) T.done = false; else if (T.cur > 0) T.cur--; else return; save(); paint(); });
  ui.querySelector('#ct-next').addEventListener('click', () => { if (!T) return; if (T.done) { stop(true); return; } advance(); });
  ui.querySelector('#ct-rep').addEventListener('click', () => openReport({ kind: 'wrong-route', trip: T, link: T && T.link }));
  ui.querySelector('#ct-snd').addEventListener('change', (e) => { if (T) { T.quiet = !e.target.checked; save(); } });
  return ui;
}

/* In the Play and App Store apps (Capacitor), GPS and the get-off notifications are native, so they keep working with the
   phone locked or another app open: BackgroundGeolocation (with a "trip in progress" notification on Android) and
   LocalNotifications. In a browser, the page's own GPS and notifications are used, and the screen is kept on. */
const NATIVE = (() => {
  try {
    const C = window.Capacitor;
    if (!C || !C.isNativePlatform || !C.isNativePlatform() || !C.registerPlugin) return null;
    return { geo: C.registerPlugin('BackgroundGeolocation'), note: C.registerPlugin('LocalNotifications') };
  } catch (e) { return null; }
})();
let noteId = 1;
function watchNative() {
  NATIVE.note.requestPermissions().catch(() => {});
  // Android: a loud, pop-up channel for the get-off alerts (iPhone has no channels and ignores this)
  NATIVE.note.createChannel({ id: 'getoff', name: t('Paalala bago bumaba', 'Get-off alerts'), importance: 5, vibration: true, visibility: 1 }).catch(() => {});
  return NATIVE.geo.addWatcher({
    backgroundTitle: t('Commute Mo: nasa biyahe ka', 'Commute Mo: trip in progress'),
    backgroundMessage: t('Sinusundan ang biyahe para sa paalala bago bumaba.', 'Following your trip for the get-off alert.'),
    requestPermissions: true, stale: false, distanceFilter: 10
  }, (loc, err) => {
    if (err) { onErr({ code: err.code === 'NOT_AUTHORIZED' ? 1 : 2 }); return; }
    if (loc) onPos({ coords: { latitude: loc.latitude, longitude: loc.longitude, accuracy: loc.accuracy, speed: loc.speed } });
  }).then((id) => { if (watch && watch.pending) watch = { native: id }; else NATIVE.geo.removeWatcher({ id }).catch(() => {}); });
}

/* Rides follow the real streets (CommuteMo.ROADS.trace): the straight lines between route points are swapped for street
   paths once the street tiles arrive, so the line on the map and the distance left match the road. scum keeps where each
   stop of the ride sits along the new line (for "stops left" and the next stop's name). Trains, the Carousel and walks
   stay as they are; a ride whose streets we lack keeps its straight lines. */
function traceTrip(trip) {
  const R = CM().ROADS;
  if (!R || !R.trace) return;
  (async () => {
    for (const s of trip.steps) {
      if (!s.names || s.rail || s.sm === 'cr' || s.traced) continue;
      let r = null;
      try { r = await R.trace(s.pts, s.xp); } catch (e) {}
      if (T !== trip) return;
      if (!r || !r.n) continue;
      s.pts = r.pts; s.cum = cumOf(r.pts); s.scum = r.at.map((i) => s.cum[i]); s.traced = 1;
      save();
      if (map && ui && ui.open) drawMap(true);
    }
  })();
}
/* "Mga biyahe ko" (assets/commute-log.js) writes a trip down when it starts and marks it finished when it reaches the end */
function tell(kind, trip) {
  try {
    document.dispatchEvent(new CustomEvent('commute:tripmode', { detail: { kind, id: trip.made, a: trip.a, b: trip.b, min: trip.min, fare: trip.fare, link: trip.link,
      rides: trip.steps.filter((s) => s.mode !== 'walk').map((s) => ({ tl: s.w.tl.mode, en: s.w.en.mode })),
      keys: trip.steps.map((s) => s.rk).filter(Boolean) } }));
  } catch (e) {}
}
function start(trip) {
  T = trip; save(); buildUI(); traceTrip(trip);
  unlockSound();
  if ('Notification' in window && Notification.permission === 'default') try { Notification.requestPermission().catch(() => {}); } catch (e) {}
  if (!ui.open) { try { ui.showModal(); } catch (e) { ui.setAttribute('open', ''); } }
  document.documentElement.classList.add('ct-on');
  keepAwake();
  drawMap();
  if (NATIVE) {
    if (watch && watch.native) NATIVE.geo.removeWatcher({ id: watch.native }).catch(() => {});
    watch = { pending: true }; watchNative();
    gps(t('Hinahanap ang lokasyon mo…', 'Finding your location…'));
  } else if (navigator.geolocation) {
    watch = navigator.geolocation.watchPosition(onPos, onErr, { enableHighAccuracy: true, maximumAge: 5000, timeout: 30000 });
    gps(t('Hinahanap ang lokasyon mo…', 'Finding your location…'));
  } else gps(t('Walang GPS ang browser na ito. Pindutin ang "Susunod" sa bawat hakbang.', 'This browser has no GPS. Tap "Next" at each step.'), 'bad');
  paint();
}
function stop(clear) {
  if (watch && watch.native && NATIVE) NATIVE.geo.removeWatcher({ id: watch.native }).catch(() => {});
  else if (watch != null && typeof watch !== 'object' && navigator.geolocation) navigator.geolocation.clearWatch(watch);
  watch = null; last = null;
  if (lock) { lock.release().catch(() => {}); lock = null; }
  if (clear) { forget(); T = null; }
  document.documentElement.classList.remove('ct-on');
  if (ui && ui.open) ui.close();
}

/* the screen stays on during a trip (a web page loses GPS when the screen turns off) */
async function keepAwake() {
  try { if ('wakeLock' in navigator && document.visibilityState === 'visible' && !lock) { lock = await navigator.wakeLock.request('screen'); lock.addEventListener('release', () => { lock = null; }); } } catch (e) { lock = null; }
}
document.addEventListener('visibilitychange', () => { if (T && ui && ui.open && document.visibilityState === 'visible') keepAwake(); });

function gps(msg, cls) { const g = ui && ui.querySelector('#ct-gps'); if (g) { g.textContent = msg; g.className = 'ct-gps' + (cls ? ' ' + cls : ''); } }
function onErr(e) {
  if (e.code === 1) gps(t('Hindi pinayagan ang lokasyon. Gumagana pa rin ang mga hakbang: pindutin ang "Susunod". Para sa paalala bago bumaba, payagan ang lokasyon sa settings ng browser.', 'Location is not allowed. The steps still work: tap "Next". For the get-off alert, allow location in the browser settings.'), 'bad');
  else gps(t('Mahina ang GPS signal. Susubukan ulit…', 'Weak GPS signal. Trying again…'), 'bad');
}

/* ---------------- sound, vibration, notification ---------------- */
function unlockSound() {
  try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); if (audio.state === 'suspended') audio.resume(); } catch (e) { audio = null; }
}
function beep(n) {
  if (!audio || (T && T.quiet)) return;
  try {
    if (audio.state === 'suspended') audio.resume();
    for (let k = 0; k < n; k++) {
      const o = audio.createOscillator(), g = audio.createGain(), at = audio.currentTime + k * 0.45;
      o.type = 'square'; o.frequency.value = 880; g.gain.setValueAtTime(0.0001, at);
      g.gain.exponentialRampToValueAtTime(0.25, at + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, at + 0.3);
      o.connect(g); g.connect(audio.destination); o.start(at); o.stop(at + 0.32);
    }
  } catch (e) {}
}
async function notify(title, body) {
  if (NATIVE) { try { await NATIVE.note.schedule({ notifications: [{ id: noteId++, title, body, channelId: 'getoff' }] }); } catch (e) {} return; }
  if (!('Notification' in window) || Notification.permission !== 'granted') return;
  const opt = { body, tag: 'commute-getoff', renotify: true, requireInteraction: true, icon: '/assets/icon-180.png', vibrate: [400, 150, 400, 150, 800] };
  try { const reg = navigator.serviceWorker && await navigator.serviceWorker.getRegistration(); if (reg) { await reg.showNotification(title, opt); return; } } catch (e) {}
  try { new Notification(title, opt); } catch (e) {}   /* phones refuse this without a service worker; the vibration and sound still run */
}
function alarm(kind, step) {
  const off = L2(step.off), strong = kind === 'now';
  const title = strong ? t('Bumaba na!', 'Get off now!') : t('Malapit na ang bababaan mo', 'Your stop is coming up');
  const body = strong ? t('Bababa ka sa ' + off + '.', 'Get off at ' + off + '.') : t('Maghanda nang bumaba sa ' + off + '.', 'Get ready to get off at ' + off + '.');
  const a = ui.querySelector('#ct-alert');
  a.hidden = false; a.className = 'ct-alert' + (strong ? ' now' : '');
  a.innerHTML = '<b>' + esc(title) + '</b> ' + esc(body) + ' <button type="button" class="btn sm" id="ct-ok">' + esc(t('Sige', 'OK')) + '</button>';
  a.querySelector('#ct-ok').addEventListener('click', () => { a.hidden = true; });
  if (!(T && T.quiet) && navigator.vibrate) try { navigator.vibrate(strong ? [500, 200, 500, 200, 900] : [300, 150, 300]); } catch (e) {}
  beep(strong ? 3 : 2);
  if (document.visibilityState !== 'visible' || strong || NATIVE) notify(title, body);
}

/* ---------------- following the rider ---------------- */
function onPos(pos) {
  if (!T) return;
  const c = pos.coords, p = [c.latitude, c.longitude], acc = c.accuracy || 9999;
  last = { p, acc, speed: c.speed, at: Date.now() };
  gps(acc <= 60 ? t('Naka-GPS · ±' + Math.round(acc) + ' m', 'GPS on · ±' + Math.round(acc) + ' m') : t('Mahina ang GPS · ±' + Math.round(acc) + ' m', 'Weak GPS · ±' + Math.round(acc) + ' m'), acc <= 60 ? 'ok' : 'bad');
  if (acc <= 250 && !T.done) track(p, acc, c.speed);
  paint();
}
function where(step, p) { const pr = project(step.pts, step.cum, p), total = step.cum[step.cum.length - 1]; return { d: pr.d, s: pr.s, left: Math.max(0, total - pr.s), total }; }
function track(p, acc, speed) {
  let k = T.cur, s = T.steps[k];
  /* jumped ahead (got on without pressing anything): if the rider is clearly moving along one of the next two rides, go to it */
  for (let n = k + 1; n <= Math.min(k + 2, T.steps.length - 1); n++) {
    const x = T.steps[n];
    if (x.mode === 'walk') continue;
    const w = where(x, p);
    if (w.d < Math.max(80, acc) && w.s > 300 && w.left > 100) { T.cur = n; save(); k = n; s = x; break; }
  }
  const w = where(s, p);
  if (s.mode === 'walk') {
    /* reached the stop or the destination */
    if (dist(s.pts[s.pts.length - 1], p) < Math.max(40, Math.min(acc, 80))) advance(true);
    return;
  }
  if (w.d > 400) return;   /* not on this ride yet (still waiting), or off the route */
  const v = speed && speed > 1 ? speed : 0, lead = v * 90;   /* about 1.5 minutes ahead at the current speed */
  const key = String(k);
  T.warned[key] = T.warned[key] || {};
  if (!T.warned[key].warn && w.left <= Math.max(s.at.warn, lead) && w.s > 50) { T.warned[key].warn = 1; save(); alarm('warn', s); }
  if (!T.warned[key].now && w.left <= Math.max(s.at.now, v * 30) && w.s > 50) { T.warned[key].now = 1; T.warned[key].warn = 1; save(); alarm('now', s); }
  /* got off: at the stop, or already walking on toward the next stop or the destination */
  const nx = T.steps[k + 1], end = s.pts[s.pts.length - 1];
  if (T.warned[key].now && (w.left < 40 || (nx && nx.mode === 'walk' && dist(p, nx.pts[nx.pts.length - 1]) < dist(end, nx.pts[nx.pts.length - 1]) - 60))) advance(true);
}
function advance(auto) {
  if (!T) return;
  if (T.cur < T.steps.length - 1) { T.cur++; }
  else { T.done = true; tell('done', T); if (auto) { beep(1); if (navigator.vibrate) try { navigator.vibrate(200); } catch (e) {} } }
  if (ui) ui.querySelector('#ct-alert').hidden = true;
  save(); paint();
}

/* ---------------- drawing ---------------- */
function drawMap(keepView) {
  const box = ui.querySelector('#ct-map');
  if (!window.L || !box) { if (box) box.hidden = true; return; }
  const L = window.L;
  if (!map) {
    map = L.map(box, { zoomControl: true, attributionControl: true, scrollWheelZoom: false });
    map.attributionControl.setPrefix(false);
    window.CmBasemap(map);
    layer = L.layerGroup().addTo(map);
  }
  layer.clearLayers(); me = meRing = null;
  const all = [];
  T.steps.forEach((s, k) => {
    all.push(...s.pts);
    L.polyline(s.pts, { interactive: false, color: T.hex[s.mode] || '#1d5aa6', weight: s.mode === 'walk' ? 4 : 6, opacity: k < T.cur ? .35 : .9, dashArray: s.mode === 'walk' ? '4 8' : null }).addTo(layer);
    if (s.mode !== 'walk') L.circleMarker(s.pts[s.pts.length - 1], { radius: 7, color: '#fff', weight: 2, fillColor: '#c0392b', fillOpacity: 1, interactive: false }).addTo(layer);
  });
  if (keepView) { paintMe(); return; }
  setTimeout(() => { map.invalidateSize(); if (all.length) map.fitBounds(L.latLngBounds(all).pad(.12), { maxZoom: 16 }); }, 60);
}
function paintMe() {
  if (!map || !last) return;
  const L = window.L;
  if (!me) { meRing = L.circle(last.p, { radius: last.acc, weight: 1, color: '#1d5aa6', fillOpacity: .12, interactive: false }).addTo(layer); me = L.circleMarker(last.p, { radius: 8, color: '#fff', weight: 3, fillColor: '#1d5aa6', fillOpacity: 1, interactive: false }).addTo(layer); }
  else { me.setLatLng(last.p); meRing.setLatLng(last.p).setRadius(last.acc); }
}
function paint() {
  if (!T || !ui) return;
  const s = T.steps[T.cur], n = T.steps.length;
  ui.querySelector('#ct-h').textContent = T.a + ' → ' + T.b;
  ui.querySelector('#ct-sub').textContent = t('Biyahe', 'Trip') + ' · ' + fmtMin(T.min) + ' · ₱' + T.fare;
  ui.querySelector('#ct-end').textContent = T.done ? t('Isara', 'Close') : t('Tapusin', 'End trip');
  ui.querySelector('#ct-prev').textContent = t('‹ Bumalik', '‹ Back');
  ui.querySelector('#ct-prev').disabled = T.cur === 0 && !T.done;
  ui.querySelector('#ct-next').textContent = T.done ? t('Tapos na', 'Done') : T.cur === n - 1 ? t('Nakarating na ako', "I've arrived") : s.mode === 'walk' ? t('Nandito na ako ›', "I'm here ›") : t('Nakababa na ako ›', "I've got off ›");
  ui.querySelector('#ct-snd-l').textContent = t('Tunog at vibrate bago bumaba', 'Sound and vibration before my stop');
  ui.querySelector('#ct-snd').checked = !T.quiet;
  ui.querySelector('#ct-rep').textContent = t('May mali sa rutang ito? I-report', 'Something wrong with this route? Report it');
  ui.querySelector('#ct-note').textContent = t('Panatilihing bukas ang page na ito habang bumibiyahe: humihinto ang GPS ng browser kapag pinatay ang screen o lumipat sa ibang app. Tantiya lang ang layo; makinig pa rin sa driver o konduktor.', "Keep this page open while you ride: the browser stops GPS when the screen turns off or you switch apps. Distances are estimates; still listen to the driver or conductor.");
  /* the current step, large */
  let live = '';
  if (T.done) live = '<p class="ct-big">🎉 ' + esc(t('Nakarating ka na sa ' + T.b + '.', 'You have arrived at ' + T.b + '.')) + '</p>';
  else if (last) {
    const w = where(s, last.p);
    if (s.mode === 'walk') live = '<p class="ct-big">' + esc(fmtM(dist(s.pts[s.pts.length - 1], last.p))) + ' <small>' + esc(t('pa', 'to go')) + '</small></p>';
    else if (w.d > 400) live = '<p class="ct-big"><small>' + esc(t('Hintayin ang sasakyan sa ', 'Wait for it at ') + L2(s.on)) + '</small></p>' + (w.d > 1500 ? '<p class="tiny">' + esc(t('Malayo ka pa sa rutang ito (' + fmtM(w.d) + ').', 'You are still away from this route (' + fmtM(w.d) + ').')) + '</p>' : '');
    else {
      const sc = s.scum || s.cum, left = s.names ? sc.filter((c) => c > w.s + 30).length : 0, km = w.left / 1000, sp = last.speed > 2 ? last.speed * 3.6 : SPEED[s.sm] || 15;
      const nextName = s.names ? (s.names.find((nm, i) => nm && sc[i] > w.s + 30) || '') : '';
      live = '<p class="ct-big">' + esc(fmtM(w.left)) + ' <small>' + esc(t('bago bumaba', 'to your stop')) + '</small></p><p class="ct-meta">' +
        esc((s.rail && left ? left + ' ' + t('istasyon pa', left === 1 ? 'more station' : 'more stations') + ' · ' : '') + t('mga ', 'about ') + fmtMin(km / sp * 60)) +
        (nextName && s.rail ? ' · ' + esc(t('Susunod: ', 'Next: ') + nextName) : '') + '</p>';
    }
  }
  ui.querySelector('#ct-now').innerHTML = T.done ? live : '<span class="ct-step">' + esc(t('Hakbang ', 'Step ') + (T.cur + 1) + ' / ' + n) + '</span>' +
    '<span class="cm-mode" style="--c:' + esc(T.hex[s.mode] || '#1d5aa6') + '">' + esc(L2(s.w).mode) + '</span><h4>' + esc(L2(s.w).what) + '</h4><p>' + esc(L2(s.w).detail) + '</p>' +
    (s.mode !== 'walk' ? '<p class="ct-off">' + esc(t('Bababa ka sa: ', 'You get off at: ')) + '<b>' + esc(L2(s.off)) + '</b></p>' : '') + live;
  ui.querySelector('#ct-steps').innerHTML = T.steps.map((x, k) => '<li class="' + (T.done || k < T.cur ? 'done' : k === T.cur ? 'on' : '') + '" style="--c:' + esc(T.hex[x.mode] || '#1d5aa6') + '"><b>' + esc(L2(x.w).mode) + '</b> ' + esc(L2(x.w).what) + '</li>').join('') +
    '<li class="' + (T.done ? 'done' : '') + ' end"><b>🏁</b> ' + esc(T.b) + '</li>';
  paintMe();
}
document.addEventListener('presyo:lang', () => { if (T && ui && ui.open) paint(); if (rep && rep.open) paintReport(); decorate(); });

/* ---------------- buttons on the trips ---------------- */
function decorate() {
  const o = out(); if (!o) return;
  o.querySelectorAll('.cm-share').forEach((g) => {
    const i = +((g.closest('.cm-trip') || { dataset: {} }).dataset.i) || 0;
    let go = g.parentNode.querySelector('.ct-go');
    if (!go) {
      go = el('<div class="ct-go"><button type="button" class="btn" data-ct-start></button><button type="button" class="ct-log" data-ct-log></button><button type="button" class="ct-replink" data-ct-rep></button></div>');
      g.parentNode.insertBefore(go, g);
      go.querySelector('[data-ct-start]').addEventListener('click', () => { const tr = makeTrip(i); if (tr) { start(tr); tell('start', tr); } });
      /* for a trip taken without trip mode: write it into "Mga biyahe ko" (assets/commute-log.js) with one tap */
      go.querySelector('[data-ct-log]').addEventListener('click', (e) => { const tr = makeTrip(i); if (!tr) return; tell('log', tr); e.currentTarget.dataset.done = '1'; e.currentTarget.disabled = true; decorate(); });
      go.querySelector('[data-ct-rep]').addEventListener('click', () => { const C = CM(), r = C.at && C.at(i); openReport({ kind: 'wrong-route', j: r && r.j, link: C.shareURL && C.shareURL() }); });
    }
    go.querySelector('[data-ct-start]').textContent = '▶ ' + t('Simulan ang biyahe', 'Start trip');
    const lg = go.querySelector('[data-ct-log]');
    lg.textContent = lg.dataset.done ? '✓ ' + t('Naitala sa Mga biyahe ko', 'Added to My trips') : '＋ ' + t('Itala ang biyaheng ito', 'Log this trip');
    go.querySelector('[data-ct-rep]').textContent = t('May mali sa rutang ito?', 'Something wrong with this route?');
  });
  /* one general "missing route" link under the results */
  const sec = o.closest('section');
  if (sec && !sec.querySelector('.ct-missing')) {
    const p = el('<p class="ct-missing"><button type="button" class="btn sm line"></button></p>');
    sec.appendChild(p);
    p.querySelector('button').addEventListener('click', () => openReport({ kind: 'missing-route', link: CM().shareURL ? CM().shareURL() : location.href }));
  }
  const mb = sec && sec.querySelector('.ct-missing button');
  if (mb) mb.textContent = t('May kulang o maling ruta? I-report', 'Missing or wrong route? Report it');
}
function observe() {
  const o = out(); if (!o) return;
  new MutationObserver(() => decorate()).observe(o, { childList: true });
  decorate();
  resumeOffer();
}

/* a trip that was going when the page closed or reloaded */
function resumeOffer() {
  let s = null;
  try { s = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  if (!s || s.v !== 1 || s.done || Date.now() - s.made > KEEP || !s.steps || !s.steps.length) { if (s) forget(); return; }
  const o = out(); if (!o) return;
  const sec = o.closest('section');
  banner = el('<div class="call ct-resume"><span class="i">🧭</span><div><b></b><p></p><div class="actions"><button type="button" class="btn sm" data-r="go"></button><button type="button" class="btn sm line" data-r="no"></button></div></div></div>');
  const fill = () => {
    banner.querySelector('b').textContent = t('May biyahe kang hindi pa tapos', 'You have a trip in progress');
    banner.querySelector('p').textContent = s.a + ' → ' + s.b;
    banner.querySelector('[data-r=go]').textContent = t('Ituloy ang biyahe', 'Continue the trip');
    banner.querySelector('[data-r=no]').textContent = t('Hindi na', 'No, end it');
  };
  fill(); document.addEventListener('presyo:lang', () => banner && fill());
  sec.parentNode.insertBefore(banner, sec);
  setTimeout(() => banner && banner.scrollIntoView({ block: 'center' }), 300);
  banner.querySelector('[data-r=go]').addEventListener('click', () => { banner.remove(); banner = null; start(s); });
  banner.querySelector('[data-r=no]').addEventListener('click', () => { banner.remove(); banner = null; forget(); });
}

/* ---------------- report a problem or a missing route ---------------- */
const KINDS = [
  ['wrong-route', 'Wala na o iba na ang ruta', 'The route no longer runs or has changed'],
  ['missing-route', 'May kulang na ruta', 'A route is missing'],
  ['wrong-fare', 'Mali ang pamasahe', 'The fare is wrong'],
  ['wrong-stop', 'Mali ang sakayan, babaan o lugar', 'A stop or place is wrong'],
  ['wrong-time', 'Mali ang tagal ng biyahe', 'The travel time is wrong'],
  ['other', 'Iba pa', 'Something else']
];
let rep = null, repCtx = {}, repOpened = 0, ts = null;
function tripText(ctx) {
  const C = CM();
  if (ctx.j && C.commentText) try { return C.commentText(ctx.j); } catch (e) {}
  if (ctx.trip) return ctx.trip.a + ' → ' + ctx.trip.b + '\n' + ctx.trip.steps.map((s, k) => (k + 1) + '. ' + L2(s.w).what).join('\n');
  return '';
}
function buildReport() {
  if (rep) return rep;
  rep = el(`<dialog id="c-rep" aria-labelledby="cr-h"><form class="dlg" id="cr-form" novalidate>
    <h3 id="cr-h"></h3><p class="hint" id="cr-lead"></p>
    <label class="f"><span id="cr-kind-l"></span><select class="in" id="cr-kind"></select></label>
    <label class="f"><span id="cr-route-l"></span><input class="in" id="cr-route" maxlength="160" autocomplete="off"></label>
    <label class="f"><span id="cr-msg-l"></span><textarea class="in" id="cr-msg" maxlength="1000" required></textarea></label>
    <label class="f"><span id="cr-contact-l"></span><input class="in" id="cr-contact" maxlength="100" autocomplete="email"></label>
    <div class="ct-hp" aria-hidden="true"><label>Website <input id="cr-hp" tabindex="-1" autocomplete="off"></label></div>
    <details class="ct-ctx" id="cr-ctx-w"><summary id="cr-ctx-l"></summary><pre id="cr-ctx"></pre></details>
    <div class="cf-turnstile" id="cr-ts"></div>
    <p class="err" id="cr-err" role="alert"></p><p class="ok" id="cr-ok" role="status" hidden></p>
    <div class="actions"><button class="btn" type="submit" id="cr-go"></button><button class="btn line" type="button" id="cr-x"></button></div>
  </form></dialog>`);
  document.body.appendChild(rep);
  ts = P.turnstile ? P.turnstile(rep.querySelector('#cr-ts'), { lazy: true }) : null;
  rep.querySelector('#cr-x').addEventListener('click', () => rep.close());
  rep.querySelector('#cr-kind').addEventListener('change', paintReport);
  rep.querySelector('#cr-form').addEventListener('submit', sendReport);
  rep.querySelector('#cr-msg').addEventListener('input', () => { rep.querySelector('#cr-err').textContent = ''; });
  return rep;
}
function paintReport() {
  const q = (id) => rep.querySelector('#' + id), kind = q('cr-kind').value || repCtx.kind;
  q('cr-h').textContent = t('I-report ang mali o kulang na ruta', 'Report a wrong or missing route');
  q('cr-lead').textContent = t('Babasahin namin ito at aayusin ang ruta o pamasahe kung tama. Walang account na kailangan.', "We read every report and fix the route or fare if it checks out. No account needed.");
  q('cr-kind-l').textContent = t('Ano ang mali?', "What's wrong?");
  q('cr-kind').innerHTML = KINDS.map((k) => '<option value="' + k[0] + '">' + esc(t(k[1], k[2])) + '</option>').join('');
  q('cr-kind').value = kind;
  q('cr-route-l').innerHTML = esc(kind === 'missing-route' ? t('Anong sasakyan at ruta?', 'Which vehicle and route?') : t('Aling sakay o lugar?', 'Which ride or place?')) + ' <em>(' + esc(t('opsyonal', 'optional')) + ')</em>';
  q('cr-route').placeholder = t('hal. Jeep Cubao–Divisoria via España', 'e.g. Jeep Cubao–Divisoria via España');
  q('cr-msg-l').textContent = kind === 'missing-route' ? t('Saan ito dumadaan, saan sumasakay at bumababa, at magkano?', 'Where does it go, where do you board and get off, and how much is it?') : t('Ano ang tama?', 'What is right?');
  q('cr-msg').placeholder = kind === 'missing-route' ? t('hal. Mula SM Fairview, dumadaan sa Commonwealth at Philcoa, hanggang Quiapo. ₱20.', 'e.g. From SM Fairview, along Commonwealth and Philcoa, to Quiapo. ₱20.') : t('hal. Hindi na dumadaan ang jeep sa Recto mula Nobyembre; sa Lerma na.', 'e.g. Since November the jeep no longer goes along Recto; it uses Lerma.');
  q('cr-contact-l').innerHTML = esc(t('Email o number kung puwede ka naming tanungin', 'Email or number if we may ask you about it')) + ' <em>(' + esc(t('opsyonal; kami lang ang makakakita, buburahin pagkalipas ng 90 araw', 'optional; only we see it, deleted after 90 days')) + ')</em>';
  q('cr-ctx-l').textContent = t('Kasama sa report: ang biyaheng ito', 'Sent with the report: this trip');
  q('cr-go').textContent = t('I-send ang report', 'Send the report');
  q('cr-x').textContent = t('Isara', 'Close');
}
function openReport(ctx) {
  buildReport();
  repCtx = ctx || {};
  const q = (id) => rep.querySelector('#' + id);
  q('cr-kind').value = ''; paintReport(); q('cr-kind').value = repCtx.kind || 'other'; paintReport();
  q('cr-msg').value = ''; q('cr-route').value = ''; q('cr-hp').value = '';
  q('cr-err').textContent = ''; q('cr-ok').hidden = true; q('cr-go').disabled = false; q('cr-go').hidden = false;
  const txt = tripText(repCtx); repCtx.text = txt;
  q('cr-ctx').textContent = txt; q('cr-ctx-w').hidden = !txt;
  repOpened = Date.now();
  try { rep.showModal(); } catch (e) { rep.setAttribute('open', ''); }
  if (ts) ts.prime();
}
function sendReport(e) {
  e.preventDefault();
  const q = (id) => rep.querySelector('#' + id), err = q('cr-err'), btn = q('cr-go');
  err.textContent = '';
  const msg = q('cr-msg').value.trim();
  if (msg.length < 10) { err.textContent = t('Isulat kung ano ang mali o kulang (kahit isang pangungusap).', "Write what's wrong or missing (one sentence is enough)."); q('cr-msg').focus(); return; }
  if (!P.call || !P.api) { err.textContent = t('Hindi makakonekta sa server ngayon.', "Can't reach the server right now."); return; }
  const C = CM(), A = C.at && C.at(0);
  const body = { kind: q('cr-kind').value, msg, route: q('cr-route').value.trim(), contact: q('cr-contact').value.trim(), hp: q('cr-hp').value,
    el: Date.now() - repOpened, lang: P.lang === 'en' ? 'en' : 'tl', trip: repCtx.text || '', link: repCtx.link || '',
    frm: repCtx.trip ? repCtx.trip.a : A ? A.A.name.replace(/^📍 /, '') : '', dest: repCtx.trip ? repCtx.trip.b : A ? A.B.name.replace(/^📍 /, '') : '' };
  btn.disabled = true; btn.textContent = t('Sine-send…', 'Sending…');
  const send = (token) => P.call('/api/route-report', { body: Object.assign({}, body, { token }) });
  (ts ? ts.send(send) : send('')).then(() => {
    q('cr-ok').hidden = false; q('cr-ok').textContent = t('Salamat! Natanggap namin ang report mo.', 'Thank you! We got your report.');
    btn.hidden = true; q('cr-x').textContent = t('Isara', 'Close');
  }).catch((e2) => { err.textContent = e2.message; btn.disabled = false; btn.textContent = t('I-send ang report', 'Send the report'); });
}

window.CommuteTrip = { makeTrip, start, stop, openReport, get trip() { return T; }, _onPos: onPos };
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', observe); else observe();
})();
