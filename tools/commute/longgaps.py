# Builds data/commute/longgaps.json: the road between two route points that are more than 3 km apart.
# Provincial buses, P2P and some jeeps have non-stop stretches with one point at each end. The app draws shorter gaps itself
# (ROADS.trace in assets/commute.js); these are too long to search on a phone, and there are only a few hundred, so they are worked out here.
# Usage: python3 -I tools/commute/longgaps.py EXPORT.json [EXPORT.json ...]     (run again after routes are added or moved)
# EXPORTs: the five national highway exports described in rides.py and the expressway export described in xways.py.
# Streets near the two ends (terminals are often off the highway) come from data/commute/roads/ and data/commute/rides/.
#
# The path is the quickest one for a bus at the speeds in KMH, one-way roads respected. It is a guess where two highways compete, since
# the route data does not say which one the bus takes. A stretch stays a straight line when an end is more than SNAP m from a road,
# or when the road is more than LIMIT times the straight line (a sea crossing: PITX to Tacloban).
# Output: {"src", "g": {"lat,lng>lat,lng": line}}, points as in the route data in 1e-5 degrees, line = encoded polyline (precision 5).
# Data: OpenStreetMap contributors (ODbL).
import collections, glob, heapq, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', '..', 'data', 'commute')
MIN = 3.0        # km: RIDE_MAX in assets/commute.js
SNAP = 400       # m
OFF = 4          # a meter off the road counts as this many on it, so the right side of a divided highway wins
LIMIT = 2.2
FARLIM = 3.2     # the same for stretches over 50 km, which go around a bay (Mariveles to Pasay, Ormoc to Catbalogan)
TOL = 12.0       # simplify to about 12 m: these are long lines
NEAR = 0.03      # degrees around each end where small streets are used too
KMH = {'motorway': 80, 'trunk': 50, 'primary': 45, 'secondary': 35, 'tertiary': 25, 'unclassified': 15, 'residential': 12, 'living_street': 8}
CLS = list(KMH); RAIL = {'lrt1', 'lrt2', 'mrt3', 'pnr', 'rail', 'train', 'ferry', 'mrt7', 'subway'}
Q = lambda p: (round(p[0] * 1e5), round(p[1] * 1e5))


def m(a, b):   # meters between two points in 1e-5 degrees
    return math.hypot((b[0] - a[0]) * 1.11195, (b[1] - a[1]) * 1.11195 * math.cos((a[0] + b[0]) / 2e5 * math.pi / 180))


def dec(s):
    out = []; i = la = lo = 0
    while i < len(s):
        for w in (0, 1):
            r = sh = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
                if b < 32: break
            v = ~(r >> 1) if r & 1 else r >> 1
            if w: lo += v
            else: la += v
        out.append((la, lo))
    return out


def enc(pts):
    out = []; pa = po = 0
    for la, lo in pts:
        for v, pv in ((la, pa), (lo, po)):
            d = v - pv; d = ~(d << 1) if d < 0 else d << 1
            while d >= 0x20: out.append(chr((0x20 | (d & 0x1f)) + 63)); d >>= 5
            out.append(chr(d + 63))
        pa, po = la, lo
    return ''.join(out)


def simplify(pts, tol):
    if len(pts) < 3: return pts
    c = math.cos(pts[0][0] / 1e5 * math.pi / 180); keep = {0, len(pts) - 1}; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop(); ax, ay = pts[a][1] * c, pts[a][0]; vx, vy = pts[b][1] * c - ax, pts[b][0] - ay; L = vx * vx + vy * vy; far = 0; at = -1
        for k in range(a + 1, b):
            px, py = pts[k][1] * c - ax, pts[k][0] - ay; t = max(0, min(1, (px * vx + py * vy) / L)) if L else 0
            d = math.hypot(px - vx * t, py - vy * t) * 1.11195
            if d > far: far, at = d, k
        if far > tol: keep.add(at); st += [(a, at), (at, b)]
    return [pts[k] for k in sorted(keep)]


