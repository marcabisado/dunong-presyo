# Adds provincial jeep routes that LTFRB, the provinces or the towns have published by name (route lists and launch
# announcements), but that OpenStreetMap has no relation for. They fill the gaps the trip checker found in Pampanga,
# Bulacan and Cavite. A published route gives only its ends and a "via"; we draw the path ourselves along the street map
# (data/commute/roads/, OpenStreetMap via Overture), on national and provincial roads where we can, so the path is our
# estimate. Commute Mo labels these rides that way ("check the signboard").
#
# A route a commuter told us about goes here too, with the source 'rider' (its own label in the app).
#
# Writes into data/commute/extra-routes.json (routes with source 'lgu' or 'rider'; older ones are replaced), so run it
# again after tools/commute/extra.py. Then run xseg.py and realkm.py, whose lists go by route number.
# Usage: python3 -I tools/commute/lgu.py [data/commute/extra-routes.json]
import heapq, json, math, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data', 'commute', 'extra-routes.json')
ROADS = os.path.join(ROOT, 'data', 'commute', 'roads')

# Sources (each route names one):
SRC = {
    'b3-2020': 'LTFRB Region III route list for Bulacan, June 2020 (Bulacan Provincial Government, bulacan.gov.ph; Manila Bulletin, Jun 23, 2020)',
    'r3-2022': 'LTFRB Region III Libreng Sakay routes, 2022 (Philippine News Agency, pna.gov.ph/articles/1172953)',
    'r3-2023': 'LTFRB Region III modern jeepney routes, 2023 (SunStar Pampanga; Philippine News Agency, pna.gov.ph/articles/1188946)',
    'rider': 'Told to us by a commuter (Dec 24, 2026)',
    'gt-2026': 'General Trias e-jeepney launch, Apr 2026 (Radar PH)',
}

# Terminals and town centers: OpenStreetMap places already in data/commute/places.json.
P = {
    'Angat': (14.92822, 121.02953),               # Angat Public Market
    'Arayat': (15.14704, 120.76907),              # Arayat PUJ Central Terminal
    'Bacolor': (14.99845, 120.65319),             # Bacolor Jeepney Terminal
    'Balagtas': (14.8184, 120.9051),               # Balagtas Public Market
    'Baliwag': (14.9541, 120.90032),              # Baliuag Terminal
    'Bocaue': (14.79772, 120.92636),              # Bocaue Public Market
    'Bulakan': (14.7953, 120.87699),              # Bulakan–Balagtas Jeepney Terminal
    'Bustos': (14.95166, 120.91729),              # Bustos Public Market
    'Calumpit': (14.91396, 120.76475),            # Calumpit Municipal Hall
    'Floridablanca Municipal Hall': (14.97553, 120.52675),  # where the jeeps to Porac load (from a commuter)
    'Porac town proper': (15.06994, 120.5437),              # Porac end of the jeep to Floridablanca (from a commuter)
    'Dinalupihan town proper': (14.8674, 120.461),          # OpenStreetMap town center (data/commute/towns.json)
    'Floridablanca': (14.9746, 120.5277),          # Floridablanca town proper (as in extra.py)
    'Guagua': (14.96228, 120.6324),               # Guagua Public Market
    'Guiguinto': (14.8315, 120.86308),            # Tabang, Guiguinto (MacArthur Highway at the Plaridel road)
    'Hagonoy': (14.83381, 120.73288),             # Hagonoy Public Market
    'Lubao': (14.92638, 120.58937),               # Lubao Municipal Hall
    'Malolos': (14.85883, 120.8121),              # Malolos Central Transport Terminal
    'Marilao': (14.7741, 120.95916),              # Marilao Municipal Hall
    'Mexico': (15.06488, 120.72052),              # Mexico Public Market
    'Meycauayan': (14.73652, 120.95692),          # Meycauayan City Market
    'Obando': (14.70945, 120.93744),              # Old Obando Municipal Hall
    'Pandi': (14.86554, 120.95829),               # Pandi Municipal Hall
    'Plaridel': (14.88845, 120.86792),            # Plaridel Public Market
    'Porac': (15.07149, 120.5441),                # Porac Public Market
    'Pulilan': (14.90071, 120.86761),             # Pulilan Jeepney Terminal
    'San Fernando': (15.03001, 120.69399),        # San Fernando Public Market, downtown
    'San Miguel': (15.14699, 120.97872),          # San Miguel Public Market
    'San Rafael': (14.98073, 120.92445),          # San Rafael on Cagayan Valley Road
    'Santa Ana': (15.07592, 120.77496),           # Santa Ana church
    'Santa Maria': (14.82197, 120.96026),         # Santa Maria Public Market
    'Sasmuan': (14.93635, 120.62227),             # Sasmuan Municipal Hall
    'Siling Matanda': (14.90404, 120.98953),      # Siling Matanda Barangay Hall, Pandi
    'SJDM': (14.81035, 121.04778),                # San Jose del Monte City Hall
    'SM City Pampanga': (15.0536, 120.69949),
    'SM City Dasmariñas': (14.29999, 120.95785),  # SM City Dasmariñas Transport Terminal
    'Robinsons GenTri': (14.39609, 120.86446),    # Robinsons Place General Trias Transport Terminal
}

