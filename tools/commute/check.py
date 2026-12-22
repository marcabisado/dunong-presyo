# Trip quality checker for Commute Mo.
# Plans a few hundred real trips across Luzon with the real planner (assets/commute.js, in headless Chrome through
# Playwright, the same way tools/commute/trips.py does) and flags results no commuter would take:
#   backtrack   the trip goes somewhere and later comes back to within 400 m of where it already was
#   away        a ride takes you much farther from the destination than you were
#   detour      the trip covers far more ground than the straight line from A to B
#   xway        boarding or getting off on an expressway (no jeep or bus stops there)
#   walk        a very long walk
#   transfer    a needless change of ride: the next ride also passes where you boarded the one before,
#               or the ride you were on goes on to where the next one drops you
#   short       a ride of only a few hundred meters
#   direction   the "heading to" label names a place behind you, not ahead
#   noroute     no trip found between two places the app covers
#   slow        a trip slower than walking would be
# Problems marked "fail" stop the CI check unless the trip and rule are listed in tools/commute/check-known.json
# (each entry says why it is accepted for now). "warn" problems are reported only.
#
# Usage: serve the repo (python3 -m http.server 8777), then
#        python3 tools/commute/check.py http://127.0.0.1:8777 [report.md] [--only SUBSTRING] [--json out.json]
#        python3 tools/commute/check.py --selftest   (the rules alone, on made-up trips like ones people reported)
import asyncio, json, math, os, sys, time
from playwright.async_api import async_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# ---------- Trips ----------
# Metro Manila landmarks (all in the app's main list)
MM = ['SM North EDSA', 'Trinoma', 'Quezon City Hall', 'UP Diliman', 'Ateneo (Katipunan)', 'Cubao (Gateway Mall)',
      'Eastwood City', 'Greenhills Shopping Center', 'Quiapo Church', 'Divisoria (168 Mall)', 'UST (España)', 'Intramuros',
      'Rizal Park (Luneta)', 'Philippine General Hospital', 'SM Mall of Asia', 'Baclaran Church', 'NAIA Terminal 3',
      'Makati (Greenbelt)', 'BGC High Street', 'Ortigas (SM Megamall)', 'Mandaluyong City Hall', 'Pasig City Hall',
      'Taguig City Hall', 'Marikina Riverbanks', 'Batasan (Commonwealth)', 'Novaliches Bayan', 'SM Fairview',
      'Monumento (Caloocan)', 'Valenzuela City Hall', 'Malabon City Hall', 'Las Piñas City Hall', 'Alabang Town Center']
