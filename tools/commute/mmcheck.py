# Metro Manila trip check: plans a few hundred trips between places in all 17 Metro Manila cities with the real planner,
# at a given Manila wall time (rush hour or off-peak, as the app does with "Kailan"), and writes them in the same --json
# format as tools/commute/check.py, so tools/commute/gmaps.py and gcompare.py can compare them with Google Maps.
# It also runs check.py's rules on every route and lists the problems.
#
# Usage: serve the repo (python3 -m http.server 8777), then
#        python3 tools/commute/mmcheck.py http://127.0.0.1:8777 2026-12-22T08:00 mm-0800.json [report.md] [--n 360]
#        DEPART=2026-12-22T08:00 python3 -I tools/commute/gmaps.py mm-0800.json google-0800.json
#        python3 -I tools/commute/gcompare.py mm-0800.json google-0800.json compare-0800.md
import asyncio, calendar, datetime, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check
from playwright.async_api import async_playwright

# (name, city, lat, lng): landmarks, malls, city halls, barangay centers and terminals from data/commute/places.json
POINTS = [
 ('Quiapo Church', 'Manila', 14.59882, 120.98379), ('168 Shopping Mall', 'Manila', 14.60481, 120.97175),
 ('University of Santo Tomas', 'Manila', 14.60982, 120.98949), ('Manila Cathedral', 'Manila', 14.59151, 120.97361),
 ('Philippine General Hospital', 'Manila', 14.57777, 120.98566), ('Malate Church', 'Manila', 14.56931, 120.98462),
 ('HM Tutuban Terminal', 'Manila', 14.61105, 120.97382), ('SM City San Lazaro', 'Manila', 14.61817, 120.98583),
 ('Paco Park', 'Manila', 14.58135, 120.98884), ('Manila City Hall', 'Manila', 14.58929, 120.98161),
 ('University of the East', 'Manila', 14.60204, 120.98977), ('Pandacan', 'Manila', 14.5878, 121.0025),
 ('SM City North EDSA', 'Quezon City', 14.65653, 121.02979), ('Quezon City Hall', 'Quezon City', 14.64638, 121.05001),
 ('UP Diliman', 'Quezon City', 14.6537, 121.0687), ('Ateneo de Manila University', 'Quezon City', 14.63987, 121.07886),
 ('Gateway Mall', 'Quezon City', 14.62174, 121.05312), ('SM City Fairview', 'Quezon City', 14.73347, 121.05831),
 ('Novaliches', 'Quezon City', 14.72113, 121.03939), ('Batasan Hills', 'Quezon City', 14.68626, 121.09933),
 ('Eastwood Mall', 'Quezon City', 14.61024, 121.07982), ('Ever Gotesco Commonwealth', 'Quezon City', 14.67817, 121.08556),
 ('Robinsons Magnolia', 'Quezon City', 14.61494, 121.03806), ('Balintawak', 'Quezon City', 14.65731, 121.00692),
 ('Project 8', 'Quezon City', 14.66419, 121.02017), ('Galas', 'Quezon City', 14.61437, 121.01201),
 ('Kamuning', 'Quezon City', 14.62754, 121.03906),
 ('Monumento/MCU', 'Caloocan', 14.65719, 120.98716), ('Caloocan City Hall', 'Caloocan', 14.64885, 120.99061),
 ('Bagong Silang', 'Caloocan', 14.77525, 121.04492), ('Camarin', 'Caloocan', 14.75604, 121.04929),
 ('SM City Caloocan', 'Caloocan', 14.75166, 121.0201), ('Deparo', 'Caloocan', 14.7397, 121.01917),
 ('Malabon City Hall', 'Malabon', 14.65769, 120.95093), ('Potrero', 'Malabon', 14.66321, 120.98331),
 ('Concepcion', 'Malabon', 14.66903, 120.94695), ('Navotas City Hall', 'Navotas', 14.65811, 120.9479),
 ('Valenzuela City Hall Annex', 'Valenzuela', 14.70797, 120.94636), ('Malinta', 'Valenzuela', 14.6926, 120.96447),
 ('Marulas', 'Valenzuela', 14.67377, 120.98174), ('SM City Valenzuela', 'Valenzuela', 14.68558, 120.97702),
 ('Lingunan', 'Valenzuela', 14.71888, 120.97634),
 ('Greenhills Mall', 'San Juan', 14.60225, 121.04862), ('San Juan City Hall', 'San Juan', 14.60503, 121.02971),
 ('Mandaluyong City Hall', 'Mandaluyong', 14.5777, 121.03365), ('Shangri-La Plaza', 'Mandaluyong', 14.5814, 121.05509),
 ('SM Megamall', 'Mandaluyong', 14.58455, 121.05646), ('Kalentong Market', 'Mandaluyong', 14.59084, 121.02402),
 ('Pasig City Hall', 'Pasig', 14.5605, 121.0784), ('Kapitolyo', 'Pasig', 14.57126, 121.05927),
 ('Rosario', 'Pasig', 14.59049, 121.08827), ('Maybunga', 'Pasig', 14.57851, 121.08153),
 ('Manggahan', 'Pasig', 14.6039, 121.09924), ('Ugong', 'Pasig', 14.58413, 121.07325), ('Pinagbuhatan', 'Pasig', 14.5573, 121.09099),
 ('Marikina Riverbanks', 'Marikina', 14.6326, 121.0835), ('Marikina City Hall', 'Marikina', 14.63304, 121.09894),
 ('Concepcion Uno', 'Marikina', 14.65105, 121.10412), ('Parang', 'Marikina', 14.65886, 121.11173),
 ('Fortune', 'Marikina', 14.66329, 121.12736), ('Nangka', 'Marikina', 14.67291, 121.10921),
 ('Greenbelt 5', 'Makati', 14.55317, 121.0216), ('Makati City Hall', 'Makati', 14.57048, 121.02722),
 ('Guadalupe', 'Makati', 14.56824, 121.04591), ('Circuit Makati Transport Terminal', 'Makati', 14.57528, 121.0172),
 ('Pio del Pilar', 'Makati', 14.55463, 121.01142), ('Poblacion', 'Makati', 14.56622, 121.03138),
 ('Market! Market!', 'Taguig', 14.54932, 121.05631), ('Taguig City Hall', 'Taguig', 14.52884, 121.06985),
 ('Ayala Malls Arca South', 'Taguig', 14.50557, 121.04441), ('SM Aura', 'Taguig', 14.54559, 121.05381),
 ('Central Signal Village', 'Taguig', 14.51168, 121.05594), ('Lower Bicutan', 'Taguig', 14.48867, 121.06261),
 ('Napindan', 'Taguig', 14.54026, 121.09608), ('Pateros Municipal Hall', 'Pateros', 14.54213, 121.06458),
 ('SM Mall of Asia', 'Pasay', 14.53516, 120.98198), ('Baclaran Church', 'Parañaque', 14.5291, 120.9964),
 ('NAIA Terminal 3', 'Pasay', 14.5207, 121.0189), ('NAIA Terminal 1', 'Parañaque', 14.5086, 121.0039),
 ('Libertad', 'Pasay', 14.5475, 120.9985), ('Parañaque Integrated Terminal Exchange', 'Parañaque', 14.51002, 120.99134),
 ('SM City BF Parañaque', 'Parañaque', 14.4573, 121.03288), ('SM City Sucat', 'Parañaque', 14.48323, 120.99274),
 ('Parañaque City Hall', 'Parañaque', 14.47054, 121.02231), ('Moonwalk', 'Parañaque', 14.49186, 121.01467),
 ('Las Piñas City Hall', 'Las Piñas', 14.4497, 120.9826), ('SM Southmall', 'Las Piñas', 14.43262, 121.01022),
 ('Zapote Terminal', 'Las Piñas', 14.46456, 120.96733), ('Pamplona Tres', 'Las Piñas', 14.45565, 120.98397),
 ('Pilar', 'Las Piñas', 14.4209, 121.00865),
 ('Alabang Town Center', 'Muntinlupa', 14.42347, 121.02979), ('Muntinlupa City Hall', 'Muntinlupa', 14.39507, 121.04417),
 ('Festival Mall Jeepney Terminal', 'Muntinlupa', 14.4179, 121.04222), ('New Tunasan Barangay Hall', 'Muntinlupa', 14.37682, 121.04791),
 ('Cupang', 'Muntinlupa', 14.43788, 121.05032), ('Bayanan', 'Muntinlupa', 14.41095, 121.05163),
]

