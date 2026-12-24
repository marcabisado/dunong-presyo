/* Commute Mo place search: a short, common name opens the place most people mean, and full names still open exactly that place.
   Runs assets/commute.js in Node with the real data and a stand-in page (no browser, no packages), so it takes a few seconds.

     node tests/commute_search_test.mjs
*/
import fs from 'fs';
import path from 'path';
import vm from 'vm';
import { fileURLToPath } from 'url';

const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const file = p => path.join(ROOT, p);

// typed name -> the place it must open (also the first suggestion)
const WANT = {
  // the names that opened the wrong place in December 2026
  'Ayala': 'Ayala (MRT-3 station)', 'MOA': 'SM Mall of Asia', 'UST': 'UST (España)', 'Ortigas': 'Ortigas (SM Megamall)', 'Divisoria': 'Divisoria (168 Mall)',
  'Cubao': 'Cubao (Gateway Mall)', 'BGC': 'BGC High Street', 'Quiapo': 'Quiapo Church', 'Makati': 'Makati (Greenbelt)', 'Fairview': 'SM Fairview',
  'Alabang': 'Alabang (bus terminal)', 'NAIA': 'NAIA Terminal 3', 'UP': 'UP Diliman', 'PUP': 'Polytechnic University of the Philippines, Manila',
  'FEU': 'Far Eastern University, Manila', 'DLSU': 'De La Salle University Manila, Manila', 'PGH': 'Philippine General Hospital', 'Antipolo': 'Antipolo Cathedral',
  'Monumento': 'Monumento (Caloocan)', 'Novaliches': 'Novaliches Bayan', 'Guadalupe': 'Guadalupe (MRT-3 station)', 'Magallanes': 'Magallanes (MRT-3 station)',
  'Pasig': 'Pasig City Hall', 'Manila': 'Manila City Hall', 'Quezon City': 'Quezon City Hall', 'Pasay': 'Taft Avenue (MRT-3 station)', 'Marikina': 'Marikina Bayan',
  'Tagaytay': 'Tagaytay City, Cavite', 'Baguio': 'Baguio City, Benguet', 'Bacoor': 'Bacoor City, Cavite', 'Dasma': 'Dasmariñas City, Cavite', 'Clark': 'SM City Clark, Pampanga',
  'Bicutan': 'SM City Bicutan, Parañaque', 'Sucat': 'SM City Sucat, Parañaque', 'Crossing': 'Shaw Boulevard (MRT-3 station)', 'PITX': 'PITX (bus terminal)',
  'Blumentritt': 'Blumentritt (LRT-1 station)', 'Valenzuela': 'Valenzuela City Hall', 'Zapote': 'Bacoor City/Zapote (bus terminal)', 'Naga': 'Naga City, Camarines Sur',
  'Parola, Cainta': 'Parola, Cainta', 'Parola Cainta': 'Parola, Cainta', 'Parola Grace Christian Fellowship': 'Parola Grace Christian Fellowship, Cainta',
  'Muñoz': 'Muñoz Market, Quezon City', 'GenSan': 'General Santos City, South Cotabato', 'Legazpi City': 'Legazpi City, Albay', 'El Nido': 'El Nido, Palawan', 'Coron': 'Coron, Palawan',
  'Montalban': 'Rodriguez, Rizal', 'Montalban, Rizal': 'Rodriguez, Rizal', 'Santo Tomas, Batangas': 'Sto. Tomas City, Batangas',
  // these were right before and must stay right
  'SM North': 'SM North EDSA', 'Trinoma': 'Trinoma', 'Intramuros': 'Intramuros', 'Boni': 'Boni (MRT-3 station)', 'Recto': 'Recto (LRT-2 station)',
  // small letters, no accent, no space
  'moa': 'SM Mall of Asia', 'ust': 'UST (España)', 'Las Pinas': 'Las Piñas City Hall', 'smnorth': 'SM North EDSA', ' ayala ': 'Ayala (MRT-3 station)',
  // half-typed names
  'cub': 'Cubao (Gateway Mall)', 'intra': 'Intramuros', 'monum': 'Monumento (Caloocan)',
  // the suggestion as it is written in the list
  'MOA (SM Mall of Asia)': 'SM Mall of Asia',
  // a longer name wins over a short one, far places open when they are what was typed
  'Moalboal': 'Moalboal, Cebu', 'Ayala - McKinley Stadium': 'Ayala - McKinley Stadium UV Station, Taguig', 'Ayala Alabang': 'Ayala Alabang, Muntinlupa',
  'Antipolo Cathedral': 'Antipolo Cathedral', 'Makati City Hall': 'Makati City Hall, Makati', 'SM Megamall': 'Ortigas (SM Megamall)', 'SM Manila': 'SM City Manila, Manila',
};
// found when the person presses Enter; the browser hides the suggestion because the letters are not in it
const NOT_SHOWN = ['smnorth', 'MOA (SM Mall of Asia)', 'Montalban, Rizal', 'Santo Tomas, Batangas'];
// what is typed -> words the first suggestions must include (stores and streets from the 300,000 extra places)
const HAS = { 'Ministop Aurora': /ministop.*aurora/i, 'Jollibee Cubao': /jollibee.*cubao/i, 'Kalentong Market': /^Kalentong Market/ };