def gaps():
    files = [('jeepney-routes.json', True), ('osm-routes.json', False), ('extra-routes.json', False)]
    files += [(os.path.join('packs', k['key'] + '.json'), False) for k in json.load(open(os.path.join(DATA, 'packs', 'index.json')))['packs']]
    G = {}; rev = set(json.load(open(os.path.join(DATA, 'extra-routes.json'))).get('rev', []))   # one-way routes the app also rides in reverse
    for f, old in files:
        d = json.load(open(os.path.join(DATA, f))); P = [(s[1], s[2]) if old else (s[0], s[1]) for s in d['stops']]
        for r in d['routes']:
            ids = next((v for v in r if isinstance(v, list) and len(v) > 1 and isinstance(v[0], int)), None)
            if not ids or (not old and r[2] in RAIL): continue
            for i, j in zip(ids, ids[1:]):
                a, b = Q(P[i]), Q(P[j])
                if m(a, b) <= MIN * 1000: continue
                G.setdefault((a, b), str(r[0]))
                if r[0] in rev: G.setdefault((b, a), str(r[0]) + ' (reverse)')
    return G


def main(srcs):
    G = gaps(); ends = {p for k in G for p in k}; print(len(G), 'stretches', flush=True)
    adj = collections.defaultdict(list); segs = collections.defaultdict(list); seen = set()
    C = 500; near = {(p[0] // C + y, p[1] // C + x) for p in ends for y in (-1, 0, 1) for x in (-1, 0, 1)}   # grid of about 550 m
    def add(pts, kmh, one):
        for a, b in zip(pts, pts[1:]):
            if a == b or (a, b) in seen: continue
            seen.add((a, b)); d = m(a, b); s = kmh / 3.6
            adj[a].append((b, d / s))
            if not one: adj[b].append((a, d / s)); seen.add((b, a))
            for y in range(min(a[0], b[0]) // C, max(a[0], b[0]) // C + 1):
                for x in range(min(a[1], b[1]) // C, max(a[1], b[1]) // C + 1):
                    if (y, x) in near: segs[(y, x)].append((a, b, s, one))
    for f in srcs:
        for e in json.load(open(f))['elements']:
            t = e.get('tags') or {}; g = e.get('geometry'); h = t.get('highway', ''); link = h.endswith('_link'); h = h[:-5] if link else h
            if e['type'] != 'way' or not g or h not in KMH or t.get('access') in ('no', 'private') or t.get('motor_vehicle') == 'no': continue
            ow = t.get('oneway'); pts = [Q((p['lat'], p['lon'])) for p in g]
            if ow == '-1': pts.reverse()
            add(pts, 40 if link and h == 'motorway' else KMH[h], ow in ('yes', '1', 'true', '-1') or (ow is None and (h == 'motorway' and not link or t.get('junction') in ('roundabout', 'circular'))))
    for sub, T in (('roads', 0.025), ('rides', 0.05)):
        want = {(math.floor(p[0] / 1e5 / T) + y, math.floor(p[1] / 1e5 / T) + x) for p in ends for y in range(-math.ceil(NEAR / T), math.ceil(NEAR / T) + 1) for x in range(-math.ceil(NEAR / T), math.ceil(NEAR / T) + 1)}
        for y, x in json.load(open(os.path.join(DATA, sub, 'index.json')))['tiles']:
            if (y, x) not in want: continue
            for e in json.load(open(os.path.join(DATA, sub, f'{y}_{x}.json')))['e']:
                fl = e[0]
                if fl & 64 and fl & 15 < 8: add(dec(e[2]), KMH[CLS[fl & 15]], bool(fl & 128))
    print(len(adj), 'road points', flush=True)

    def snap(p):   # places on roads near p: (point, meters off, segment)
        c = math.cos(p[0] / 1e5 * math.pi / 180); out = []
        for y in (-1, 0, 1):
            for x in (-1, 0, 1):
                for a, b, s, one in segs.get((p[0] // C + y, p[1] // C + x), ()):
                    ax, ay = (a[1] - p[1]) * c, a[0] - p[0]; vx, vy = (b[1] - a[1]) * c, b[0] - a[0]; L = vx * vx + vy * vy
                    t = max(0, min(1, -(ax * vx + ay * vy) / L)) if L else 0; d = math.hypot(ax + vx * t, ay + vy * t) * 1.11195
                    if d <= SNAP: out.append((d, (round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t)), a, b, s, one))
        out.sort(key=lambda o: o[0]); u = []; k = set()
        for o in out:
            if (o[2], o[3]) not in k: k.add((o[2], o[3])); u.append(o)
        return u[:60]

    def path(A, B):
        SA, SB = snap(A), snap(B)
        if not SA or not SB: return None, 'no road near an end'
        off = OFF / (30 / 3.6); g = {}; prev = {}; H = []; top = 80 / 3.6
        def push(n, c, fr):
            if c < g.get(n, 1e18): g[n] = c; prev[n] = fr; heapq.heappush(H, (c + m(n, B) / top, c, n))
        fin = collections.defaultdict(list)
        for d, q, a, b, s, one in SB:
            fin[a].append((d * off + m(a, q) / s, q))
            if not one: fin[b].append((d * off + m(b, q) / s, q))
        for d, q, a, b, s, one in SA:
            push(b, d * off + m(q, b) / s, q)
            if not one: push(a, d * off + m(q, a) / s, q)
        best = 1e18; end = None; done = set(); lim = 1.6 * FARLIM * m(A, B) / (30 / 3.6) + 600
        while H:
            f, c, u = heapq.heappop(H)
            if f >= best or f > lim: break
            if u in done: continue
            done.add(u)
            for w, q in fin.get(u, ()):
                if c + w < best: best = c + w; end = (u, q)
            for v, w in adj.get(u, ()): push(v, c + w, u)
        if not end: return None, 'no road between them'
        pts = [end[1]]; u = end[0]; start = {q for _, q, *_ in SA}
        while True:
            pts.append(u); p = prev[u]
            if p in start and (p not in prev or g.get(p, 1e18) >= g[u]): pts.append(p); break
            u = p
            if u not in prev: pts.append(u); break
        pts.reverse(); return pts, ''

    out = {}; bad = []; info = []
    for n, ((A, B), name) in enumerate(sorted(G.items())):
        p, why = path(A, B); d = m(A, B)
        if p:
            L = sum(m(a, b) for a, b in zip(p, p[1:]))
            if L > (FARLIM if d > 50000 else LIMIT) * d + 1000: p, why = None, f'road is {L / 1000:.0f} km'
        if not p: bad.append((d / 1000, name, A, B, why)); continue
        p = simplify([q for i, q in enumerate(p) if i == 0 or q != p[i - 1]], TOL)
        out[f'{A[0]},{A[1]}>{B[0]},{B[1]}'] = enc(p); info.append((L / d, d / 1000, L / 1000, m(A, p[0]), m(p[-1], B), name, A, B))
    fn = os.path.join(DATA, 'longgaps.json')
    json.dump({'src': 'Roads from OpenStreetMap contributors (ODbL)', 'g': out}, open(fn, 'w'), separators=(',', ':'))
    print(f'{len(out)} of {len(G)} stretches drawn, {os.path.getsize(fn) / 1000:.0f} KB; straight km {sum(i[1] for i in info):.0f}, road km {sum(i[2] for i in info):.0f}')
    for b in sorted(bad, reverse=True): print('STRAIGHT %.1f km %s %s %s: %s' % b)
    print('longest detours'); [print('  %.2fx, %.1f km straight, %.1f km by road, ends off by %.0f and %.0f m: %s %s %s' % i) for i in sorted(info, reverse=True)[:25]]


if __name__ == '__main__':
    main(sys.argv[1:])
