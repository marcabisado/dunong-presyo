# Builds the ride map: data/commute/rides/, the roads Commute Mo uses to draw provincial buses along the real highway and
# jeeps along real streets in the cities outside the street map (data/commute/roads/, which covers Metro Manila and the provinces around it).
# Usage: python3 -I tools/commute/rides.py EXPORT.json [EXPORT.json ...]
#
# The exports come from https://overpass-turbo.eu (Export > "raw data directly from Overpass API", then save the page).
# Overpass cannot be reached from a Claude session, so they are made by hand. Two kinds:
#  1. National highways, one export per part of the country (Dec 23, 2026: north Luzon 15.0,119.3,21.2,122.6; south Luzon
#     12.0,119.9,15.0,124.6; Visayas 9.0,121.8,12.8,126.7; Mindanao 4.5,118.9,9.0,126.7; Palawan 7.8,116.9,12.0,119.9):
#       [out:json][timeout:900][maxsize:1073741824][bbox:SOUTH,WEST,NORTH,EAST];
#       way[highway~"^(trunk|primary|secondary)(_link)?$"];
#       out tags geom;
#  2. Every street a jeep may use, in the small boxes where local routes run outside the street map (run this tool with
#     "boxes" as the only argument to print the boxes for today's route data):
#       [out:json][timeout:900][maxsize:1073741824];
#       ( way(S,W,N,E); way(S,W,N,E); ... )->.a;
#       way.a[highway~"^(trunk|primary|secondary|tertiary|unclassified|residential|living_street)(_link)?$"];
#       out tags geom;
#
# What is kept: only roads near a stretch of a route that the street map cannot draw, which is a stretch with a point outside
# the street map, or one longer than LONG km anywhere (provincial buses have points 2 km apart). "Near" is NEAR m, or WIDE times
# the stretch's length for long ones, because a mountain road strays far from the straight line between two points.
# Roads are cut where they meet and into pieces of at most PIECE m, so the app finds a road from the tile under a point.
#
# Output: data/commute/rides/<y>_<x>.json in the same format as the street tiles ({"n":[""],"e":[[flags, 0, line]]}) and
# index.json {"tile": 0.05, "tiles": [[y, x], ...]}. Flags: class (0 motorway, 1 trunk, 2 primary, 3 secondary, 4 tertiary,
# 5 unclassified, 6 residential, 7 living street) | 64 a vehicle may use it | 128 one-way | 512 a ramp or link.
# Data: OpenStreetMap contributors (ODbL).
import json, math, os, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', '..', 'data', 'commute')
TILE = 0.05      # tile size in degrees (about 5.5 km)
ROADS_TILE = 0.025
LONG = 1.5       # km: the street map is not used for stretches longer than this (TR_MAX in assets/commute.js)
MAX = 3.0        # km: longer stretches stay straight lines (RIDE_MAX in assets/commute.js)
NEAR = 250; WIDE = 0.4
PIECE = 800      # m
TOL = 4.0        # simplify lines to about 4 m
CELL = 0.002     # grid for "near a route" (about 220 m)
CLS = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street']
RAIL = {'lrt1', 'lrt2', 'mrt3', 'pnr', 'rail', 'train', 'ferry', 'mrt7', 'subway'}


def km(a, b):
    return math.hypot((b[0] - a[0]) * 111.195, (b[1] - a[1]) * 111.195 * math.cos(math.radians((a[0] + b[0]) / 2)))


def gaps():
    """Stretches of routes the street map cannot draw: (a, b, km), each pair once."""
    have = {(y, x) for y, x in json.load(open(os.path.join(DATA, 'roads', 'index.json')))['tiles']}
    cov = lambda p: (math.floor(p[0] / ROADS_TILE), math.floor(p[1] / ROADS_TILE)) in have
    files = [('jeepney-routes.json', True), ('osm-routes.json', False), ('extra-routes.json', False)]
    files += [(os.path.join('packs', k['key'] + '.json'), False) for k in json.load(open(os.path.join(DATA, 'packs', 'index.json')))['packs']]
    out = {}; modes = Counter()
    for f, old in files:
        d = json.load(open(os.path.join(DATA, f)))
        P = [(s[1], s[2]) if old else (s[0], s[1]) for s in d['stops']]
        for r in d['routes']:
            ids = next((v for v in r if isinstance(v, list) and len(v) > 1 and isinstance(v[0], int)), None)
            mode = 'jeep' if old else r[2]
            if not ids or mode in RAIL: continue
            modes[mode] += 1
            for i, j in zip(ids, ids[1:]):
                a, b = P[i], P[j]; d_ = km(a, b)
                if d_ < 0.03 or d_ > MAX: continue
                if d_ <= LONG and cov(a) and cov(b): continue
                out[(a, b) if a < b else (b, a)] = d_
    return [(a, b, d_) for (a, b), d_ in out.items()], modes