# Groups of places near each other, planned both ways between every pair
GROUPS = {
 'pampanga': ['SM City Clark, Pampanga', 'Clark International Airport, Pampanga', 'Dau Bus Terminal, Mabalacat, Pampanga',
              'Angeles City, Pampanga', 'Mabalacat City, Pampanga', 'San Fernando City, Pampanga', 'Porac, Pampanga',
              'Magalang, Pampanga', 'Guagua, Pampanga', 'Mexico, Pampanga', 'Floridablanca, Pampanga', 'Lubao, Pampanga'],
 'bulacan': ['Malolos City, Bulacan', 'Meycauayan City, Bulacan', 'Marilao, Bulacan', 'Bocaue, Bulacan', 'Baliwag City, Bulacan',
             'San Jose del Monte City, Bulacan', 'Santa Maria, Bulacan', 'Plaridel, Bulacan', 'Guiguinto, Bulacan'],
 'cavite': ['Bacoor City, Cavite', 'Imus City, Cavite', 'Dasmariñas City, Cavite', 'General Trias City, Cavite',
            'Kawit, Cavite', 'Tagaytay City, Cavite', 'Silang, Cavite', 'Trece Martires City, Cavite', 'Tanza, Cavite'],
 'laguna': ['San Pedro City, Laguna', 'Biñan City, Laguna', 'Santa Rosa City, Laguna', 'Cabuyao City, Laguna',
            'Calamba City, Laguna', 'Los Baños, Laguna', 'San Pablo City, Laguna', 'Santa Cruz, Laguna'],
 'rizal': ['Antipolo Cathedral', 'Cainta, Rizal', 'Taytay, Rizal', 'San Mateo, Rizal', 'Rodriguez, Rizal', 'Binangonan, Rizal'],
 'tarlac-zambales-bataan': ['Tarlac City, Tarlac', 'Capas, Tarlac', 'Concepcion, Tarlac', 'Olongapo City, Zambales',
                            'Dinalupihan, Bataan', 'Balanga City, Bataan'],
 'baguio-pangasinan': ['Baguio City, Benguet', 'La Trinidad, Benguet', 'Dagupan City, Pangasinan', 'Urdaneta City, Pangasinan',
                       'San Fernando City, La Union'],
 'batangas-quezon': ['Batangas City, Batangas', 'Lipa City, Batangas', 'Tanauan City, Batangas', 'Lucena City, Quezon'],
}
# Long trips between the provinces and Metro Manila
LONG = [
 ('SM City Clark, Pampanga', 'Intramuros'), ('SM City Clark, Pampanga', 'Cubao (Gateway Mall)'),
 ('Clark International Airport, Pampanga', 'Makati (Greenbelt)'), ('Angeles City, Pampanga', 'SM North EDSA'),
 ('San Fernando City, Pampanga', 'Monumento (Caloocan)'), ('Porac, Pampanga', 'Cubao (Gateway Mall)'),
 ('Baguio City, Benguet', 'Cubao (Gateway Mall)'), ('Cubao (Gateway Mall)', 'Baguio City, Benguet'),
 ('Baguio City, Benguet', 'SM City Clark, Pampanga'), ('Tarlac City, Tarlac', 'SM North EDSA'),
 ('Olongapo City, Zambales', 'SM City Clark, Pampanga'), ('Olongapo City, Zambales', 'Cubao (Gateway Mall)'),
 ('Balanga City, Bataan', 'SM Mall of Asia'), ('Dagupan City, Pangasinan', 'Cubao (Gateway Mall)'),
 ('Cabanatuan City, Nueva Ecija', 'Cubao (Gateway Mall)'), ('Malolos City, Bulacan', 'Makati (Greenbelt)'),
 ('Baliwag City, Bulacan', 'Cubao (Gateway Mall)'), ('San Jose del Monte City, Bulacan', 'Ortigas (SM Megamall)'),
 ('Batangas City, Batangas', 'Makati (Greenbelt)'), ('Lipa City, Batangas', 'Alabang Town Center'),
 ('Lucena City, Quezon', 'Cubao (Gateway Mall)'), ('Tagaytay City, Cavite', 'SM Mall of Asia'),
 ('Dasmariñas City, Cavite', 'Intramuros'), ('Calamba City, Laguna', 'Cubao (Gateway Mall)'),
 ('Santa Cruz, Laguna', 'Makati (Greenbelt)'), ('Antipolo Cathedral', 'Makati (Greenbelt)'),
 ('Tanay, Rizal', 'Cubao (Gateway Mall)'), ('NAIA Terminal 3', 'SM City Clark, Pampanga'),
 ('Makati (Greenbelt)', 'Tagaytay City, Cavite'), ('Intramuros', 'Calamba City, Laguna'),
]

def trips():
    out, seen = [], set()
    def add(a, b):
        if a != b and (a, b) not in seen: seen.add((a, b)); out.append((a, b))
    # Metro Manila: every landmark to the next 6 in the list (a spread of short and long city trips)
    for i, a in enumerate(MM):
        for k in (1, 3, 5, 8, 12, 17): add(a, MM[(i + k) % len(MM)])
    for names in GROUPS.values():
        for a in names:
            for b in names: add(a, b)
    for a, b in LONG: add(a, b)
    # the trip a rider reported on Dec 21 (a tricycle toward Porac, then a jeep back past SM Clark)
    add('SM City Clark, Pampanga', 'Dau Bus Terminal, Mabalacat, Pampanga')
    return out

