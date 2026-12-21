/* Commute Mo: live traffic (TomTom), used only to time road rides that start within the hour.
   The report server (presyo-api.dunong.org/api/traffic/z/x/y) fetches TomTom's traffic flow map tiles and keeps each one
   for 10 minutes, so everyone planning a trip on the same roads shares one copy. This file reads those tiles in the phone
   and finds, for each ride, how fast traffic is moving compared with an empty road (1 = free flow, 0.3 = crawling).
   No data (no key yet, over the daily allowance, outside the area, offline) → null, and the planner keeps its own
   light / moderate / heavy estimate for the hour. */
(() => {
'use strict';
const P = window.PRESYO || {};
const API = P.api || 'https://presyo-api.dunong.org';
const Z = 12, EXT = 4096, CELL = 64, MAXT = 16, TTL = 9 * 60e3;   // tiles: zoom 12 (about 9.5 km across); cells of about 150 m
const TILES = new Map();   // "x/y" → {at, segs: Map(cell → [segments])} or {at, none: true}
const PEND = new Map();

// ---------- Mapbox vector tile (protobuf) reader: only what the traffic layer needs ----------
function pbf(buf) {
  let p = 0;
  const b = buf;
  const vint = () => { let v = 0, s = 0, c; do { c = b[p++]; v += (c & 0x7f) * 2 ** s; s += 7; } while (c >= 0x80); return v; };
  const fields = (end, f) => { while (p < end) { const k = vint(), n = k >>> 3, w = k & 7; const st = p;
    if (w === 0) { const v = vint(); f(n, w, v, st); }
    else if (w === 1) { p += 8; f(n, w, null, st); }
    else if (w === 2) { const len = vint(), s0 = p; p += len; f(n, w, [s0, s0 + len], st); }
    else if (w === 5) { p += 4; f(n, w, null, st); }
    else throw new Error('wire ' + w); } };
  const packed = ([s, e]) => { const o = [], q = p; p = s; while (p < e) o.push(vint()); p = q; return o; };
  const text = ([s, e]) => new TextDecoder().decode(b.subarray(s, e));
  const dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  const layers = [];
  fields(b.length, (n, w, v) => {
    if (n !== 3 || w !== 2) return;
    const L = { name: '', keys: [], vals: [], feats: [], extent: EXT };
    const q = p; p = v[0];
    fields(v[1], (n2, w2, v2) => {
      if (n2 === 1) L.name = text(v2);
      else if (n2 === 3) L.keys.push(text(v2));
      else if (n2 === 5) L.extent = v2;
      else if (n2 === 4) { let val = null; const q2 = p; p = v2[0];
        fields(v2[1], (n3, w3, v3, st) => {
          if (n3 === 1) val = text(v3);
          else if (n3 === 2) val = dv.getFloat32(st, true);
          else if (n3 === 3) val = dv.getFloat64(st, true);
          else if (n3 === 4 || n3 === 5) val = v3;
          else if (n3 === 6) val = (v3 % 2 ? -(v3 + 1) : v3) / 2;
          else if (n3 === 7) val = !!v3; });
        p = q2; L.vals.push(val); }
      else if (n2 === 2) { const F = { tags: [], geom: [], type: 0 }; const q2 = p; p = v2[0];
        fields(v2[1], (n3, w3, v3) => { if (n3 === 2) F.tags = packed(v3); else if (n3 === 3) F.type = v3; else if (n3 === 4) F.geom = packed(v3); });
        p = q2; L.feats.push(F); }
    });
    p = q; layers.push(L);
  });
  return layers;
}
// line geometry → arrays of [x, y] in tile units
function lines(g) {
  const out = []; let x = 0, y = 0, i = 0, cur = null;
  const zz = n => (n >>> 1) ^ -(n & 1);
  while (i < g.length) {
    const c = g[i++], id = c & 7, cnt = c >>> 3;
    if (id === 7) { continue; }
    for (let k = 0; k < cnt; k++) {
      x += zz(g[i++]); y += zz(g[i++]);
      if (id === 1) { cur = [[x, y]]; out.push(cur); } else if (cur) cur.push([x, y]);
    }
  }
  return out.filter(l => l.length > 1);
}
// main roads count more than side streets when two run side by side
const RANK = { motorway: 0, motorway_link: 1, trunk: 0, trunk_link: 1, primary: 0, primary_link: 1, secondary: 1, secondary_link: 1, tertiary: 2, tertiary_link: 2, street: 3, service: 4, track: 5,
  'Motorway': 0, 'International road': 0, 'Major road': 0, 'Secondary road': 1, 'Connecting road': 1, 'Major local road': 2, 'Local road': 3, 'Minor local road': 3, 'Non public road': 5, 'Parking road': 5 };
// one tile → segments in world units at zoom Z, filed by cell
function index(buf, tx, ty) {
  const segs = new Map();
  for (const L of pbf(buf)) {
    if (!/traffic|flow/i.test(L.name)) continue;
    const sc = EXT / (L.extent || EXT);
    for (const F of L.feats) {
      if (F.type !== 2) continue;
      const t = {};
      for (let k = 0; k + 1 < F.tags.length; k += 2) t[L.keys[F.tags[k]]] = L.vals[F.tags[k + 1]];
      let r = t.relative_speed ?? t.traffic_level;
      if (t.road_closure) r = 0.05;
      if (typeof r !== 'number' || !(r >= 0)) continue;
      r = Math.min(1, r);
      const rank = RANK[t.road_category ?? t.road_type] ?? 3;
      if (rank >= 5) continue;
      for (const ln of lines(F.geom)) for (let k = 1; k < ln.length; k++) {
        const ax = tx * EXT + ln[k - 1][0] * sc, ay = ty * EXT + ln[k - 1][1] * sc, bx = tx * EXT + ln[k][0] * sc, by = ty * EXT + ln[k][1] * sc;
        const len = Math.hypot(bx - ax, by - ay); if (len < 0.5) continue;
        const s = { ax, ay, bx, by, len, ux: (bx - ax) / len, uy: (by - ay) / len, r, rank };
        // file the segment under every cell it crosses
        const n = Math.ceil(len / (CELL / 2));
        const seen = new Set();
        for (let j = 0; j <= n; j++) { const cx = Math.floor((ax + (bx - ax) * j / n) / CELL), cy = Math.floor((ay + (by - ay) * j / n) / CELL), key = cx + ',' + cy;
          if (seen.has(key)) continue; seen.add(key); if (!segs.has(key)) segs.set(key, []); segs.get(key).push(s); }
      }
    }
  }
  return segs;
}
// ---------- tiles ----------
const W = EXT * 2 ** Z;
const wx = lng => (lng + 180) / 360 * W;
const wy = lat => { const s = Math.sin(lat * Math.PI / 180); return (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * W; };
const tileOf = (x, y) => [Math.floor(x / EXT), Math.floor(y / EXT)];
async function getTile(tx, ty) {
  const k = tx + '/' + ty, have = TILES.get(k);
  if (have && Date.now() - have.at < TTL) return have;
  if (PEND.has(k)) return PEND.get(k);
  const pr = (async () => {
    let T = { at: Date.now(), none: true };
    try {
      const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 6000);
      const r = await fetch(`${API}/api/traffic/${Z}/${tx}/${ty}`, { signal: ctl.signal }).finally(() => clearTimeout(tm));
      if (r.status === 200) { const buf = new Uint8Array(await r.arrayBuffer()); T = { at: Date.now(), segs: index(buf, tx, ty) }; }
    } catch (e) { T = { at: Date.now() - TTL + 60e3, none: true }; }   // network trouble: try again in a minute
    TILES.set(k, T); PEND.delete(k); return T;
  })();
  PEND.set(k, pr); return pr;
}
// the tiles a ride passes through (points as [lat, lng])
function tilesOf(pts) {
  const out = new Set();
  for (let i = 0; i < pts.length; i++) {
    const x = wx(pts[i][1]), y = wy(pts[i][0]);
    out.add(tileOf(x, y).join('/'));
    if (i) { const x0 = wx(pts[i - 1][1]), y0 = wy(pts[i - 1][0]), n = Math.ceil(Math.hypot(x - x0, y - y0) / (EXT / 2));
      for (let j = 1; j < n; j++) out.add(tileOf(x0 + (x - x0) * j / n, y0 + (y - y0) * j / n).join('/')); }
  }
  return [...out];
}
// Load the tiles for these rides (each a list of [lat, lng]); resolves to how many tiles have traffic.
// Rides are taken in order, so the first trips' roads are fetched first if there are too many tiles.
async function load(rides) {
  const want = [];
  for (const pts of rides) { if (!pts || pts.length < 2) continue; for (const k of tilesOf(pts)) if (!want.includes(k)) want.push(k); if (want.length >= MAXT) break; }
  const got = await Promise.all(want.slice(0, MAXT).map(k => { const [x, y] = k.split('/').map(Number); return getTile(x, y); }));
  return got.filter(T => T && T.segs && T.segs.size).length;
}
// ---------- one ride ----------
const STEP = 32, NEAR = 26;   // sample about every 75 m; a road counts within about 60 m (stop-to-stop lines cut corners)
function best(x, y, ux, uy) {
  const [tx, ty] = tileOf(x, y), T = TILES.get(tx + '/' + ty);
  if (!T || !T.segs || Date.now() - T.at > TTL * 1.5) return undefined;   // undefined: no data here at all
  const cx = Math.floor(x / CELL), cy = Math.floor(y / CELL);
  let pick = null, ps = 1e9;
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const L = T.segs.get((cx + i) + ',' + (cy + j)); if (!L) continue;
    for (const s of L) {
      const dot = s.ux * ux + s.uy * uy; if (Math.abs(dot) < 0.75) continue;   // roughly the same direction (cross streets skipped)
      const t = Math.max(0, Math.min(s.len, (x - s.ax) * s.ux + (y - s.ay) * s.uy)), d = Math.hypot(s.ax + s.ux * t - x, s.ay + s.uy * t - y);
      if (d > NEAR) continue;
      // the side going our way first (two-way roads have one line per side), then the nearer and more major road
      const score = d + (dot < 0 ? 14 : 0) + s.rank * 4;
      if (score < ps) { ps = score; pick = s; }
    }
  }
  return pick;
}
// How a ride's road is moving now: {r: speed vs empty road (time-weighted), f: share of the ride with data}, or null.
function leg(pts) {
  if (!pts || pts.length < 2) return null;
  let tot = 0, cov = 0, slow = 0, seen = false;
  for (let i = 1; i < pts.length; i++) {
    const x0 = wx(pts[i - 1][1]), y0 = wy(pts[i - 1][0]), x1 = wx(pts[i][1]), y1 = wy(pts[i][0]), len = Math.hypot(x1 - x0, y1 - y0);
    if (len < 1) continue;
    const ux = (x1 - x0) / len, uy = (y1 - y0) / len, n = Math.max(1, Math.round(len / STEP)), part = len / n;
    for (let j = 0; j < n; j++) {
      const s = best(x0 + (x1 - x0) * (j + 0.5) / n, y0 + (y1 - y0) * (j + 0.5) / n, ux, uy);
      tot += part; if (s === undefined) continue; seen = true;
      if (s) { cov += part; slow += part / Math.max(0.08, s.r); }
    }
  }
  if (!seen || !tot || cov / tot < 0.3) return null;
  return { r: cov / slow, f: cov / tot };
}
// Minutes for a ride from live traffic, given the planner's minutes for the same ride in light, moderate and heavy
// traffic and for the hour (est). Road at 85% or more of free flow → light; 60% → moderate; 35% → heavy; slower than
// that takes longer still (up to 1.6 × heavy). The part of the ride with no data keeps the estimate for the hour.
function minutes(pts, tL, tM, tH, est) {
  const g = leg(pts); if (!g) return null;
  const r = g.r;
  const live = r >= 0.85 ? tL : r >= 0.6 ? tM + (tL - tM) * (r - 0.6) / 0.25 : r >= 0.35 ? tH + (tM - tH) * (r - 0.35) / 0.25 : Math.min(tH * 1.6, tH * Math.sqrt(0.35 / Math.max(r, 0.05)));
  return { min: g.f * live + (1 - g.f) * est, r, f: g.f };
}
// the traffic level a ratio reads as (for the highlighted bar)
const level = r => r >= 0.75 ? 'light' : r >= 0.48 ? 'mod' : 'heavy';
window.CommuteTraffic = { load, leg, minutes, level, tilesOf, index, _tiles: TILES, Z };
})();
