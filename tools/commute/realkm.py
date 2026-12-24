# Corrects route distances (and so fares and travel times) on stretches of more than 3 km between two points.
# The app takes a hop as its straight line times one factor per route (f). f comes from the length of the route's mapped path, so the
# TOTAL is right when that path is whole, but where the path has a hole (PITX to Ormoc: 98 km of nothing between Ormoc and Catbalogan)
# the hole was counted as a straight line. longgaps.json has the real road for each long hop. For each route with one:
#   hole in the path:  the hop gets its road length, and the rest of the route keeps its own length. The route gets longer.
#   path is whole:     the total stays. The hop gets its road length and the rest gives up the difference, so only the split changes.
#   typed in by hand:  (extra-routes.json) the factor was a guess, so the hop gets its road length and the rest keeps the factor.
# How the two are told apart: routes without mapped stops were sampled every 2 km outside Metro Manila (osm.py), so there a hop over
# 3 km is a hole. Otherwise the path is whole when the route is longer than its straight lines by at least half of what the road adds.
# Output: "km" in extra-routes.json and in each pack, "km_osm" in extra-routes.json (for osm-routes.json):
#   [[route number, factor for the other hops, [[hop number, km], ...]], ...]
# Usage: python3 -I tools/commute/realkm.py     (after longgaps.py; run it again after extra.py or packs.py, which rewrite those files)
import json, math, os, statistics, sys

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', '..', 'data', 'commute')
MIN = 3.0


def km(a, b):
    p = math.radians; q = math.sin(p(b[0] - a[0]) / 2) ** 2 + math.cos(p(a[0])) * math.cos(p(b[0])) * math.sin(p(b[1] - a[1]) / 2) ** 2
    return 12742 * math.asin(math.sqrt(q))


def in_mm(p): return 14.34 < p[0] < 14.79 and 120.90 < p[1] < 121.14


def length(s):
    pts = []; i = la = lo = 0
    while i < len(s):
        v = []
        for _ in (0, 1):
            r = sh = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
                if b < 32: break
            v.append(~(r >> 1) if r & 1 else r >> 1)
        la += v[0]; lo += v[1]; pts.append((la / 1e5, lo / 1e5))
    return sum(km(a, b) for a, b in zip(pts, pts[1:]))


def fix(routes, P, G, typed, log):
    out = []; e5 = lambda p: f'{round(p[0] * 1e5)},{round(p[1] * 1e5)}'
    for ri, r in enumerate(routes):
        f, ids = r[5], r[6]
        if r[2] == 'ferry': continue
        hop = [km(P[a], P[b]) for a, b in zip(ids, ids[1:])]
        L = {k: length(G[e5(P[ids[k]]) + '>' + e5(P[ids[k + 1]])]) for k in range(len(hop)) if e5(P[ids[k]]) + '>' + e5(P[ids[k + 1]]) in G}
        if not L: continue
        total = sum(hop) * f; J = sum(hop[k] for k in L); rest = sum(hop) - J; need = sum(L.values()) - J; how = 'typed'; g = f
        if not typed(r):
            sampled = len(hop) >= 8 and statistics.median(hop) < 2.6 and sum(1.5 < h < 2.6 for h in hop) > len(hop) * .5
            hole = {k for k in L if sampled and not (in_mm(P[ids[k]]) or in_mm(P[ids[k + 1]]))}
            whole = [k for k in L if k not in hole]; base = total - sum(hop[k] for k in hole); needw = sum(L[k] - hop[k] for k in whole)
            straight = sum(hop) - sum(hop[k] for k in hole); how = 'hole' if hole else 'whole'
            if whole and base - straight < .5 * needw: how = 'hole'; left = base - sum(hop[k] for k in whole)      # the path had a hole there too
            elif whole:                                                                                             # whole: keep the total
                room = base - straight; s = min(1, room / needw) if needw > 0 else 1
                for k in whole: L[k] = hop[k] + (L[k] - hop[k]) * s
                left = base - sum(L[k] for k in whole)
            else: left = base
            if how == 'whole' and left > 1.6 * rest: continue   # the mapped path is longer than the quickest road: it knows better, leave the route alone
            g = max(1.0, left / rest) if rest > .01 else 1.0
        new = rest * g + sum(L.values())
        out.append([ri, round(g, 3), [[k, round(v, 2)] for k, v in sorted(L.items())]]); log.append((new - total, how, r[2], r[0], total, new, r[7] if len(r) > 7 else None))
    return out


def main():
    rd = lambda f: json.load(open(os.path.join(DATA, f)))
    def wr(f, d): json.dump(d, open(os.path.join(DATA, f), 'w'), ensure_ascii=False, separators=(',', ':'))
    G = rd('longgaps.json')['g']; log = []
    ex = rd('extra-routes.json'); osm = rd('osm-routes.json'); drop = set(ex.get('drop', []))
    ex['km_osm'] = [x for x in fix(osm['routes'], osm['stops'], G, lambda r: False, log) if osm['routes'][x[0]][0] not in drop]
    log[:] = [x for x in log if x[3] not in drop]
    ex['km'] = fix(ex['routes'], ex['stops'], G, lambda r: r[8] == 'manual' if len(r) > 8 else True, log); wr('extra-routes.json', ex)
    for k in rd('packs/index.json')['packs']:
        f = 'packs/' + k['key'] + '.json'; d = rd(f); d['km'] = fix(d['routes'], d['stops'], G, lambda r: False, log)
        if not d['km']: del d['km']
        wr(f, d)
    log.sort(key=lambda x: -abs(x[0])); print(len(log), 'routes with a long stretch;', sum(abs(x[0]) >= 1 for x in log), 'change by 1 km or more')
    for d, how, mode, n, a, b, c in log:
        if abs(d) >= 1: print(f'{d:+6.0f} km  {a:4.0f} -> {b:4.0f}  {how:5} {mode:4} {n}' + (f'  (fixed fare {c})' if c else ''))


if __name__ == '__main__':
    main()