# ---------- Running the planner ----------
JS = r'''async ([a, b]) => {
 const C = window.CommuteMo;
 for (const q of [a, b]) await C.more.load(q);
 const A = C.find(a), B = C.find(b);
 if (!A || !B) return {error: 'not found: ' + (!A ? a : b)};
 await C.loadPacks(A[1], B[1]);
 const o = {disc: false, tr: 'mod'};
 const res = await C.refine(C.plan(A[1], B[1], o), o, A[1], B[1]);
 const S = C.stops, R_ = C.routes, P = i => i === -1 ? A[1] : i === -2 ? B[1] : S[i];
 const pt = i => {const s = P(i); return {lat: s.lat, lng: s.lng, stop: i, xw: !!s.xw, xs: !!s.xs, term: !!s.term, mm: C.inMM(s), name: i < 0 ? (i === -1 ? A[0] : B[0]) : (s.name || '')}};
 const opts = res.map(r => {
  const legs = r.j.legs.map(l => {
   const x = {mode: l.mode, km: +l.km.toFixed(2), min: Math.round(l.min), fare: l.fare, from: pt(l.from), to: pt(l.to)};
   if (l.route != null) {const R = R_[l.route];
    Object.assign(x, {route: l.route, name: R.name, ref: R.ref || null, src: R.src || null, line: R.line || null, b: l.b, i: l.i});
    const hd = C.headTo(l); x.head = hd || null;
    // the place named must lie ahead: some stop still to come gets closer to it than where you board
    if (hd && !R.line) {const at = C.headAt(l)[1], h = [hd, at]; {const bd = C.hav(S[R.s[l.b]], h[1]);
     let ah = Infinity; for (let n = l.i; n < R.s.length; n++) ah = Math.min(ah, C.hav(S[R.s[n]], h[1]));
     if ((ah > bd - 0.5 && bd > 1) || (bd < 1 && l.km > 2 && ah < 0.5)) x.wrongWay = {board: +bd.toFixed(1), ahead: +ah.toFixed(1), place: h[0]}}}}
   return x});
  // needless transfers, worked out here where the routes are
  const pts = [{p: A[1], at: 0}];  // where the rider has been, by leg number
  r.j.legs.forEach((l, k) => pts.push({p: P(l.to), at: k + 1}));
  legs.forEach((x, k) => {
   if (x.route == null) return;
   const R = R_[x.route], sm = R.line === 'CR' ? 'cr' : R.mode, inveh = km => C.mins(sm, km, 'mod') - C.mins(sm, 0, 'mod'),
    railIn = (u, v) => legs.slice(u, v).some(y => /^(l1|l2|m3)$/.test(y.mode)), mins = (u, v) => legs.slice(u, v).reduce((s, y) => s + y.min, 0), between = (u, v) => legs.slice(u, v).reduce((s, y) => s + y.km, 0), rides = (u, v) => legs.slice(u, v).some(y => y.mode !== 'walk');
   // could you have boarded this ride at an earlier point of the trip?
   for (const q of pts) {if (q.at >= k) break; if (!rides(q.at, k)) continue;
    for (let n = 0; n < x.b; n++) {const s = R.s[n]; if (!C.canStop(s, R) || C.hav(S[s], q.p) > 0.4) continue;
     const ride = R.cum[x.b] - R.cum[n], skip = between(q.at, k);
     // only when riding on is about as quick as the rides it replaces (a train or a faster bus in between is a fair choice)
     if (ride <= skip * 1.5 + 1 && !railIn(q.at, k) && inveh(ride) <= mins(q.at, k) + 2) {x.earlier = {at: q.at, km: +ride.toFixed(2), skip: +skip.toFixed(2)}; break}}
    if (x.earlier) break}
   // does this ride go on to a place the trip reaches later with other rides?
   for (const q of pts) {if (q.at <= k + 1 || !rides(k + 1, q.at)) continue;
    for (let n = x.i + 1; n < R.s.length; n++) {const s = R.s[n]; if (!C.canStop(s, R) || C.hav(S[s], q.p) > 0.4) continue;
     const more = R.cum[n] - R.cum[x.i], other = between(k + 1, q.at);
     if (more <= other * 1.5 + 1 && !railIn(k + 1, q.at) && inveh(more) <= mins(k + 1, q.at) + 2) {x.stay = {at: q.at, km: +more.toFixed(2), other: +other.toFixed(2)}; break}}
    if (x.stay) break}
  });
  return {tags: r.tags, min: Math.round(r.j.min), fare: r.j.fare, legs};
 });
 return {from: A[0], to: B[0], A: [A[1].lat, A[1].lng], B: [B[1].lat, B[1].lng], tri: [!!A[1].tri, !!B[1].tri], opts};
}'''

