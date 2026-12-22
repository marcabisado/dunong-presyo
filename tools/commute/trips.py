# Precomputes popular trips and fare tables for the Commute Mo guide pages (data/commute/trips.json).
# Runs the real planner (assets/commute.js) in headless Chrome through Playwright.
# Usage: serve the repo (python3 -m http.server 8777), then
#        python3 tools/commute/trips.py http://127.0.0.1:8777 data/commute/trips.json
import asyncio, json, sys
from playwright.async_api import async_playwright

# (slug, from, to) using names from the Commute Mo search list
TRIPS = [
 ('cubao-to-makati', 'Cubao (Gateway Mall)', 'Makati (Greenbelt)'),
 ('sm-north-edsa-to-makati', 'SM North EDSA', 'Makati (Greenbelt)'),
 ('fairview-to-cubao', 'SM Fairview', 'Cubao (Gateway Mall)'),
 ('quiapo-to-moa', 'Quiapo Church', 'SM Mall of Asia'),
 ('monumento-to-baclaran', 'Monumento (Caloocan)', 'Baclaran Church'),
 ('up-diliman-to-ortigas', 'UP Diliman', 'Ortigas (SM Megamall)'),
 ('bgc-to-makati', 'BGC High Street', 'Makati (Greenbelt)'),
 ('naia-terminal-3-to-makati', 'NAIA Terminal 3', 'Makati (Greenbelt)'),
 ('naia-terminal-3-to-cubao', 'NAIA Terminal 3', 'Cubao (Gateway Mall)'),
 ('alabang-to-makati', 'Alabang Town Center', 'Makati (Greenbelt)'),
 ('las-pinas-to-moa', 'Las Piñas City Hall', 'SM Mall of Asia'),
 ('marikina-to-cubao', 'Marikina Riverbanks', 'Cubao (Gateway Mall)'),
 ('antipolo-to-cubao', 'Antipolo Cathedral', 'Cubao (Gateway Mall)'),
 ('intramuros-to-moa', 'Intramuros', 'SM Mall of Asia'),
 ('ust-to-sm-north-edsa', 'UST (España)', 'SM North EDSA'),
 ('ortigas-to-bgc', 'Ortigas (SM Megamall)', 'BGC High Street'),
 ('divisoria-to-cubao', 'Divisoria (168 Mall)', 'Cubao (Gateway Mall)'),
 ('pasig-to-ortigas', 'Pasig City Hall', 'Ortigas (SM Megamall)'),
 ('cubao-to-malolos', 'Cubao (Gateway Mall)', 'Malolos City, Bulacan'),
 ('sm-north-edsa-to-san-jose-del-monte', 'SM North EDSA', 'San Jose del Monte City, Bulacan'),
 ('moa-to-dasmarinas', 'SM Mall of Asia', 'Dasmariñas City, Cavite'),
 ('makati-to-tagaytay', 'Makati (Greenbelt)', 'Tagaytay City, Cavite'),
 ('bacoor-to-makati', 'Bacoor City, Cavite', 'Makati (Greenbelt)'),
 ('imus-to-makati', 'Imus City, Cavite', 'Makati (Greenbelt)'),
 ('makati-to-calamba', 'Makati (Greenbelt)', 'Calamba City, Laguna'),
 ('alabang-to-santa-rosa', 'Alabang Town Center', 'Santa Rosa City, Laguna'),
 ('calamba-to-los-banos', 'Calamba City, Laguna', 'Los Baños, Laguna'),
 ('san-fernando-to-angeles', 'San Fernando City, Pampanga', 'Angeles City, Pampanga'),
]

JS = r'''async ([a, b]) => {
 const C = window.CommuteMo, A = C.find(a), B = C.find(b);
 if (!A || !B) return {error: 'not found: ' + (!A ? a : b)};
 await C.loadPacks(A[1], B[1]);
 const o = {disc: false, tr: 'mod'};
 // walks and tricycle rides measured along the streets, as the app shows them
 const res = await C.refine(C.plan(A[1], B[1], o), o, A[1], B[1]);
 // a point opened by a mapped bus stop (xs, busStops in assets/commute.js) carries an expressway's name: say the bus stop instead
 const nm = i => i === -1 ? A[1].name : i === -2 ? B[1].name : C.stops[i].xs && !C.stops[i].hub && C.stops[i].lm ? C.stops[i].lm[0].name : C.stops[i].line ? C.stops[i].name + (C.stops[i].line === 'CR' ? ' Carousel stop' : ' station') : (C.stops[i].name || C.nearTown(C.stops[i]).replace(/^a stop near /, 'near ').replace(/^isang hintuan malapit sa /, 'near '));
 const leg = l => {const R = l.route != null ? C.routes[l.route] : null;
  return {mode: l.mode, line: R && R.line || null, name: R && !R.line ? R.name : null, head: R && !R.line ? C.headTo(l) || null : null, ref: R && R.ref || null, jt: R && R.jt || null, src: R && R.src || null,
   from: nm(l.from), to: nm(l.to), km: +l.km.toFixed(2), fare: l.fare, min: Math.round(l.min), n: l.n || null,
   tr: Object.fromEntries(['light', 'mod', 'heavy'].map(t => [t, Math.round(l.mode === 'walk' ? l.min : C.mins(l.sm, l.km, t))]))}};
 const od = {disc: true, tr: 'mod'}, disc = await C.refine(C.plan(A[1], B[1], od), od, A[1], B[1]);
 return {from: A[0], to: B[0], fromLL: [A[1].lat, A[1].lng], toLL: [B[1].lat, B[1].lng],
  trips: res.map(r => ({tags: r.tags, fare: r.j.fare, min: Math.round(r.j.min), rides: r.j.rides, legs: r.j.legs.map(leg)})),
  discFare: disc.length ? Math.min(...disc.map(r => r.j.fare)) : null};
}'''

FARES = r'''() => {
 const F = window.CommuteMo.FARE, o = {disc: false}, d = {disc: true};
 const km = [4, 6, 8, 10, 12, 15, 20];
 const row = (f, x, extra = {}) => [x, f(x, {...o, ...extra}), f(x, {...d, ...extra})];
 return {
  jeep_trad: km.map(x => row(F.jeep, x, {jeep: 'trad'})),
  jeep_mod: km.map(x => row(F.jeep, x, {jeep: 'mod'})),
  bus: [5, 8, 10, 15, 20, 30].map(x => row(F.bus, x)),
  uv: [5, 10, 15, 20, 30].map(x => row(F.uv, x)),
  prov: [20, 50, 80, 100, 150, 250].map(x => row(F.prov, x)),
  tri: [1, 2, 3, 5].map(x => row(F.tri, x)),
 };
}'''

async def main(base, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page()
        await pg.route('https://**', lambda r: r.abort())
        await pg.goto(base + '/commute/')
        await pg.wait_for_function("window.CommuteMo && window.CommuteMo.stops.length > 1000 && window.CommuteMo.PACKS.length > 0", timeout=90000)
        data = {'checked': '2026-12-22', 'trips': [], 'fares': await pg.evaluate(FARES)}
        for slug, a, c in TRIPS:
            r = await pg.evaluate(JS, [a, c])
            if 'error' in r or not r['trips']: print('skip', slug, r.get('error', 'no route')); continue
            r['slug'] = slug; data['trips'].append(r)
            t = r['trips'][0]; print(slug, t['min'], 'min', t['fare'], len(r['trips']), 'options')
        await b.close()
    json.dump(data, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))

asyncio.run(main(sys.argv[1], sys.argv[2]))