# (name, jeep type 'trad'/'mod'/None, source, [stops in order: a key of P]). Both directions are added.
# Left out: routes that run on an expressway (no stops on NLEX), barangay-to-barangay routes we can't place,
# and routes OpenStreetMap already has (Angeles–San Fernando, Santo Niño–Meycauayan, Porac–SM City Clark).
ROUTES = [
    # Bulacan (MacArthur Highway and the towns off it)
    ('Calumpit–Meycauayan via MacArthur Highway', 'trad', 'b3-2020', ['Calumpit', 'Malolos', 'Guiguinto', 'Balagtas', 'Bocaue', 'Marilao', 'Meycauayan']),
    ('Malolos–Meycauayan via MacArthur Highway', 'trad', 'b3-2020', ['Malolos', 'Guiguinto', 'Balagtas', 'Bocaue', 'Marilao', 'Meycauayan']),
    ('Hagonoy–Meycauayan via Malolos', 'trad', 'b3-2020', ['Hagonoy', 'Malolos', 'Guiguinto', 'Balagtas', 'Bocaue', 'Marilao', 'Meycauayan']),
    ('Hagonoy–Malolos', 'trad', 'b3-2020', ['Hagonoy', 'Malolos']),
    ('Baliwag–Meycauayan via Plaridel', 'trad', 'b3-2020', ['Baliwag', 'Plaridel', 'Guiguinto', 'Balagtas', 'Bocaue', 'Marilao', 'Meycauayan']),
    ('Calumpit–Plaridel', 'trad', 'b3-2020', ['Calumpit', 'Plaridel']),
    ('Malolos–Pulilan', 'trad', 'b3-2020', ['Malolos', 'Pulilan']),
    ('Bulakan–Malolos', 'trad', 'b3-2020', ['Bulakan', 'Malolos']),
    ('Bulakan–Obando', 'trad', 'b3-2020', ['Bulakan', 'Obando']),
    ('Angat–Santa Maria', 'trad', 'b3-2020', ['Angat', 'Santa Maria']),
    ('Angat–Baliwag via Bustos', 'trad', 'b3-2020', ['Angat', 'Bustos', 'Baliwag']),
    ('Baliwag–San Miguel', 'trad', 'b3-2020', ['Baliwag', 'San Rafael', 'San Miguel']),
    ('Marilao–San Jose del Monte', 'trad', 'b3-2020', ['Marilao', 'SJDM']),
    ('Balagtas–Siling Matanda via Pandi', 'trad', 'b3-2020', ['Balagtas', 'Pandi', 'Siling Matanda']),
    # Pampanga
    ('Lubao–San Fernando via Bacolor', 'mod', 'r3-2023', ['Lubao', 'Guagua', 'Bacolor', 'San Fernando']),
    ('Lubao–Guagua', 'mod', 'r3-2023', ['Lubao', 'Guagua']),
    ('San Fernando–Sasmuan via Guagua', 'mod', 'r3-2023', ['San Fernando', 'Bacolor', 'Guagua', 'Sasmuan']),
    ('Guagua–SM City Pampanga via Bacolor', 'mod', 'r3-2023', ['Guagua', 'Bacolor', 'San Fernando', 'SM City Pampanga']),
    ('Mexico–Porac via Megadike', None, 'r3-2022', ['Mexico', 'San Fernando', 'Porac']),
    ('Arayat–San Fernando via Santa Ana and Mexico', None, 'r3-2022', ['Arayat', 'Santa Ana', 'Mexico', 'San Fernando']),
    # Along the Angeles–Porac–Floridablanca–Dinalupihan Road (National Route 217). Both ends are from a commuter who knows the route.
    ('Floridablanca–Porac', None, 'rider', ['Floridablanca Municipal Hall', 'Porac town proper']),
    # Drawn on the highway itself, which passes about 2 km from Floridablanca town proper; we don't know if this jeep goes into town.
    ('Porac–Dinalupihan', None, 'rider', ['Porac town proper', 'Dinalupihan town proper']),
    # Cavite
    ('Robinsons Place General Trias–SM City Dasmariñas (e-jeep)', 'mod', 'gt-2026', ['Robinsons GenTri', 'SM City Dasmariñas']),
]