async def run_all(base, todo, workers=3):
    results = {}
    q = asyncio.Queue()
    for t in todo: q.put_nowait(t)
    async with async_playwright() as p:
        exe = os.environ.get('CHROME', '/usr/bin/google-chrome')
        b = await p.chromium.launch(executable_path=exe if os.path.exists(exe) else None, args=['--no-sandbox'])
        errors = []
        async def worker():
            pg = await b.new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.route(lambda u: not u.startswith(base), lambda r: r.abort())
            await pg.goto(base + '/commute/')
            await pg.wait_for_function("window.CommuteMo && window.CommuteMo.stops.length > 1000 && window.CommuteMo.PACKS.length > 0 && !!window.CommuteMo.headTo", timeout=120000)
            while not q.empty():
                a, c = q.get_nowait()
                try: results[(a, c)] = await pg.evaluate(JS, [a, c])
                except Exception as e: results[(a, c)] = {'error': 'planner crashed: ' + str(e)[:300]}
                n = len(results)
                if n % 25 == 0: print(f'  {n}/{len(todo)} trips planned', flush=True)
        await asyncio.gather(*[worker() for _ in range(workers)])
        await b.close()
    return results, errors

# ---------- Geometry ----------
def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))
ll = lambda p: (p['lat'], p['lng'])

# Street map tiles (data/commute/roads, tools/commute/roads.py): is a stop on an expressway, with no other road beside it?
class Roads:
    TS = 0.025
    def __init__(self, d):
        self.d, self.tiles = d, {}
        try: self.have = {f'{y}_{x}' for y, x in json.load(open(os.path.join(d, 'index.json')))['tiles']}
        except Exception: self.have = set()
    @staticmethod
    def dec(s):
        o, i, la, lo = [], 0, 0, 0
        def n():
            nonlocal i
            r = sh = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
                if b < 32: break
            return ~(r >> 1) if r & 1 else r >> 1
        while i < len(s): la += n(); lo += n(); o.append((la / 1e5, lo / 1e5))
        return o
    def tile(self, k):
        if k not in self.tiles:
            if k not in self.have: self.tiles[k] = []
            else: self.tiles[k] = [(f, self.dec(g)) for f, ni, g in json.load(open(os.path.join(self.d, k + '.json')))['e']]
        return self.tiles[k]
    def covered(self, p):
        return f'{math.floor(p[0] / self.TS)}_{math.floor(p[1] / self.TS)}' in self.have
    def nearest(self, p, r=0.08):
        """distance in km to the nearest expressway (not a ramp) and to the nearest other road a vehicle can use"""
        y, x = math.floor(p[0] / self.TS), math.floor(p[1] / self.TS)
        cx = math.cos(math.radians(p[0]))
        best = {'xw': 9, 'road': 9}
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for f, pts in self.tile(f'{y + dy}_{x + dx}'):
                    c = f & 31
                    if c >= 9 and c != 16: continue  # footways, paths and the like
                    k = 'xw' if c == 0 and not f & 512 else 'road'
                    for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
                        ax, ay, bx, by = (b0 - p[1]) * cx * 111.195, (a0 - p[0]) * 111.195, (b1 - p[1]) * cx * 111.195, (a1 - p[0]) * 111.195
                        if min(ax, bx) > r or max(ax, bx) < -r or min(ay, by) > r or max(ay, by) < -r: continue
                        vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy
                        t = max(0, min(1, -(ax * vx + ay * vy) / L)) if L else 0
                        d = math.hypot(ax + vx * t, ay + vy * t)
                        if d < best[k]: best[k] = d
        return best

