/* Commute Mo ride shapes: a bus on SLEX or NLEX is drawn along the expressway (not the service road beside it), a provincial bus
   along the national highway, and a jeep in a city outside the street map along its streets.
   Runs assets/commute.js in Node with the real data (no browser, no packages).

     node tests/commute_xway_test.mjs
*/
import fs from 'fs';
import path from 'path';
import vm from 'vm';
import { fileURLToPath } from 'url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const file = p => path.join(ROOT, p);
const any = () => new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => '' : any(), apply: () => any(), construct: () => any() });
const document = { getElementById: () => any(), querySelectorAll: () => [], querySelector: () => null, addEventListener() {}, dispatchEvent() {}, createElement: () => any(), documentElement: { lang: 'tl', dataset: {} }, body: any() };
const store = { getItem: () => null, setItem() {}, removeItem() {} };
let fetched = 0, rides = 0, streets = 0;
const ctx = { document, console, URL, URLSearchParams, setTimeout, clearTimeout, setInterval: () => 0, clearInterval() {}, AbortController, TextDecoder, Blob, performance, localStorage: store, sessionStorage: store,
  navigator: { userAgent: 'node', onLine: true }, location: { search: '', pathname: '/commute/', origin: 'http://test', href: 'http://test/commute/' }, history: any(), CustomEvent: class {}, Event: class {},
  matchMedia: () => ({ matches: false, addEventListener() {} }), requestAnimationFrame: f => setTimeout(f, 0), COMMUTE_NOLOAD: true,
  fetch: async u => { const f = file(String(u).split('?')[0]); if (String(u).includes('expressways')) fetched++; if (String(u).includes('/rides/')) rides++; if (String(u).includes('/roads/')) streets++; if (!fs.existsSync(f)) return { ok: false }; return { ok: true, json: async () => JSON.parse(fs.readFileSync(f, 'utf8')) }; } };
ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx; ctx.addEventListener = () => {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(file('assets/commute.js'), 'utf8'), ctx, { filename: 'commute.js' });
const R = ctx.CommuteMo.ROADS, bad = [];
const km = (a, b) => { const p = Math.PI / 180, x = (b[1] - a[1]) * p * Math.cos((a[0] + b[0]) / 2 * p), y = (b[0] - a[0]) * p; return 6371 * Math.hypot(x, y); };
const len = q => q.reduce((s, p, i) => i ? s + km(q[i - 1], p) : 0, 0);

