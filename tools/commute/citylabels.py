# Corrects the town in the labels of the search places (data/commute/search/), for places in towns that search.py does not know.
# search.py gives each place the town of the nearest entry in places.json, which covers Metro Manila, Bulacan, Pampanga, Cavite and
# Laguna only. So a church in Parola, Cainta was "Pasig", all of San Mateo was "Quezon City" or "Marikina", and typing "Parola, Cainta"
# suggested nothing. Here a place inside the boundary of a town that is not in that list gets that town's name.
# Labels between two towns that are both in the list stay (borders in the map are simplified, and Makati and Taguig differ on the
# barangays that moved). Rizal towns are written alone ("Cainta"), others with their province ("Talisay, Batangas").
# Rizal, Batangas and Quezon places also move from the ncr files to r4a, where a tricycle ride is offered.
# Boundaries: github.com/faeldon/philippines-json-maps (MIT; from PSA and NAMRIA), PSGC 3Q 2026, medium resolution.
# Usage: python3 -I tools/commute/citylabels.py PATH/philippines-json-maps/latest/geojson     (after search.py; needs shapely). A second run changes nothing.
import collections, glob, json, os, re, sys, unicodedata
from shapely import STRtree
from shapely.geometry import Point, shape

SEARCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'commute', 'search')
CORE = {'Bulacan', 'Pampanga', 'Cavite', 'Laguna'}   # and Metro Manila
# areas people name that no source has as a place: [name, detail, town, lat, lng, type]
EXTRA = [['Parola', '', 'Cainta', 14.57596, 121.1163, 'n']]   # at Terminal Parola (OpenStreetMap)
norm = lambda s: re.sub(r'[^a-z0-9ñ]+', '', s.lower())


def main(src):
    prov = {}; A = []
    for f in glob.glob(src + '/regions/medres/*.json'):
        for x in json.load(open(f))['features']: prov[x['properties']['adm2_psgc']] = x['properties'].get('adm2_en') or ''
    for f in glob.glob(src + '/provdists/medres/*.json'):
        for x in json.load(open(f))['features']:
            p = x['properties']
            if p['adm1_psgc'] // 100000000 in (3, 4, 13): A.append((shape(x['geometry']).buffer(0), p['adm3_en'], prov.get(p['adm2_psgc'], ''), p['adm1_psgc'] // 100000000))
    tree = STRtree([a[0] for a in A])

    def town(lat, lng):
        q = Point(lng, lat)
        for i in tree.query(q):
            if A[i][0].contains(q): return A[i]

    def label(a):
        n = re.sub(r'^City of (.+)$', r'\1 City', re.sub(r'\s*\(.*?\)', '', a[1])).replace('Sto.', 'Santo')
        return n if a[2] == 'Rizal' else f'{n}, {a[2]}'

    ix = json.load(open(SEARCH + '/index.json')); cities = ix['cities']; rows = []; n = collections.Counter()
    for rg, files in ix['regions'].items():
        for k in files:
            for r in json.load(open(f'{SEARCH}/{rg}/{k}.json')):
                c = cities[r[2]]; a = town(r[3], r[4]); g = rg
                if a and a[3] != 13 and a[2] not in CORE:
                    new = label(a); g = 'r3' if a[3] == 3 else 'r4a'
                    if new != c or g != rg: n[(c, new)] += 1; c = new
                rows.append([g, k, r[0], r[1], c, r[3], r[4], r[5]])
    have = {(norm(r[2]), norm(r[3]), r[4]) for r in rows}
    for name, ctx, c, la, lo, ty in EXTRA:
        if (norm(name), norm(ctx), c) not in have: rows.append(['r4a', None, name, ctx, c, la, lo, ty]); n[('added', name + ', ' + c)] += 1
    if not n: print('nothing to change'); return
    # two places that now share one label (the app would show only the first) get the street beside them, as search.py does
    cos = 107.6 / 111.2; streets = collections.defaultdict(list); lab = set(); same = 0
    for r in rows:
        if r[7] == 'r': streets[r[4]].append(r)
    for r in rows:
        k = (norm(r[2]), norm(r[3]), r[4])
        if k in lab:
            c = sorted((((s[5] - r[5]) ** 2 + ((s[6] - r[6]) * cos) ** 2) ** .5 * 111.2, s[2]) for s in streets[r[4]] if norm(s[2]) != norm(r[2]))
            for d, s in c[:6]:
                if (norm(r[2]), norm(s), r[4]) not in lab and d < 1: r[3] = s; same += 1; break
            k = (norm(r[2]), norm(r[3]), r[4])
        lab.add(k)
    print(same, 'places given a street to tell them apart')
    cs = sorted({r[4] for r in rows}); cix = {c: i for i, c in enumerate(cs)}; files = collections.defaultdict(list)
    key = lambda s, m: ''.join(ch if 'a' <= ch <= 'z' else '0' for ch in (norm(s) + '__')[:m])
    split = {(rg, k[0]) for rg, ks in ix['regions'].items() for k in ks if len(k) > 1}
    for g, k, name, ctx, c, la, lo, ty in rows:
        k = key(name, 2 if (g, key(name, 1)) in split else 1); files[(g, k)].append([name, ctx, cix[c], la, lo, ty])
    old = {(rg, k) for rg, ks in ix['regions'].items() for k in ks}
    for rg, k in old - set(files): os.remove(f'{SEARCH}/{rg}/{k}.json')
    for (rg, k), rs in files.items():
        rs.sort(key=lambda r: (r[0].lower(), r[1])); json.dump(rs, open(f'{SEARCH}/{rg}/{k}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    ix['regions'] = {rg: sorted(k for r, k in files if r == rg) for rg in ix['regions']}; ix['cities'] = cs
    if 'philippines-json-maps' not in ix['src']: ix['src'] += '; town boundaries from faeldon/philippines-json-maps (MIT)'
    json.dump(ix, open(SEARCH + '/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(sum(n.values()), 'places relabeled of', len(rows)); print(n.most_common(25)); print('towns now', len(cs), [c for c in cs if c not in cities])
    print('largest files', sorted(((os.path.getsize(f) // 1000, os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f)) for f in glob.glob(SEARCH + '/*/*.json')), reverse=True)[:4])


if __name__ == '__main__': main(sys.argv[1])