def near_cells(G):
    """Grid cells within reach of a stretch."""
    S = set()
    for a, b, d_ in G:
        w = max(NEAR, WIDE * d_ * 1000) + CELL * 111195 * 0.75
        cx = math.cos(math.radians(a[0])) * 111195; cy = 111195
        ax, ay, bx, by = a[1] * cx, a[0] * cy, b[1] * cx, b[0] * cy; vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy
        y0 = math.floor((min(a[0], b[0]) - w / cy) / CELL); y1 = math.floor((max(a[0], b[0]) + w / cy) / CELL)
        x0 = math.floor((min(a[1], b[1]) - w / cx) / CELL); x1 = math.floor((max(a[1], b[1]) + w / cx) / CELL)
        for y in range(y0, y1 + 1):
            py = (y + .5) * CELL * cy - ay
            for x in range(x0, x1 + 1):
                px = (x + .5) * CELL * cx - ax
                t = max(0.0, min(1.0, (px * vx + py * vy) / L)) if L else 0.0
                if (px - vx * t) ** 2 + (py - vy * t) ** 2 <= w * w: S.add((y, x))
    return S


def boxes():
    """The boxes for export kind 2: street-map-sized tiles that hold a local route outside the street map, joined into rectangles."""
    have = {(y, x) for y, x in json.load(open(os.path.join(DATA, 'roads', 'index.json')))['tiles']}
    need = set(); T = ROADS_TILE; pad = 0.003
    for k in json.load(open(os.path.join(DATA, 'packs', 'index.json')))['packs']:
        d = json.load(open(os.path.join(DATA, 'packs', k['key'] + '.json'))); P = [(s[0], s[1]) for s in d['stops']]
        for r in d['routes']:
            ids = next((v for v in r if isinstance(v, list) and len(v) > 1 and isinstance(v[0], int)), None)
            if not ids or r[2] in RAIL or r[2] in ('prov', 'p2p'): continue
            for i, j in zip(ids, ids[1:]):
                a, b = P[i], P[j]; d_ = km(a, b)
                if d_ > 4 or all((math.floor(p[0] / T), math.floor(p[1] / T)) in have for p in (a, b)): continue
                n = max(1, math.ceil(d_ / 0.4))
                for q in range(n + 1):
                    la = a[0] + (b[0] - a[0]) * q / n; lo = a[1] + (b[1] - a[1]) * q / n
                    for dy in (-pad, pad):
                        for dx in (-pad, pad): need.add((math.floor((la + dy) / T), math.floor((lo + dx) / T)))
    left = set(need)
    for y, x in sorted(need):
        if (y, x) not in left: continue
        x1 = x
        while (y, x1 + 1) in left: x1 += 1
        y1 = y
        while all((y1 + 1, q) in left for q in range(x, x1 + 1)): y1 += 1
        for p in range(y, y1 + 1):
            for q in range(x, x1 + 1): left.discard((p, q))
        print(f'  way({round(y * T, 3)},{round(x * T, 3)},{round((y1 + 1) * T, 3)},{round((x1 + 1) * T, 3)});')


def enc(pts):
    out = []; plat = plng = 0
    for lat, lng in pts:
        for v, pv in ((lat, plat), (lng, plng)):
            d = v - pv; d = ~(d << 1) if d < 0 else d << 1
            while d >= 0x20:
                out.append(chr((0x20 | (d & 0x1f)) + 63)); d >>= 5
            out.append(chr(d + 63))
        plat, plng = lat, lng
    return ''.join(out)