// SLEX southbound between Magallanes and Bicutan, and NLEX northbound past Bocaue: points of real bus routes
const SLEX = [[14.5317, 121.02146], [14.52835, 121.02316], [14.52516, 121.02545], [14.52212, 121.02723], [14.51815, 121.02938]];
const NLEX = [[14.88466, 120.8357], [14.90084, 120.82369], [14.91872, 120.808]];
for (const [name, pts] of [['SLEX', SLEX], ['NLEX', NLEX]]) {
  const t = await R.trace(pts, pts.map(() => 1)), straight = len(pts), got = len(t.pts);
  if (t.n !== pts.length - 1) bad.push(`${name}: ${t.n} of ${pts.length - 1} gaps were drawn on the expressway`);
  if (got < straight || got > straight * 1.05) bad.push(`${name}: the traced line is ${got.toFixed(2)} km for ${straight.toFixed(2)} km of straight lines`);
  if (t.at.length !== pts.length || t.at.at(-1) !== t.pts.length - 1) bad.push(`${name}: the stops are not placed along the new line`);
}
// the long gaps of a provincial bus (points 2 km apart, not marked) are drawn too when both points sit on the expressway
{ const t = await R.trace([NLEX[0], NLEX[2]], null); if (t.n !== 1 || t.pts.length < 4) bad.push('a long gap on NLEX with unmarked points stayed straight'); }
// 35 m to the side is the service road: not the expressway, even for a marked point
{ const side = SLEX.slice(0, 2).map(p => [p[0] + 0.00014, p[1] + 0.0003]), r = await R.xroute(side[0], side[1], 15, 15, 5000); if (r) bad.push('a point 35 m beside SLEX was taken as on it'); }
// the wrong way down a one-way carriageway is not a short path
{ const r = await R.xroute(SLEX[1], SLEX[0], 15, 15, 1500); if (r && r.m < 1500) bad.push('SLEX was followed against its direction'); }
// outside Luzon nothing is fetched or traced on an expressway
{ const n = fetched, t = await R.trace([[10.30, 123.89], [10.33, 123.91]], [1, 1]); if (t.n || fetched !== n) bad.push('a ride in Cebu tried the Luzon expressway map'); }
if (fetched !== 1) bad.push(`the expressway map was fetched ${fetched} times, not once`);
// The ride map (data/commute/rides/): a provincial bus up the mountain road to Baguio, a bus in Samar, a jeep in Cebu City.
// The road is longer than the straight lines (it winds), every gap is drawn, and the street map is not touched.
{ const before = streets;
  for (const [name, pts, least] of [['Baguio', [[16.26434, 120.49324], [16.2795, 120.48909], [16.29233, 120.47935], [16.30814, 120.47141]], 1.02],
      ['Samar', [[11.52221, 125.02716], [11.53661, 125.02055], [11.55085, 125.01717]], 1],
      ['Cebu City', [[10.29821, 123.88778], [10.2962, 123.89069], [10.29432, 123.89314], [10.29557, 123.89691]], 1]]) {
    const t = await R.trace(pts, null), straight = len(pts), got = len(t.pts);
    if (t.n !== pts.length - 1) bad.push(`${name}: ${t.n} of ${pts.length - 1} gaps were drawn on the ride map`);
    if (got < straight * least || got > straight * 2) bad.push(`${name}: the traced line is ${got.toFixed(2)} km for ${straight.toFixed(2)} km of straight lines`);
  }
  if (!rides) bad.push('the ride map was never fetched');
  if (streets !== before + 1 && streets !== before) bad.push(`rides outside the street map fetched ${streets - before} street files`); }
// stretches over 3 km between two points (data/commute/longgaps.json): Tarlac to Baguio, 103 km as the crow flies, follows the road;
// a sea crossing (Batangas to Calapan) keeps its straight line, and so does a pair that is no route
{ const t = await R.trace([[15.4802, 120.5979], [16.4089, 120.6006]], null), got = len(t.pts);
  if (t.n !== 1 || t.pts.length < 100 || got < 110 || got > 160) bad.push(`Tarlac to Baguio: ${t.n} gaps drawn, ${t.pts.length} points, ${got.toFixed(0)} km`);
  for (let k = 1; k < t.pts.length - 1; k++) if (km(t.pts[k - 1], t.pts[k]) > 8) { bad.push('Tarlac to Baguio: the line jumps ' + km(t.pts[k - 1], t.pts[k]).toFixed(0) + ' km'); break; }
  const sea = await R.trace([[13.7538, 121.0423], [13.4297, 121.1964]], null); if (sea.n) bad.push('the sea crossing to Calapan was drawn on a road');
  const G = JSON.parse(fs.readFileSync(file('data/commute/longgaps.json'), 'utf8')).g, kb = fs.statSync(file('data/commute/longgaps.json')).size / 1000;
  if (Object.keys(G).length < 300) bad.push('longgaps.json holds only ' + Object.keys(G).length + ' stretches'); if (kb > 150) bad.push(`longgaps.json is ${Math.round(kb)} KB (keep it under 150)`); }
// walking never uses the ride map (it has no footpaths): a walk in Cebu City finds no street map and gets no path
{ const n = rides, r = await R.route({ lat: 10.29821, lng: 123.88778 }, { lat: 10.2962, lng: 123.89069 }, 'walk'); if (r || rides !== n) bad.push('a walk was routed on the ride map'); }
const size = fs.statSync(file('data/commute/expressways.json')).size;
if (size > 120000) bad.push(`data/commute/expressways.json is ${size} bytes (keep it under 120 KB)`);

console.log(bad.length ? bad.join('\n') : `OK: SLEX and NLEX rides follow the expressway, the service road and the wrong direction do not (${Math.round(size / 1000)} KB map, fetched once); Tarlac to Baguio follows its long stretch; Baguio, Samar and Cebu City rides follow the ride map (${rides} files)`);
process.exit(bad.length ? 1 : 0);