# Hand-entered jeep routes from tools/commute/extra.py that are drawn there as straight lines between towns: draw them
# along the roads too, so the planner doesn't think they pass places they don't (name -> stops in order).
REDRAW = {
    'Floridablanca–San Fernando via Guagua': ['Floridablanca', 'Guagua', 'Bacolor', 'San Fernando'],
}

STEP = 0.35  # km between stops; jeeps stop anywhere, so stops are just sample points along the path (like packs.py)
TS = 0.025
U = 1.11195  # meters per 1e-5 degree of latitude
# cost per meter by road class for a jeep: stay on national and provincial roads; never on an expressway
#      motorway trunk primary secondary tertiary unclass resid living service ped foot steps path track cycle bridle unknown
JEEP = [None, 1.0, 1.0, 1.1, 1.3, 1.8, 2.2, None, 3.0, None, None, None, None, 4.0, None, None, 2.5]


def hav(a, b):
    dl = math.radians(b[0] - a[0]); dn = math.radians(b[1] - a[1])
    x = math.sin(dl / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(dn / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


def dec(s):
    o = []; i = 0; la = lo = 0
    def n():
        nonlocal i
        r = sh = 0
        while True:
            b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
            if b < 32: break
        return ~(r >> 1) if r & 1 else r >> 1
    while i < len(s):
        la += n(); lo += n(); o.append((la, lo))
    return o


class Graph:
    def __init__(s):
        s.tiles = set(); s.adj = {}; s.have = {tuple(t) for t in json.load(open(os.path.join(ROADS, 'index.json')))['tiles']}

    def load(s, la0, lo0, la1, lo1):
        for y in range(math.floor(la0 / TS), math.floor(la1 / TS) + 1):
            for x in range(math.floor(lo0 / TS), math.floor(lo1 / TS) + 1):
                if (y, x) in s.tiles or (y, x) not in s.have: continue
                s.tiles.add((y, x))
                d = json.load(open(os.path.join(ROADS, f'{y}_{x}.json')))
                for f, ni, g in d['e']:
                    c = JEEP[f & 31]
                    if c is None or f & 512 and (f & 31) == 0: continue
                    p = dec(g); m = 0
                    for k in range(1, len(p)):
                        m += hav((p[k - 1][0] / 1e5, p[k - 1][1] / 1e5), (p[k][0] / 1e5, p[k][1] / 1e5))
                    a, b = p[0], p[-1]
                    if not f & 256: s.adj.setdefault(a, []).append((b, m * c, p))
                    if not f & 128: s.adj.setdefault(b, []).append((a, m * c, p[::-1]))

    def near(s, ll, km=0.4):
        # graph nodes within km of a point, with the distance to each (several, in case the nearest is a dead end)
        t = (round(ll[0] * 1e5), round(ll[1] * 1e5)); r = int(km * 1000); out = []
        for n in s.adj:
            if abs(n[0] - t[0]) > r or abs(n[1] - t[1]) > r * 1.1: continue
            d = hav(ll, (n[0] / 1e5, n[1] / 1e5))
            if d <= km: out.append((d, n))
        if not out: raise SystemExit(f'no road near {ll}')
        return sorted(out)[:40]

    def path(s, a, b):
        pad = 0.06
        s.load(min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)
        # start from any road near a (getting there costs like a back street), stop at the first road near b
        dist = {}; prev = {}; h = []
        for d, n in s.near(a):
            dist[n] = d * 3; prev[n] = None; heapq.heappush(h, (d * 3, n))
        goal = {n: d * 3 for d, n in s.near(b)}; best = None
        while h:
            d, u = heapq.heappop(h)
            if d > dist[u]: continue
            if best and d >= best[0]: break
            if u in goal and (best is None or d + goal[u] < best[0]): best = (d + goal[u], u)
            for v, w, p in s.adj.get(u, ()):
                nd = d + w
                if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = (u, p); heapq.heappush(h, (nd, v))
        if not best: raise SystemExit(f'no path {a} -> {b}')
        out = []; v = best[1]
        while prev[v]:
            u, p = prev[v]; out = list(p[1:]) + out; v = u
        return [a, (v[0] / 1e5, v[1] / 1e5)] + [(la / 1e5, lo / 1e5) for la, lo in out] + [b]


def sample(line, step):
    out = [line[0]]; acc = 0
    for a, b in zip(line, line[1:]):
        d = hav(a, b)
        while acc + d >= step:
            t = (step - acc) / d; a = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); d = hav(a, b); acc = 0
            out.append(a)
        acc += d
    if hav(out[-1], line[-1]) > 0.05: out.append(line[-1])
    else: out[-1] = line[-1]
    return out


def main():
    ex = json.load(open(OUT))
    S = ex['stops']
    keep = [r for r in ex['routes'] if (r[8] if len(r) > 8 else '') not in ('lgu', 'rider')]  # drop what an earlier run added
    G = Graph(); report = []

    def draw(keys):
        line = []
        for k1, k2 in zip(keys, keys[1:]):
            seg = G.path(P[k1], P[k2])
            line += seg if not line else seg[1:]
        ids = []
        for la, lo in sample(line, STEP):
            nm = ''
            for k in keys:
                if hav((la, lo), P[k]) < 0.2 and not any(S[i][2] == k for i in ids): nm = k; break
            ids.append(len(S)); S.append([round(la, 5), round(lo, 5), nm])
        return sum(hav(a, b) for a, b in zip(line, line[1:])), ids

    for name, keys in REDRAW.items():
        old = [r for r in keep if r[0] == name]
        if len(old) != 2: raise SystemExit(f'expected 2 copies of {name} in {OUT}')
        km, ids = draw(keys)
        old[0][6], old[1][6] = ids, ids[::-1]  # extra.py adds the route as written, then its reverse
        old[0][5] = old[1][5] = 1.0  # the path is now along the road, so no road-over-straight-line factor
        report.append(f'{km:6.1f} km  redrawn  {name}')
    for name, jt, src, keys in ROUTES:
        km, ids = draw(keys)
        for seq in (ids, ids[::-1]):
            keep.append([name, '', 'jeep', jt, 0, 1.0, seq, None, 'rider' if src == 'rider' else 'lgu', src])
        report.append(f'{km:6.1f} km (straight {hav(P[keys[0]], P[keys[-1]]):5.1f})  {len(ids):3d} stops  {name}')
    # keep only stops some route uses (xway holds osm-routes.json stop numbers, so it is left alone)
    used = sorted({i for r in keep for i in r[6]})
    remap = {o: n for n, o in enumerate(used)}
    for r in keep: r[6] = [remap[i] for i in r[6]]
    ex['stops'] = [S[o] for o in used]; ex['routes'] = keep
    ex['lgu_src'] = SRC
    if 'lgu.py' not in ex['src']:
        ex['src'] += '; provincial jeep routes named in LTFRB and LGU route lists, paths drawn by us on OpenStreetMap roads (tools/commute/lgu.py)'
    json.dump(ex, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('\n'.join(report)); print(len(ROUTES), 'routes added,', len(ex['stops']), 'stops in', OUT)


main()