// two names typed together: the place that fits one name and is closest to a place that fits the other
const NEAR = { 'FEU Morayta': /^Far Eastern University, Manila$/, 'East Avenue PSA': /^PSA (Headquarters|CRS Building), Quezon City$/, 'PSA East Ave': /^PSA (Headquarters|CRS Building), Quezon City$/,
  'PSA sa East Avenue': /^PSA (Headquarters|CRS Building), Quezon City$/, 'PSA': /^PSA (Headquarters|CRS Building), Quezon City$/, 'Cubao Jollibee': /^Jollibee.*, Quezon City$/,
  'Jollibee malapit sa PGH': /^Jollibee, .*, Manila$/, 'FEU Morayta campus': /^Far Eastern University, Manila$/, 'NBI UN Avenue': /^nbi.*un ave/i, 'St': /^St\. /, 'Salinas 2, Bacoor': /^Salinas II, Bacoor City$/, 'asdfgh qwerty': null };
// ---------- a stand-in page ----------
const any = () => new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => '' : k === Symbol.iterator ? function* () {} : k === 'then' ? undefined : any(), set: () => true, apply: () => any(), construct: () => any() });
const els = {};
const el = id => els[id] || (els[id] = { id, value: '', innerHTML: '', textContent: '', hidden: false, checked: false, dataset: {}, style: {}, on: {}, classList: any(),
  addEventListener(k, f) { this.on[k] = f; }, querySelectorAll: () => [], querySelector: () => null, setAttribute() {}, getAttribute: () => null, append() {}, closest: () => null });
const document = { getElementById: id => id === 'c-map' ? null : el(id), querySelectorAll: () => [], querySelector: () => null, addEventListener() {}, dispatchEvent() {}, createElement: () => any(), documentElement: { lang: 'tl', dataset: {} }, body: any(), hidden: false };
const store = { getItem: () => null, setItem() {}, removeItem() {} };
const ctx = { document, console, URL, URLSearchParams, setTimeout, clearTimeout, setInterval: () => 0, clearInterval() {}, AbortController, TextDecoder, Blob, performance, localStorage: store, sessionStorage: store,
  navigator: { userAgent: 'node', onLine: true }, location: { search: '', pathname: '/commute/', origin: 'http://test', href: 'http://test/commute/' }, history: any(), CustomEvent: class {}, Event: class {},
  matchMedia: () => ({ matches: false, addEventListener() {} }), requestAnimationFrame: f => setTimeout(f, 0), COMMUTE_NOLOAD: true,
  fetch: async u => { const f = file(String(u).split('?')[0]); if (!fs.existsSync(f)) throw new Error('no file ' + u); return { ok: true, json: async () => JSON.parse(fs.readFileSync(f, 'utf8')) }; } };