# ---------- Rules ----------
RIDE = {'jeep', 'bus', 'uv', 'p2p', 'prov', 'tri', 'l1', 'l2', 'm3'}
def problems(r, roads):
    """[(rule, level, option number, text)] for one planned trip"""
    out = []
    if 'error' in r: return [('noroute', 'fail', 0, r['error'])]
    A, B = tuple(r['A']), tuple(r['B']); D = hav(A, B)
    if not r['opts']:
        return [('noroute', 'warn', 0, f'no trip found ({D:.0f} km apart)')]
    for n, o in enumerate(r['opts']):
        legs = o['legs']
        lbl = lambda l: (l.get('ref') + ' ' if l.get('ref') else '') + (l.get('name') or l['mode'])
        pts = [A] + [ll(l['to']) for l in legs]
        add = lambda rule, lvl, txt: out.append((rule, lvl, n, txt))
        # backtrack: a point within 400 m of an earlier one after going more than 1.2 km away (walks to a stop across the road don't count)
        for j in range(2, len(pts)):
            for i in range(j - 1):
                far = max(hav(pts[i], pts[k]) for k in range(i + 1, j))
                if hav(pts[i], pts[j]) < 0.4 and far > 1.2 and any(legs[k]['mode'] in RIDE for k in range(i, j)):
                    add('backtrack', 'fail', f'goes {far:.1f} km out and comes back to {legs[j-1]["to"]["name"] or "the same spot"} (legs {i+1}–{j})')
                    break
            else: continue
            break
        # away: a ride that leaves you much farther from B
        for k, l in enumerate(legs):
            if l['mode'] not in RIDE: continue
            d0, d1 = hav(ll(l['from']), B), hav(ll(l['to']), B)
            if d1 - d0 > max(1.5, 0.25 * D):
                add('away', 'fail', f'leg {k+1} ({lbl(l)}) takes you from {d0:.1f} to {d1:.1f} km from the destination')
        # detour: ground covered, and the farthest point off the straight line
        tot = sum(l['km'] for l in legs)
        off = max(hav(A, p) + hav(p, B) - D for p in pts)
        if D > 1 and tot > 2.2 * D + 3:
            add('detour', 'fail', f'covers {tot:.1f} km for a {D:.1f} km trip')
        elif D > 2 and off > max(4, 0.6 * D):
            add('detour', 'fail', f'goes {off:.1f} km out of the way for a {D:.1f} km trip')
        # expressway stops
        for k, l in enumerate(legs):
            if l['mode'] not in RIDE or l.get('line') or l['mode'] == 'tri': continue
            for end, p in (('boards', l['from']), ('gets off', l['to'])):
                # xs: a city bus stop on an expressway: listed by hand (HUBS in assets/commute.js, e.g. Bicutan on SLEX) or mapped in OpenStreetMap (busStops)
                if p['term'] or p['stop'] < 0 or p.get('xs'): continue
                why = None
                if p['xw'] and not p['mm']: why = 'marked as an expressway stop'
                elif roads.covered(ll(p)):
                    nr = roads.nearest(ll(p))
                    if nr['xw'] < 0.04 and nr['road'] > 0.06: why = f'{nr["xw"]*1000:.0f} m from an expressway, no other road within 60 m'
                if why: add('xway', 'fail', f'leg {k+1} ({lbl(l)}) {end} at {p["name"] or "an unnamed stop"} ({p["lat"]:.4f},{p["lng"]:.4f}): {why}')
        # long walks
        for k, l in enumerate(legs):
            if l['mode'] == 'walk' and l['km'] > 1.5:
                add('walk', 'fail' if l['km'] > 2.2 else 'warn', f'leg {k+1} walks {l["km"]:.1f} km')
        # needless transfers
        for k, l in enumerate(legs):
            if l.get('earlier'):
                e = l['earlier']; add('transfer', 'fail', f'leg {k+1} ({lbl(l)}) also passes {"the start" if e["at"] == 0 else "the end of leg " + str(e["at"])}: '
                                       f'board it there and ride {e["km"]} km instead of {e["skip"]} km of other legs')
            if l.get('stay'):
                e = l['stay']; add('transfer', 'fail', f'leg {k+1} ({lbl(l)}) goes on to {"the destination" if e["at"] == len(legs) else "the end of leg " + str(e["at"])}: '
                                    f'stay on {e["km"]} km instead of changing rides for {e["other"]} km')
        # short rides
        for k, l in enumerate(legs):
            if l['mode'] in RIDE and l['mode'] != 'tri' and not l.get('line') and l['km'] < 0.6 and len(legs) > 1:
                add('short', 'warn', f'leg {k+1} rides {lbl(l)} only {l["km"]*1000:.0f} m')
        # direction labels
        for k, l in enumerate(legs):
            if l.get('wrongWay'):
                w = l['wrongWay']
                add('direction', 'fail', f'leg {k+1} ({lbl(l)}) says heading to {l["head"]} ({w["place"]}), {w["board"]} km from where you board, '
                                         f'but the ride never gets closer than {w["ahead"]} km to it')
        # slower than walking the straight line
        if D > 3 and o['min'] > D / 4.5 * 60 * 1.3:
            add('slow', 'warn', f'{o["min"]} min for {D:.1f} km')
    return out

