# Builds data/commute/bus-stops.json: the real bus stops and terminals mapped in OpenStreetMap, so Commute Mo can name a
# stop after the bus stop people actually stand at, and can let city buses pick up at the few bus stops on an expressway.
# Usage: python3 -I tools/commute/busstops.py EXPORT.json [data/commute/bus-stops.json]
#
# EXPORT.json is an Overpass export (ODbL) of the rectangle that holds Metro Manila, Bulacan, Pampanga, Cavite, Laguna and
# Rizal. Run this at overpass-turbo.eu and choose Export > raw OSM data:
#   [out:json][timeout:180][bbox:13.9,120.3,15.35,121.75];
#   (nwr[highway=bus_stop];nwr[public_transport=platform][bus=yes];nwr[amenity=bus_station];);
#   out center tags;
#
# What is kept (the file stays small because the app saves it for offline use):
# - only named stops, and only those within NEAR km of a stop on one of our routes (a name is of no use anywhere else);
# - stops with the same name within SAME km become one point (the two sides of a road, the bays of one terminal);
# - terminals that data/commute/places.json already has under the same name are left out.
# Each row is [name, lat, lng] for a curbside bus stop and [name, lat, lng, 1] for a terminal (amenity=bus_station).
# Which stops are on an expressway is worked out in the app (busStops in assets/commute.js), from the routes that pass them.
import json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
NEAR, SAME = 0.3, 0.15
# names that say nothing ("Bus Stop", "Waiting Shed", "Loading and Unloading Area")
DULL = re.compile(r'^(?:(?:bus|jeep(?:ney)?|puj|uv(?: express)?|fx|van|tricycle|public|transport|passenger|loading|unloading|and|&|/|area|zone|bay|only|no|stop|stops|station|terminal|waiting|shed|shelter|pick[- ]?up|drop[- ]?off|point|here|\d+)[\s.,-]*)+$', re.I)


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))


class Grid:
    """points in 0.005 degree cells, for 'anything within r km of here?'"""
    def __init__(self): self.c = {}
    def add(self, p, v=None): self.c.setdefault((math.floor(p[0] / 0.005), math.floor(p[1] / 0.005)), []).append((p, v))
    def near(self, p, r):
        a, b = math.floor(p[0] / 0.005), math.floor(p[1] / 0.005); n = int(r / 0.5) + 1
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                for q, v in self.c.get((a + i, b + j), ()):
                    d = hav(p, q)
                    if d <= r: yield d, q, v


def route_stops():
    """every stop of every route the app can load"""
    D = os.path.join(ROOT, 'data', 'commute'); out = []
    for lat, lng, *_ in json.load(open(os.path.join(D, 'osm-routes.json')))['stops']: out.append((lat, lng))
    for _, lat, lng in json.load(open(os.path.join(D, 'jeepney-routes.json')))['stops']: out.append((lat, lng))
    for lat, lng, *_ in json.load(open(os.path.join(D, 'extra-routes.json')))['stops']: out.append((lat, lng))
    for k in json.load(open(os.path.join(D, 'packs', 'index.json')))['packs']:
        for lat, lng, *_ in json.load(open(os.path.join(D, 'packs', k['key'] + '.json')))['stops']: out.append((lat, lng))
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src = args[0]; out = args[1] if len(args) > 1 else os.path.join(ROOT, 'data', 'commute', 'bus-stops.json')
    ex = json.load(open(src, encoding='utf-8'))
    rs = Grid()
    for p in route_stops(): rs.add(p)
    have = Grid()
    for n, _, lat, lng, *_ in json.load(open(os.path.join(ROOT, 'data', 'commute', 'places.json')))['places']: have.add((lat, lng), n.lower())

    rows = []; seen = {'all': 0, 'noname': 0, 'dull': 0, 'far': 0, 'rail': 0}
    for e in ex['elements']:
        t = e.get('tags') or {}; seen['all'] += 1
        p = (e['lat'], e['lon']) if 'lat' in e else (e['center']['lat'], e['center']['lon']) if 'center' in e else None
        if not p: continue
        name = re.sub(r'\s+', ' ', t.get('name') or '').strip()
        if not name: seen['noname'] += 1; continue
        if len(name) < 3 or DULL.match(name): seen['dull'] += 1; continue
        # a platform of a train station that is also tagged for buses is not a curbside stop
        if t.get('railway') or t.get('train') == 'yes' or t.get('light_rail') == 'yes' or t.get('subway') == 'yes': seen['rail'] += 1; continue
        if not any(True for _ in rs.near(p, NEAR)): seen['far'] += 1; continue
        kind = 1 if t.get('amenity') == 'bus_station' or t.get('public_transport') == 'station' else 0
        rows.append([name, p[0], p[1], kind])

    # one point per name: stops of the same name within SAME km are joined at their middle
    rows.sort(key=lambda r: (r[0].lower(), -r[3], r[1], r[2])); merged = []; g = {}
    for name, lat, lng, kind in rows:
        k = name.lower(); hit = None
        for m in g.get(k, ()):
            if hav((m['lat'] / m['n'], m['lng'] / m['n']), (lat, lng)) <= SAME: hit = m; break
        if hit: hit['lat'] += lat; hit['lng'] += lng; hit['n'] += 1; hit['kind'] = max(hit['kind'], kind)
        else: m = {'name': name, 'lat': lat, 'lng': lng, 'n': 1, 'kind': kind}; g.setdefault(k, []).append(m); merged.append(m)
    final = []; dup = 0
    for m in merged:
        p = (m['lat'] / m['n'], m['lng'] / m['n'])
        if m['kind'] and any(v == m['name'].lower() for _, _, v in have.near(p, 0.25)): dup += 1; continue
        final.append([m['name'], round(p[0], 5), round(p[1], 5)] + ([1] if m['kind'] else []))
    final.sort(key=lambda r: (r[1], r[2], r[0]))

    stamp = (ex.get('osm3s') or {}).get('timestamp_osm_base', '')
    json.dump({'src': 'OpenStreetMap contributors (ODbL), export ' + stamp, 'stops': final}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    k = sum(1 for r in final if len(r) > 3)
    print(seen, 'already in places.json:', dup)
    print(len(final), 'stops:', len(final) - k, 'curbside,', k, 'terminals;', os.path.getsize(out), 'bytes')


if __name__ == '__main__': main()
