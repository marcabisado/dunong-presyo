# Builds data/commute/places.json: named landmarks and barangays from OpenStreetMap, each labeled with its city or town.
# Inputs are Overpass JSON exports (see README): POIs with "out center tags", and admin_level=6 boundaries with "out geom".
# Usage: python3 -I tools/commute/places.py pois.json boundaries.json data/commute/places.json
import json, math, re, sys
poi_f, bnd_f, out_f = sys.argv[1:4]
MM = {'Caloocan','Las Piñas','Makati','Malabon','Mandaluyong','Manila','Marikina','Muntinlupa','Navotas','Parañaque','Pasay','Pasig','Pateros','Quezon City','San Juan','Taguig','Valenzuela'}
CITIES = {'Angeles','Antipolo','Bacoor','Baliwag','Biñan','Cabuyao','Calamba','Carmona','Cavite City','Dasmariñas','General Trias','Imus','Mabalacat','Malolos','Meycauayan','San Fernando','San Jose del Monte','San Pablo','San Pedro','Santa Rosa','Tagaytay','Trece Martires'}
PROV = {}

def rings(rel):
    segs = [[(p['lat'], p['lon']) for p in m['geometry']] for m in rel['members'] if m['type'] == 'way' and m.get('role') in ('outer', '') and m.get('geometry')]
    out = []
    while segs:
        ring = segs.pop(0)
        grown = True
        while grown and ring[0] != ring[-1]:
            grown = False
            for i, s in enumerate(segs):
                if s[0] == ring[-1]: ring += s[1:]
                elif s[-1] == ring[-1]: ring += s[::-1][1:]
                elif s[-1] == ring[0]: ring = s[:-1] + ring
                elif s[0] == ring[0]: ring = s[::-1][:-1] + ring
                else: continue
                segs.pop(i); grown = True; break
        if len(ring) > 3: out.append(ring)
    return out

def inside(pt, ring):
    y, x = pt; c = False
    for (y1, x1), (y2, x2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

areas = []
for r in json.load(open(bnd_f))['elements']:
    nm = r['tags'].get('name')
    rs = rings(r)
    if not rs: continue
    allp = [p for g in rs for p in g]
    bb = (min(p[0] for p in allp), max(p[0] for p in allp), min(p[1] for p in allp), max(p[1] for p in allp))
    areas.append((nm, r['tags'].get('is_in:province', ''), bb, rs))

def city_of(lat, lng):
    for nm, prov, bb, rs in areas:
        if bb[0] <= lat <= bb[1] and bb[2] <= lng <= bb[3] and sum(inside((lat, lng), g) for g in rs) % 2:
            return nm
    return None

def hav(a, b):
    dl = math.radians(b[0] - a[0]); dn = math.radians(b[1] - a[1])
    x = math.sin(dl / 2) ** 2 + math.cos(math.radians(a[0])) * math.cos(math.radians(b[0])) * math.sin(dn / 2) ** 2
    return 12742 * math.asin(math.sqrt(x))

seen = {}; out = []
for e in json.load(open(poi_f))['elements']:
    t = e['tags']; nm = re.sub(r'\s+', ' ', t.get('name', '')).strip()
    if not nm or len(nm) < 3: continue
    lat = e.get('lat') or e.get('center', {}).get('lat'); lng = e.get('lon') or e.get('center', {}).get('lon')
    if lat is None: continue
    c = city_of(lat, lng)
    if c is None:
        # Angeles is an independent city with no admin_level 6 boundary inside the provinces
        if hav((lat, lng), (15.145, 120.5887)) < 6: c = 'Angeles'
        else: continue
    if nm.lower() == c.lower(): continue
    key = nm.lower()
    if any(hav((lat, lng), p) < 0.4 for p in seen.get(key, [])): continue
    seen.setdefault(key, []).append((lat, lng))
    label = c + (' City' if c in CITIES and not c.endswith('City') else '')
    out.append([nm, label, round(lat, 5), round(lng, 5), 0 if c in MM else 1])
out.sort(key=lambda r: (r[0].lower(), r[1]))
json.dump({'src': 'OpenStreetMap contributors (ODbL)', 'places': out}, open(out_f, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'places', sum(1 for r in out if r[1] == 'Parañaque'), 'in Parañaque')