def simplify(pts, tol):
    if len(pts) < 3: return pts
    cx = math.cos(math.radians(pts[0][0])) * 111195; cy = 111195
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop()
        ax, ay = pts[a][1] * cx, pts[a][0] * cy; vx, vy = pts[b][1] * cx - ax, pts[b][0] * cy - ay; L = vx * vx + vy * vy; far = 0; at = -1
        for k in range(a + 1, b):
            px, py = pts[k][1] * cx - ax, pts[k][0] * cy - ay
            t = max(0, min(1, (px * vx + py * vy) / L)) if L else 0
            d = (px - vx * t) ** 2 + (py - vy * t) ** 2
            if d > far: far, at = d, k
        if far > tol * tol:
            keep[at] = True; st += [(a, at), (at, b)]
    return [p for p, k in zip(pts, keep) if k]


def main(srcs):
    G, modes = gaps(); S = near_cells(G)
    print(f'{len(G)} stretches to draw ({round(sum(g[2] for g in G))} km of straight lines), {len(S)} grid cells near them; routes by kind: {dict(modes)}', flush=True)
    cell = lambda p: (math.floor(p[0] / CELL), math.floor(p[1] / CELL))
    ways = {}
    for f in srcs:
        n = 0
        for e in json.load(open(f))['elements']:
            g = e.get('geometry'); t = e.get('tags') or {}
            if e['type'] != 'way' or not g or len(g) < 2 or e['id'] in ways: continue
            h = t.get('highway', ''); link = h.endswith('_link'); h = h[:-5] if link else h
            if h not in CLS or t.get('area') == 'yes' or t.get('access') in ('no', 'private') or t.get('motor_vehicle') == 'no': continue
            pts = [(p['lat'], p['lon']) for p in g]
            if not any(cell(p) in S for p in pts): continue
            ow = t.get('oneway'); one = ow in ('yes', '1', 'true', '-1') or (ow is None and t.get('junction') in ('roundabout', 'circular'))
            if ow == '-1': pts.reverse()
            ways[e['id']] = (CLS.index(h) | 64 | (128 if one else 0) | (512 if link else 0), pts); n += 1
        print(f'  {os.path.basename(f)}: {n} roads kept', flush=True)
    use = Counter()
    for f, pts in ways.values():
        for p in pts: use[p] += 1
        use[pts[0]] += 1; use[pts[-1]] += 1
    tiles = {}; edges = 0; total_km = 0
    for f, pts in ways.values():
        a = 0; run = 0.0
        for k in range(1, len(pts)):
            run += km(pts[k - 1], pts[k]) * 1000
            if k == len(pts) - 1 or use[pts[k]] > 1 or run >= PIECE:
                part = pts[a:k + 1]; a = k; L = run; run = 0.0
                if not any(cell(p) in S for p in part): continue
                q = [(round(la * 1e5), round(lo * 1e5)) for la, lo in simplify(part, TOL)]
                q = [p for i, p in enumerate(q) if i == 0 or p != q[i - 1]]
                if len(q) < 2: continue
                mid = q[len(q) // 2]; key = (math.floor(mid[0] / 1e5 / TILE), math.floor(mid[1] / 1e5 / TILE))
                tiles.setdefault(key, []).append([f, 0, enc(q)]); edges += 1; total_km += L / 1000
    out = os.path.join(DATA, 'rides'); os.makedirs(out, exist_ok=True)
    for fn in os.listdir(out):
        if fn.endswith('.json'): os.remove(os.path.join(out, fn))
    total = 0; big = 0
    for (ty, tx), E in sorted(tiles.items()):
        s = json.dumps({'n': [''], 'e': E}, separators=(',', ':')); total += len(s); big = max(big, len(s))
        open(os.path.join(out, f'{ty}_{tx}.json'), 'w').write(s)
    json.dump({'tile': TILE, 'tiles': sorted([y, x] for y, x in tiles), 'src': 'Roads from OpenStreetMap contributors (ODbL)'},
              open(os.path.join(out, 'index.json'), 'w'), separators=(',', ':'))
    print(f'{len(ways)} roads -> {edges} pieces, {round(total_km)} km, {len(tiles)} tiles, {round(total / 1e6, 2)} MB (largest tile {round(big / 1000)} KB)')


if __name__ == '__main__':
    if sys.argv[1:] == ['boxes']: boxes()
    else: main(sys.argv[1:])
