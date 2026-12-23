# Builds the expressway map that Commute Mo uses to draw buses, UV Express and P2P along the real expressway.
# The street tiles (roads.py) leave expressways out, because nobody walks or rides a tricycle there; this small file fills that gap.
# Usage: python3 -I tools/commute/xways.py EXPORT.json [data/commute/expressways.json]
#
# EXPORT.json comes from https://overpass-turbo.eu (Run, then Export > "raw OSM data"), with this query:
#   [out:json][timeout:180][bbox:12.5,119.5,18.7,122.6];
#   way[highway~"^(motorway|motorway_link)$"];
#   out geom;
# The box is Luzon. Add another box (Cebu, Davao) when an expressway there carries a route.
#
# Output: {"src", "box":[south, west, north, east], "e":[[flags, line], ...]}
#   flags: 1 = one-way (travel only from the first point to the last), 2 = a ramp (motorway_link)
#   line:  Google encoded polyline, precision 5 (same as the street tiles)
# Ways are cut where they meet and joined again where only two pieces meet, so each line runs from one junction to the next.
# Data: OpenStreetMap contributors (ODbL).
import json, math, sys
from collections import Counter, defaultdict

TOL = 4.0  # simplify lines to about 4 m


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
    """Douglas-Peucker on (lat, lng) in degrees; tol in meters."""
    if len(pts) < 3: return pts
    cx = math.cos(math.radians(pts[0][0])) * 111195; cy = 111195
    keep = [False] * len(pts); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        a, b = st.pop()
        ax, ay = pts[a][1] * cx, pts[a][0] * cy; bx, by = pts[b][1] * cx, pts[b][0] * cy
        vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy; far = 0; at = -1
        for k in range(a + 1, b):
            px, py = pts[k][1] * cx - ax, pts[k][0] * cy - ay
            t = max(0, min(1, (px * vx + py * vy) / L)) if L else 0
            d = math.hypot(px - vx * t, py - vy * t)
            if d > far: far, at = d, k
        if far > tol:
            keep[at] = True; st += [(a, at), (at, b)]
    return [p for p, k in zip(pts, keep) if k]


def main(src, out):
    ways = [e for e in json.load(open(src))['elements'] if e['type'] == 'way' and e.get('geometry') and e.get('nodes')]
    use = Counter(n for w in ways for n in w['nodes'])
    for w in ways: use[w['nodes'][0]] += 1; use[w['nodes'][-1]] += 1   # a way's ends always stay as junctions for now
    pieces = []  # [one-way, ramp, node ids, points]
    for w in ways:
        t = w.get('tags', {}); link = t.get('highway') == 'motorway_link'; ow = t.get('oneway')
        one = ow in ('yes', '-1', '1', 'true') or (ow is None and not link)   # a motorway is one-way unless it says otherwise
        ns = w['nodes']; g = [(p['lat'], p['lon']) for p in w['geometry']]
        if ow == '-1': ns, g = ns[::-1], g[::-1]
        a = 0
        for k in range(1, len(ns)):
            if k == len(ns) - 1 or use[ns[k]] > 1:
                pieces.append([one, link, ns[a:k + 1], g[a:k + 1]]); a = k
    # join pieces that meet at a point where nothing else does (same kind, same direction of travel)
    alive = [True] * len(pieces)
    def touch():
        m = defaultdict(list)
        for i, p in enumerate(pieces):
            if alive[i]: m[p[2][0]].append(i); m[p[2][-1]].append(i)
        return m
    changed = True
    while changed:
        changed = False
        for n, ids in touch().items():
            if len(ids) != 2 or ids[0] == ids[1] or not (alive[ids[0]] and alive[ids[1]]): continue
            p, q = pieces[ids[0]], pieces[ids[1]]
            if p[0] != q[0] or p[1] != q[1]: continue
            if p[2][-1] == n and q[2][0] == n: a, b, ia, ib = p, q, ids[0], ids[1]
            elif q[2][-1] == n and p[2][0] == n: a, b, ia, ib = q, p, ids[1], ids[0]
            elif not p[0]:   # two-way pieces may be turned around to fit
                if p[2][0] == n: p[2].reverse(); p[3].reverse()
                if q[2][-1] == n: q[2].reverse(); q[3].reverse()
                a, b, ia, ib = p, q, ids[0], ids[1]
            else: continue   # two one-way pieces that both start or both end here: bad data, leave them
            if a[2][0] == b[2][-1]: continue   # would close a loop onto itself
            a[2] += b[2][1:]; a[3] += b[3][1:]; alive[ib] = False; changed = True
    E = []; km = 0; pts = 0
    for i, (one, link, ns, g) in enumerate(pieces):
        if not alive[i]: continue
        g = simplify(g, TOL); q = [(round(la * 1e5), round(lo * 1e5)) for la, lo in g]
        q = [p for k, p in enumerate(q) if k == 0 or p != q[k - 1]]
        if len(q) < 2: continue
        E.append([(1 if one else 0) | (2 if link else 0), enc(q)]); pts += len(q)
        km += sum(math.hypot((g[k][0] - g[k - 1][0]) * 111.195, (g[k][1] - g[k - 1][1]) * 111.195 * math.cos(math.radians(g[k][0]))) for k in range(1, len(g)))
    la = [p['lat'] for w in ways for p in w['geometry']]; lo = [p['lon'] for w in ways for p in w['geometry']]
    box = [math.floor(min(la) * 100) / 100, math.floor(min(lo) * 100) / 100, math.ceil(max(la) * 100) / 100, math.ceil(max(lo) * 100) / 100]
    json.dump({'src': 'Expressways and their ramps from OpenStreetMap contributors (ODbL)', 'box': box, 'e': E}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(ways)} ways -> {len(E)} lines, {pts} points, {round(km)} km, box {box}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'data/commute/expressways.json')