def pairs(n, seed=2026):
    """n trips: every place starts and ends a few trips; a spread of short (< 5 km), middle and long (> 15 km) trips"""
    rnd = random.Random(seed); P = POINTS; out, seen = [], set()
    band = lambda d: 0 if d < 5 else 1 if d < 15 else 2
    want = [n * 0.3, n * 0.45, n * 0.25]; got = [0, 0, 0]
    tries = 0
    while len(out) < n and tries < 200000:
        tries += 1
        a = P[len(out) % len(P)] if rnd.random() < 0.6 else rnd.choice(P); b = rnd.choice(P)
        if a == b or (a[0], b[0]) in seen: continue
        d = check.hav(a[2:], b[2:]); k = band(d)
        if d < 1.2 or got[k] >= want[k]: continue
        seen.add((a[0], b[0])); got[k] += 1; out.append((a, b))
    return out

PLAN = "const o = {disc: false, tr: 'mod', fixed: null, when: 'dep', at: AT, pref: 'fast', avoid: new Set()}; o.tr = C.trafficAt(AT);\n const tp = C.timePlan(A[1], B[1], o); const res = await C.refine(tp.res, o, A[1], B[1]);"
def js():
    s = check.JS
    s = s.replace("async ([a, b]) => {", "async ([a, b, AT]) => {")
    s = s.replace(" for (const q of [a, b]) await C.more.load(q);\n const A = C.find(a), B = C.find(b);\n if (!A || !B) return {error: 'not found: ' + (!A ? a : b)};",
                  " const A = [a[0], {name: a[0], lat: a[1], lng: a[2]}], B = [b[0], {name: b[0], lat: b[1], lng: b[2]}];")
    old = " const o = {disc: false, tr: 'mod'};\n const res = await C.refine(C.plan(A[1], B[1], o), o, A[1], B[1]);"
    assert old in s and 'const A = [a[0]' in s, 'check.JS changed: update mmcheck.js()'
    return s.replace(old, PLAN)