def describe(o):
    s = []
    for l in o['legs']:
        if l['mode'] == 'walk': s.append(f'walk {l["km"]:.1f} km')
        else: s.append(f'{l["mode"]} {(l.get("ref") or "") + " " if l.get("ref") else ""}{l.get("name") or ""} {l["km"]:.1f} km'.replace('  ', ' ')
                       + f' [{l["from"]["name"] or "stop"} → {l["to"]["name"] or "stop"}]')
    return ' › '.join(s)

# ---------- Self test: the rules catch trips people actually reported ----------
def selftest():
    P = lambda lat, lng, name='', xw=False, term=False, stop=1: {'lat': lat, 'lng': lng, 'name': name, 'xw': xw, 'term': term, 'mm': False, 'stop': stop}
    A, B = P(15.1676, 120.5806, 'SM City Clark', stop=-1), P(15.1798, 120.5884, 'Dau Bus Terminal', stop=-2)
    porac, back, dau = P(15.1623, 120.5420), P(15.1678, 120.5777, 'SM City Clark'), P(15.1771, 120.5875, 'Dau')
    leg = lambda mode, a, b, km, **x: {'mode': mode, 'from': a, 'to': b, 'km': km, 'min': 10, 'fare': 15, **x}
    cases = [
     # Dec 21: SM City Clark → tricycle toward Porac → jeep back to SM Clark → jeep to Dau
     ('SM Clark backtrack', [leg('tri', A, porac, 4.2), leg('jeep', porac, back, 4.5, name='Jeepney: Porac → SM City Clark'),
                             leg('jeep', back, dau, 1.5, name='Dau jeep'), leg('walk', dau, B, 0.3)], {'backtrack', 'away', 'detour'}),
     # boarding a bus on NLEX
     ('expressway stop', [leg('walk', A, P(15.17, 120.59, 'NLEX', xw=True), 0.5),
                          leg('prov', P(15.17, 120.59, 'NLEX', xw=True), dau, 2, name='Bus'), leg('walk', dau, B, 0.3)], {'xway'}),
     ('long walk', [leg('walk', A, dau, 2.6), leg('jeep', dau, B, 0.8, name='Jeep')], {'walk'}),
     ('fine', [leg('walk', A, back, 0.3), leg('jeep', back, dau, 1.5, name='Dau jeep'), leg('walk', dau, B, 0.3)], set()),
    ]
    roads = Roads('/nonexistent'); bad = 0
    for name, legs, want in cases:
        r = {'A': [A['lat'], A['lng']], 'B': [B['lat'], B['lng']], 'opts': [{'min': 40, 'fare': 30, 'legs': legs}]}
        got = {p[0] for p in problems(r, roads) if p[1] == 'fail'}
        ok = want <= got and (want or not got)
        print(('ok  ' if ok else 'FAIL'), name, sorted(got)); bad += not ok
    if bad: sys.exit(1)