ctx.window = ctx; ctx.self = ctx; ctx.globalThis = ctx; ctx.addEventListener = () => {};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(file('assets/commute.js'), 'utf8'), ctx, { filename: 'commute.js' });
const C = ctx.CommuteMo, data = p => JSON.parse(fs.readFileSync(file('data/commute/' + p), 'utf8'));
C.build(data('jeepney-routes.json'), data('osm-routes.json'), data('places.json'), data('extra-routes.json'));
C.addTowns(data('towns.json'));

const bad = [];
const unesc = s => s.replace(/&quot;/g, '"').replace(/&#0?39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const options = () => [...el('c-places').innerHTML.matchAll(/<option value="([^"]*)"(?: label="([^"]*)")?>/g)].map(m => [unesc(m[1]), unesc(m[2] || '')]);
const all = options().map(o => o[0]);
async function type(q) {
  el('c-from').value = q; el('c-places').dataset.all = ''; el('c-places').innerHTML = '';
  await C.more.load(q); el('c-from').on.input();
  for (let i = 0; i < 100 && el('c-places').dataset.all !== '0'; i++) await new Promise(r => setTimeout(r, 20));
  return options();
}
if (all.length < 10000) bad.push(`only ${all.length} places in the main list`);

// every short name points at a place that is in the main list
for (const [n, to] of C.nicks.values()) if (!all.includes(to)) bad.push(`short name "${n}": there is no place called "${to}"`);
// full names, exactly as listed, open that same place (short names that are also a listed name are the only exception)
let same = 0;
for (const n of all.filter((n, i) => i % 7 === 0)) {
  const f = C.find(n); if (f && f[0].toLowerCase() === n.toLowerCase()) same++; else if (!C.nicks.has(C.fold(n))) bad.push(`full name "${n}" opens "${f && f[0]}"`);
}
for (const [q, want] of Object.entries(WANT)) {
  const op = await type(q), f = C.find(q);
  if (!f || f[0] !== want) bad.push(`"${q}" opens "${f && f[0]}", not "${want}"`);
  const first = op[0] && C.find(op[0][0]);
  if (!first || first[0] !== want) bad.push(`"${q}": the first suggestion is "${op[0] && op[0][0]}", not "${want}"`);
  // browsers hide a suggestion that does not contain what was typed
  else if (!NOT_SHOWN.includes(q) && !op[0].some(x => x.toLowerCase().includes(q.trim().toLowerCase()))) bad.push(`"${q}": the browser would hide "${op[0][0]}"`);
}
for (const [q, re] of Object.entries(HAS)) { const op = await type(q); if (!op.slice(0, 5).some(o => re.test(o[0]))) bad.push(`"${q}": first suggestions are ${op.slice(0, 5).map(o => o[0]).join(' | ')}`); }

for (const [q, re] of Object.entries(NEAR)) { const op = await type(q), f = C.find(q);
  if (re ? !f || !re.test(f[0]) : f) bad.push(`"${q}" opens "${f && f[0]}"`);
  else if (re && (!op[0] || op[0][0] !== f[0] || !op[0].some(x => x.toLowerCase().includes(q.toLowerCase())))) bad.push(`"${q}": the first suggestion is "${op[0] && op[0].join(' / ')}", not "${f[0]}"`); }

// a guessed place is asked about on the map before it is used, and so is a name many places share; a short name, a full name or a one-of-a-kind name is not
for (const [q, want] of Object.entries({ 'FEU Morayta': true, 'East Avenue PSA': true, 'FEU Morayta campus': true, 'Jollibee Cubao': true, 'Jollibee': true, 'Mercury Drug': true, 'PSA': false, 'FEU': false, 'SM North EDSA': false, 'Quiapo Church': false, 'MOA': false })) {
  await type(q); C.find(q); if (!!C.guessed() !== want) bad.push(`"${q}" ${want ? 'should' : 'should not'} be asked about on the map`); }

// a bus with a timetable: the next departure you can catch (be there 15 minutes before), none after the last one or on a day off
{ const S = data('extra-routes.json').sched['Alabang Town Center–Market Market P2P']['Market Market Transport Hub'], w = (d, h, m) => Date.UTC(2026, 11, d, h, m) / 60000;
  const cases = [[w(23, 19, 20), w(23, 19, 45)], [w(23, 19, 31), null], [w(23, 6, 0), w(23, 7, 15)], [w(23, 7, 1), w(23, 9, 45)], [w(26, 12, 0), w(26, 12, 15)], [w(27, 10, 0), null]];
  for (const [at, want] of cases) if (C.nextDep(S, at) !== want) bad.push(`timetable: at ${new Date(at * 60000).toISOString()} the next bus is ${C.nextDep(S, at)}, not ${want}`); }

// P2P buses with a timetable for each group of days, and those with only their hours: planned trips never use one that is not running
{ const x = data('extra-routes.json').sched, w = (d, h, m) => Date.UTC(2026, 11, d, h, m) / 60000, S = x['One Ayala–Sierra Valley Cainta P2P']['One Ayala'];   // Dec 17, 2026 is a Thursday
  for (const [at, want] of [[w(17, 19, 40), w(17, 20, 0)], [w(18, 19, 40), null], [w(18, 19, 10), w(18, 19, 30)], [w(19, 8, 0), null]]) if (C.nextDep(S, at) !== want) bad.push(`Cainta P2P timetable: ${C.nextDep(S, at)} is not ${want}`);
  if (C.nextDep(x['Clark–NAIA P2P (northbound)']['NAIA Terminal 3'], w(17, 23, 0)) !== w(18, 0, 0)) bad.push('the midnight bus to Clark is missed at 11 PM');
  const P = (lat, lng) => ({ lat, lng }), T = { ayala: P(14.5503, 121.0282), nuvali: P(14.2365, 121.0555), cainta: P(14.5821, 121.1323), imus: P(14.3712, 120.9396), nomo: P(14.4111, 120.9786), clark: P(15.1881, 120.5482), t3: P(14.52, 121.0148) };
  let used = 0; for (const [a, b] of [['ayala', 'nuvali'], ['nuvali', 'ayala'], ['ayala', 'cainta'], ['imus', 'ayala'], ['t3', 'clark']]) for (const at of [w(17, 9, 0), w(17, 14, 40), w(17, 18, 0), w(17, 22, 30), w(19, 10, 0), w(20, 10, 0)]) for (const when of at === w(17, 14, 40) ? ['dep', 'arr'] : ['dep']) {
    const r = C.timePlan(T[a], T[b], { disc: false, at, when, tr: C.trafficAt(at) }).res; if (!r.length) bad.push(`no trip ${a} to ${b} at ${new Date(at * 60000).toISOString()} (${when})`);
    for (const { j } of r) for (const l of j.legs) { const R = l.route != null && C.routes[l.route]; if (!R || !R.sch || R.mode !== 'p2p') continue; used++;
      const D = C.schOn(R.sch, l.dep != null ? l.dep : l.at); if (!D) bad.push(`${R.name} is offered on a day it does not run (${a} to ${b})`);
      else if (D.t ? l.dep == null || l.dep < l.at : D.h && ((l.at % 1440) < D.h[0])) bad.push(`${R.name} is offered outside its hours (${a} to ${b})`); } }
  if (used < 10) bad.push(`only ${used} timetabled P2P rides were planned`); console.log('timetabled P2P rides checked:', used); }

// towns that were pinned in the wrong place, some in another province (tools/commute/towns_osm.py), and towns that were missing: within 3 km of the real town centre
for (const [n, la, lo] of [['Rodriguez, Rizal', 14.7294, 121.1424], ['Samal, Bataan', 14.768, 120.543], ['Zamboanga City, Zamboanga del Sur', 6.910, 122.074], ['Davao City, Davao del Sur', 7.073, 125.613],
  ['Sto. Tomas City, Batangas', 14.108, 121.141], ['Camiling, Tarlac', 15.687, 120.413], ['Koronadal City, South Cotabato', 6.503, 124.847], ['Bamban, Tarlac', 15.274, 120.567], ['Legazpi City, Albay', 13.139, 123.735], ['El Nido, Palawan', 11.180, 119.392], ['Pagadian City, Zamboanga del Sur', 7.827, 123.436], ['General Santos City, South Cotabato', 6.113, 125.172], ['Dinalungan, Aurora', 16.140, 121.958]]) {
  const f = C.find(n), d = f && Math.hypot((f[1].lat - la) * 111.2, (f[1].lng - lo) * 111.2 * Math.cos(la * Math.PI / 180));
  if (!f || f[0] !== n || d > 3) bad.push(`${n} is ${f ? d.toFixed(1) + ' km from its town centre (' + f[0] + ')' : 'not found'}`); }

// routes whose pieces were out of order (tools/commute/fixorder.py): no bus arrives at its last town and then jumps back to one it passed
for (const [n, town] of [['PITX–Ormoc City (outbound)', 'Ormoc City, Leyte'], ['PITX–Tacloban City (outbound)', 'Tacloban City, Leyte']]) {
  const r = C.routes.find(r => r.name === n), e = r && C.stops[r.s.at(-1)], t = C.find(town);
  if (!r || C.hav(e, t[1]) > 5) bad.push(`${n} ends ${r ? C.hav(e, t[1]).toFixed(0) + ' km from ' + town : 'nowhere'}`); }
// direct jeeps told by a commuter: first choice both ways
for (const [a, b, name] of [['Floridablanca, Pampanga', 'Porac, Pampanga', 'Floridablanca–Porac'], ['Porac, Pampanga', 'Floridablanca, Pampanga', 'Floridablanca–Porac'],
  ['Porac, Pampanga', 'Dinalupihan, Bataan', 'Porac–Dinalupihan'], ['Dinalupihan, Bataan', 'Porac, Pampanga', 'Porac–Dinalupihan']]) {
  const r = C.plan(C.find(a)[1], C.find(b)[1], { disc: false, tr: 'mod' })[0], rides = r ? r.j.legs.filter(l => l.route != null).map(l => C.routes[l.route].name) : [];
  if (rides.join() !== name) bad.push(`${a} to ${b} rides ${rides.join(' > ') || 'nothing'}, not the direct jeep`); }
// long hops have the length of their road (tools/commute/realkm.py): Balanga to Baguio is about 236 km
{ const r = C.routes.find(r => r.name === 'Balanga–Baguio via Tarlac'), L = r && Math.abs(r.cum.at(-1)); if (!r || L < 225 || L > 250) bad.push('Balanga–Baguio is ' + (r ? L.toFixed(0) : 'missing') + ' km, not about 236'); }

// "Pinakamabilis" is on the trip with the shortest time shown, whatever the planner puts first (Pandacan to Paco: a quicker 1 km jeep ride sits second)
{ const shown = m => Math.round(m / 5) * 5 || 5; let moved = 0;
  for (const [a, b] of [['Pandacan', 'Paco'], ['Cubao', 'Makati'], ['BGC', 'Makati'], ['Fairview', 'Cubao'], ['Alabang', 'Monumento'], ['Pasig', 'Quiapo']])
    for (const pref of ['fast', 'cheap', 'few', 'walk']) {
      const A = C.find(a), B = C.find(b), L = C.plan(A[1], B[1], { disc: false, tr: 'mod', pref }), f = L.filter(r => r.tags.includes('fast')), q = Math.min(...L.map(r => r.j.min));
      if (f.length !== 1 || shown(f[0].j.min) !== shown(q) || f[0] !== L.find(r => shown(r.j.min) === shown(q))) bad.push(`${a} to ${b} (${pref}): "Pinakamabilis" is on ${f.map(r => Math.round(r.j.min))} min, the quickest is ${Math.round(q)} min`);
      if (L.some((r, i) => r.tags.includes('best') && (i || pref !== 'fast' || r.tags.includes('fast')))) bad.push(`${a} to ${b} (${pref}): "Mungkahi" is on the wrong trip`);
      if (pref === 'fast' && f[0] !== L[0]) moved++; }
  if (!moved) bad.push('none of the sample trips has its quickest trip below the first one, so the label rule was not tested'); }

console.log(bad.length ? bad.join('\n') : `OK: ${Object.keys(WANT).length} typed names open the right place, ${Object.keys(NEAR).length} two-name searches open a place nearby, ${same} full names open themselves, ${C.nicks.size} short names checked`);
process.exit(bad.length ? 1 : 0);