async def run(base, todo, at, workers):
    res = {}; q = asyncio.Queue(); [q.put_nowait(t) for t in todo]; J = js()
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None, args=['--no-sandbox'])
        errors = []
        async def worker():
            pg = await b.new_page(); pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.route(lambda u: not u.startswith(base), lambda r: r.abort())
            await pg.goto(base + '/commute/')
            await pg.wait_for_function("window.CommuteMo && window.CommuteMo.stops.length > 1000 && !!window.CommuteMo.headTo", timeout=120000)
            while not q.empty():
                a, c = q.get_nowait()
                try: res[(a[0], c[0])] = await pg.evaluate(J, [[a[0], a[2], a[3]], [c[0], c[2], c[3]], at])
                except Exception as e: res[(a[0], c[0])] = {'error': 'planner crashed: ' + str(e)[:300]}
        await asyncio.gather(*[worker() for _ in range(workers)])
        await b.close()
    return res, errors

def main():
    a = sys.argv[1:]; n = 360
    if '--n' in a: i = a.index('--n'); n = int(a[i + 1]); del a[i:i + 2]
    base, when, out = a[0].rstrip('/'), a[1], a[2]; report = a[3] if len(a) > 3 else None
    at = calendar.timegm(datetime.datetime.fromisoformat(when).timetuple()) // 60
    todo = pairs(n)
    res, errors = asyncio.run(run(base, todo, at, int(os.environ.get('WORKERS', '4'))))
    roads = check.Roads(os.path.join(check.ROOT, 'data', 'commute', 'roads'))
    found = []
    for x, y in todo:
        r = res[(x[0], y[0])]
        for rule, lvl, k, txt in check.problems(r, roads):
            found.append({'from': x[0], 'to': y[0], 'rule': rule, 'level': lvl, 'option': k, 'text': txt, 'trip': check.describe(r['opts'][k]) if r.get('opts') else ''})
    json.dump({'when': when, 'found': found, 'results': [{'from': x[0], 'to': y[0], **res[(x[0], y[0])]} for x, y in todo]}, open(out, 'w'), ensure_ascii=False)
    fails = [f for f in found if f['level'] == 'fail']
    L = [f'# Metro Manila trip check, {when}', '', f'{len(todo)} trips; {len({(f["from"], f["to"]) for f in fails})} with a failing problem; '
         f'{sum(1 for x, y in todo if not res[(x[0], y[0])].get("opts"))} with no route.', '']
    for f in fails + [f for f in found if f['level'] == 'warn']:
        L.append(f'- **{f["from"]} → {f["to"]}** ({f["level"]} {f["rule"]}, option {f["option"] + 1}): {f["text"]}\n  - {f["trip"]}')
    for e in errors: L.append(f'- page error: {e}')
    if report: open(report, 'w').write('\n'.join(L) + '\n')
    print('\n'.join(L[:3]))

if __name__ == '__main__':
    main()
