"""Ride labels name only the end a jeepney or bus is heading to, never the route's whole two-way name.

    python3 -m http.server 8777 &
    USE_SYSTEM_CHROME=1 python3 tests/commute_labels_test.py http://127.0.0.1:8777
"""
import os, sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8777'
# route name -> the labels its two directions must get
WANT = {
    'EDSA Shaw–Kalentong/JRC': {'EDSA Shaw', 'Kalentong/JRC'},
    'Boni (Robinsons Complex)–Kalentong/JRC': {'Boni (Robinsons Complex)', 'Kalentong/JRC'},
    'Route 42: Ayala–Malanday via MacArthur Highway': {'Ayala', 'Malanday'},
    'Novaliches–South Supermarket Malinta': {'Novaliches', 'South Supermarket Malinta'},
    'Route 18: McKinley Hill–North EDSA via C-5': {'McKinley Hill', 'North EDSA'},
    'CUBAO - MONTALBAN': {'Cubao', 'Montalban'},
    'Route 31: Trece Martires–PITX (via Dasmariñas)': {'Trece Martires', 'PITX'},
}
JS = '''() => {const C = window.CommuteMo, out = [];
 C.routes.forEach((R, r) => {if (R.line) return; const i = R.s.length - 1;
  out.push([R.name, C.headTo({route: r, b: 0, i, from: R.s[0], to: R.s[i]})])});
 return out}'''

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.environ.get('USE_SYSTEM_CHROME') else None, args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 400, 'height': 900})
    pg.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
    pg.goto(BASE + '/commute/')
    ready = 'window.CommuteMo && CommuteMo.stops.length > 1000 && !!CommuteMo.headTo'
    pg.wait_for_function(ready)
    got, none, rows = {}, 0, pg.evaluate(JS)
    for name, head in rows:
        got.setdefault(name, set()).add(head)
        none += not head
    bad = [f'{n}: wanted {w}, got {got.get(n)}' for n, w in WANT.items() if got.get(n) != w]
    if none > len(rows) * 0.1:
        bad.append(f'{none} of {len(rows)} routes have no direction label')
    # on the page: neither the steps nor the trip summary may show a whole two-way name as the ride's label
    for a, z in (('Kalentong Market', 'Shangri-La Plaza'), ('Shangri-La Plaza', 'Kalentong Market')):
        src = pg.evaluate("q => { const r = CommuteMo.find(q); return r && r[0] }", a), pg.evaluate("q => { const r = CommuteMo.find(q); return r && r[0] }", z)
        pg.goto(f'{BASE}/commute/?from={src[0]}&to={src[1]}')
        pg.wait_for_selector('.cm-trip')
        labels = pg.eval_on_selector_all('.cm-leg h3, .cm-via', 'e => e.map(x => x.textContent)')
        print(src, labels)
        want = 'EDSA Shaw' if z.startswith('Shang') else 'Kalentong/JRC'
        if not any(want in x for x in labels):
            bad.append(f'{a} to {z}: no ride labelled {want}')
        bad += [f'{a} to {z}: "{x}" shows both ends' for x in labels if '–' in x]
        if os.environ.get('SHOT') and want == 'EDSA Shaw':
            pg.locator('.cm-trip').first.screenshot(path=os.environ['SHOT'])
    b.close()
print('\n'.join(bad) if bad else f'OK: {len(rows) - none} of {len(rows)} routes say where they are heading')
sys.exit(bool(bad))