def main():
    args = sys.argv[1:]
    if args[:1] == ['--selftest']: return selftest()
    only = None; jout = None
    if '--only' in args: i = args.index('--only'); only = args[i + 1]; del args[i:i + 2]
    if '--json' in args: i = args.index('--json'); jout = args[i + 1]; del args[i:i + 2]
    base = args[0].rstrip('/'); report = args[1] if len(args) > 1 else None
    todo = [t for t in trips() if not only or only.lower() in (t[0] + ' > ' + t[1]).lower()]
    print(f'Planning {len(todo)} trips…', flush=True)
    t0 = time.time()
    res, errors = asyncio.run(run_all(base, todo, int(os.environ.get('WORKERS', '3'))))
    print(f'Planned in {time.time() - t0:.0f} s', flush=True)
    roads = Roads(os.path.join(ROOT, 'data', 'commute', 'roads'))
    known_f = os.path.join(HERE, 'check-known.json')
    known = json.load(open(known_f)) if os.path.exists(known_f) else []
    kset = {(k['from'], k['to'], k['rule']): k for k in known}
    found, new, seen_known = [], [], set()
    for (a, b) in todo:
        r = res[(a, b)]
        for rule, lvl, n, txt in problems(r, roads):
            item = {'from': a, 'to': b, 'rule': rule, 'level': lvl, 'option': n, 'text': txt,
                    'trip': describe(r['opts'][n]) if r.get('opts') else ''}
            found.append(item)
            if lvl == 'fail':
                if (a, b, rule) in kset: seen_known.add((a, b, rule))
                else: new.append(item)
    for e in errors: new.append({'from': '', 'to': '', 'rule': 'pageerror', 'level': 'fail', 'option': 0, 'text': e, 'trip': ''})
    stale = [k for k in known if (k['from'], k['to'], k['rule']) not in seen_known and (not only or (k['from'], k['to']) in res)]
    # report
    by = {}
    for f in found: by.setdefault((f['rule'], f['level']), []).append(f)
    trips_bad = len({(f['from'], f['to']) for f in found if f['level'] == 'fail'})
    L = [f'# Commute Mo trip check', '', f'{len(todo)} trips planned, {sum(len(r.get("opts", [])) for r in res.values())} routes checked. '
         f'{trips_bad} trips have a failing problem; {len(new)} problems are new (not in check-known.json).', '',
         '| Rule | Level | Problems | Trips |', '|---|---|---|---|']
    for (rule, lvl), fs in sorted(by.items(), key=lambda x: (x[0][1], -len(x[1]))):
        L.append(f'| {rule} | {lvl} | {len(fs)} | {len({(f["from"], f["to"]) for f in fs})} |')
    def sec(title, fs):
        if not fs: return
        L.extend(['', f'## {title}', ''])
        for f in fs:
            L.append(f'- **{f["from"]} → {f["to"]}** (option {f["option"] + 1}, {f["rule"]}): {f["text"]}')
            if f['trip']: L.append(f'  - {f["trip"]}')
    sec('New failures', new)
    sec('Known failures (check-known.json)', [f for f in found if f['level'] == 'fail' and (f['from'], f['to'], f['rule']) in kset])
    if stale: L.extend(['', '## Fixed: remove from check-known.json', ''] + [f'- {k["from"]} → {k["to"]} ({k["rule"]})' for k in stale])
    sec('Warnings', [f for f in found if f['level'] == 'warn'])
    text = '\n'.join(L) + '\n'
    if report: open(report, 'w').write(text)
    if jout: json.dump({'found': found, 'results': [{'from': a, 'to': b, **res[(a, b)]} for a, b in todo]}, open(jout, 'w'), ensure_ascii=False)
    print('\n'.join(L[:20 + len(by)]))
    if new:
        print(f'\n{len(new)} new problems:')
        for f in new[:60]: print(f'- {f["from"]} → {f["to"]} ({f["rule"]}): {f["text"]}\n    {f["trip"]}')
        sys.exit(1)
    print('\nNo new problems.')

if __name__ == '__main__':
    main()
