# Builds the extra search places for Commute Mo: data/commute/search/index.json and data/commute/search/<region>/<letter>.json.
# Sources: Overture Maps (tools/commute/overture.py): Places (Meta, Foursquare and others, CDLA-Permissive-2.0) and
# OpenStreetMap-derived streets, named buildings, land use and transit infrastructure (ODbL).
# Places already in data/commute/places.json are left out; the rest are labeled with the city of the nearest places.json entries.
# Usage: python3 -I tools/commute/search.py OVERTURE_DIR data/commute/places.json data/commute/search
import collections, json, math, os, re, shutil, sys
import pyarrow.parquet as pq
from scipy.spatial import cKDTree
from shapely import wkb
from shapely.strtree import STRtree
from shapely.geometry import Point

ov, core_f, out = sys.argv[1:4]
COS = math.cos(math.radians(14.6))
xy = lambda lat, lng: (lng * COS * 111.2, lat * 111.2)  # km
norm = lambda s: re.sub(r'[^a-z0-9ñ]+', '', s.lower())
REGIONS = {'PH-00': 'ncr', 'PH-03': 'r3', 'PH-40': 'r4a'}
TYPES = {'s': 'store', 'm': 'mall', 'f': 'food', 'e': 'school', 'h': 'health', 'g': 'government', 'w': 'worship', 'k': 'bank',
         'l': 'lodging', 't': 'transit', 'p': 'leisure', 'v': 'service', 'o': 'office', 'b': 'building', 'n': 'subdivision', 'r': 'street'}

# ---------- core places: city labels and the area we cover ----------
core = json.load(open(core_f))['places']
cpts = [xy(r[2], r[3]) for r in core]
ctree = cKDTree(cpts)
core_keys = collections.defaultdict(list)
for r in core: core_keys[norm(r[0])].append(xy(r[2], r[3]))

# region of each city label: majority of the Overture division areas its places.json entries fall in
areas = [(wkb.loads(g), rg) for g, rg, st in zip(*[pq.read_table(f'{ov}/divareas.parquet', columns=[c]).column(0).to_pylist() for c in ('geometry', 'region', 'subtype')]) if st in ('locality', 'county', 'region') and rg in REGIONS]
atree = STRtree([a[0] for a in areas])
votes = collections.defaultdict(collections.Counter)
for r in core:
    for i in atree.query(Point(r[3], r[2]), predicate='within'):
        votes[r[1]][REGIONS[areas[i][1]]] += 1
CITY_REGION = {c: (v.most_common(1)[0][0] if v else None) for c, v in votes.items()}
for r in core:
    if r[1] not in CITY_REGION: CITY_REGION[r[1]] = 'ncr' if not r[4] else None

def city_of(lat, lng):
    """City of the nearest places.json entries (majority of the 5 nearest within 3 km), or None outside the area we cover."""
    d, ix = ctree.query(xy(lat, lng), k=5, distance_upper_bound=3)
    labs = [core[i][1] for dd, i in zip(d, ix) if dd != float('inf')]
    if not labs: return None
    return collections.Counter(labs).most_common(1)[0][0] if len(labs) > 2 else labs[0]

def rows(name, cols=('names', 'class', 'subtype', 'bbox')):
    t = pq.read_table(f'{ov}/{name}.parquet', columns=list(cols)).to_pylist()
    for r in t:
        nm = re.sub(r'\s+', ' ', (r['names'] or {}).get('primary') or '').strip()
        b = r['bbox']
        yield nm, (b['ymin'] + b['ymax']) / 2, (b['xmin'] + b['xmax']) / 2, r

# lot and block codes like "B3L4" or "A-12" (case-sensitive so "7-Eleven" stays), and generic words
JUNK = re.compile(r'^([A-Z]{0,3}[-\s]?\d+[A-Z0-9\s-]*|(?i:blk.*|block \d.*|lot \d.*|phase \d.*|bldg\.? ?\d*|building ?\d*|house|bahay|tindahan|store|sari[- ]sari store|unnamed.*|no name|n/?a|private|.*\?.*))$')
def ok_name(nm):
    return 3 <= len(nm) <= 70 and not JUNK.match(nm)

# ---------- candidates, best source first ----------
cands = []  # (name, lat, lng, type, source)

LU = {'residential': 'n', 'education': 'e', 'medical': 'h', 'park': 'p', 'recreation': 'p', 'entertainment': 'p', 'golf': 'p', 'religious': 'w',
      'cemetery': 'o', 'military': 'g', 'pedestrian': 'p', 'campground': 'p'}
for nm, lat, lng, r in rows('landuse'):
    st, cl = r['subtype'], r['class']
    if st == 'developed': t = 'm' if cl == 'retail' else 'o' if cl in ('commercial', 'industrial') else None
    else: t = LU.get(st)
    if t and ok_name(nm): cands.append((nm, lat, lng, t, 'osm'))

BLD = {'education': 'e', 'medical': 'h', 'religious': 'w', 'civic': 'g', 'transportation': 't', 'entertainment': 'p', 'industrial': 'o'}
for nm, lat, lng, r in rows('buildings'):
    st, cl = r['subtype'], r['class']
    if st in ('outbuilding',) or cl in ('house', 'roof', 'garage', 'shed', 'hut', 'cabin'): continue
    t = BLD.get(st) or ('l' if cl == 'hotel' else 'm' if cl in ('retail', 'supermarket', 'kiosk') else 'o' if cl == 'office' else 'b')
    if ok_name(nm): cands.append((nm, lat, lng, t, 'osm'))

INF = {'bus_station': 't', 'railway_station': 't', 'subway_station': 't', 'ferry_terminal': 't', 'bus_stop': 't', 'station': 't', 'airport': 't', 'terminal': 't'}
for nm, lat, lng, r in rows('infra'):
    t = INF.get(r['class'])
    if r['subtype'] == 'bridge' and re.search(r'bridge|tulay|flyover|overpass|footbridge', nm, re.I): t = 'o'
    if t and ok_name(nm): cands.append((nm, lat, lng, t, 'osm'))

# Overture Places: keep confident entries in categories a commuter heads to; drop home-based and office services
SKIP = re.compile(r'real_estate|professional_service|event_or_party|home_service|media_service|design_service|^b2b|sport_league|sport_team|political|youth_org|civic_org|labor_union|family_service|technical_service|building_or_construction|shipping|tutoring|legal_service|attorney|rental_service|housing_or_property|psychic|security_service|agricultural_service|environmental|travel_service|telecommunications|supplier|manufacturer|wholesaler|geographic|mountain|lake|river|canal|island|forest|land_feature|waterfall|beach|hot_springs|nature_reserve|national_park|farm$|^farm|adult_entertainment|food_truck|private_lodging|storage_facility|industrial_facility|research_institute|water_utility|electric_utility|public_utility|public_restroom|ev_charging|recreational_trail|^apartment$|condominium|parking|atm$')
def ptype(c):
    if re.search(r'shopping_mall|department_store|superstore|warehouse_club', c): return 'm'
    if re.search(r'store|shop|market|gas_station|fueling', c): return 's'
    if re.search(r'restaurant|cafe|coffee|eatery|food|bar$|lounge|brewery|winery|distillery|beverage|juice|nightlife|dance_club', c): return 'f'
    if re.search(r'school|college|universit|learning|education|campus|library', c): return 'e'
    if re.search(r'hospital|clinic|dental|health|care|medic|diagnostic|surgery|physical|alternative|emergency|pediatric|vision|perinatal|senior_living', c): return 'h'
    if re.search(r'government|police|fire_station|courthouse|community|embassy|jail|military|civic_center|public_safety|social_or_community', c): return 'g'
    if re.search(r'worship|religious', c): return 'w'
    if re.search(r'bank|financial', c): return 'k'
    if re.search(r'lodging|hotel|resort|inn$|bed_and_breakfast', c): return 'l'
    if re.search(r'station|airport|transit|transport|pier|marina|taxi|bridge', c): return 't'
    if re.search(r'park|gym|sport|swimming|stadium|theater|theatre|museum|art|amusement|playground|golf|zoo|casino|music|venue|fitness|arcade|aquarium|gaming|skat|plaza|fountain|garden|cultural|campground|historic|monument|fort|memorial|lighthouse|castle|attraction|cemetery|fairground|club|recreation|entertainment|planetarium|comedy', c): return 'p'
    if re.search(r'service|laundry|dealer|printing|automotive|vehicle|wellness', c): return 'v'
    if re.search(r'office', c): return 'o'
    return None
pt = pq.read_table(f'{ov}/places.parquet', columns=['names', 'confidence', 'basic_category', 'bbox', 'operating_status']).to_pylist()
for r in pt:
    c = r['basic_category'] or ''
    if not c or SKIP.search(c) or (r['operating_status'] or 'open') != 'open': continue
    need = 0.8 if c in ('historic_site', 'lodging', 'personal_or_beauty_service', 'religious_organization') else 0.6
    if r['confidence'] < need: continue
    nm = re.sub(r'\s+', ' ', r['names']['primary']).strip()
    t = ptype(c)
    if t and ok_name(nm):
        b = r['bbox']; cands.append((nm, (b['ymin'] + b['ymax']) / 2, (b['xmin'] + b['xmax']) / 2, t, 'ov'))

# ---------- streets: one entry per street name per city, at its middle piece ----------
SEGOK = {'motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'pedestrian'}
streets = collections.defaultdict(list)
spts, snames = [], []
for nm, lat, lng, r in rows('segments'):
    if r['subtype'] != 'road' or r['class'] not in SEGOK or not ok_name(nm) or norm(nm) in ('road', 'street', 'alley'): continue
    c = city_of(lat, lng)
    spts.append(xy(lat, lng)); snames.append(nm)
    if c: streets[(norm(nm), c)].append((nm, lat, lng))
stree = cKDTree(spts)
for (k, c), segs in streets.items():
    mlat = sorted(s[1] for s in segs)[len(segs) // 2]; mlng = sorted(s[2] for s in segs)[len(segs) // 2]
    best = min(segs, key=lambda s: (s[1] - mlat) ** 2 + (s[2] - mlng) ** 2)
    cands.append((collections.Counter(s[0] for s in segs).most_common(1)[0][0], best[1], best[2], 'r', 'osm'))

# ---------- remove duplicates: same name within 250 m of a places.json entry or an earlier candidate (1.5 km for streets) ----------
kept = collections.defaultdict(list); items = []
dropped = collections.Counter()
for nm, lat, lng, t, src in cands:
    k = norm(nm)
    if not k: continue
    p = xy(lat, lng); lim = 1.5 if t == 'r' else 0.25
    if any(math.dist(p, q) < lim for q in core_keys.get(k, ())): dropped['in places.json'] += 1; continue
    if any(math.dist(p, q) < lim for q in kept[k]): dropped['duplicate'] += 1; continue
    c = city_of(lat, lng)
    if not c: dropped['outside area'] += 1; continue
    if norm(c) == k: continue
    kept[k].append(p); items.append([nm, '', c, round(lat, 5), round(lng, 5), t, src])

# ---------- same name in the same city: add the nearest street, then the nearest places.json entry ----------
def near_street(it):
    for d, i in zip(*stree.query(xy(it[3], it[4]), k=6, distance_upper_bound=0.2)):
        if d != float('inf') and norm(snames[i]) != norm(it[0]) and norm(snames[i]) not in norm(it[0]): return snames[i]
    return ''
def near_place(it):
    for d, i in zip(*ctree.query(xy(it[3], it[4]), k=4, distance_upper_bound=2)):
        if d != float('inf') and core[i][1] == it[2] and norm(core[i][0]) != norm(it[0]): return core[i][0]
    return ''
groups = collections.defaultdict(list)
for it in items: groups[(norm(it[0]), it[2])].append(it)
for g in groups.values():
    if len(g) > 1:
        for it in g: it[1] = near_street(it) or near_place(it)
final, seen = [], set()
for it in items:
    lab = (norm(it[0]), norm(it[1]), it[2])
    if lab in seen:
        it[1] = (it[1] + ' / ' if it[1] else '') + near_place(it); lab = (norm(it[0]), norm(it[1]), it[2])
        if lab in seen: dropped['same label'] += 1; continue
    seen.add(lab); final.append(it)

# ---------- write shards: region / first letter of the name, split by the next letters when a file passes ~300 KB ----------
cities = sorted({it[2] for it in final}); cix = {c: i for i, c in enumerate(cities)}
key = lambda k, n: ''.join(ch if 'a' <= ch <= 'z' else '0' for ch in (k + '_')[:n]).replace('_', '0')
shards = collections.defaultdict(list); stats = collections.defaultdict(collections.Counter)
for it in final:
    rg = CITY_REGION.get(it[2]) or 'r4a'
    shards[(rg, key(norm(it[0]), 1))].append([it[0], it[1], cix[it[2]], it[3], it[4], it[5]])
    stats[rg][TYPES[it[5]]] += 1
for n in (2,):
    for (rg, ch), rs in list(shards.items()):
        if len(ch) == n - 1 and len(json.dumps(rs, ensure_ascii=False)) > 300000:
            del shards[(rg, ch)]
            for r in rs: shards[(rg, key(norm(r[0]), n))].append(r)
if os.path.isdir(out): shutil.rmtree(out)
for (rg, ch), rs in shards.items():
    os.makedirs(f'{out}/{rg}', exist_ok=True)
    rs.sort(key=lambda r: (r[0].lower(), r[1]))
    json.dump(rs, open(f'{out}/{rg}/{ch}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
idx = {'src': 'Overture Maps Foundation (overturemaps.org): Places under CDLA-Permissive-2.0; streets, buildings, land use and transit from OpenStreetMap contributors (ODbL)',
       'regions': {rg: sorted({ch for r, ch in shards if r == rg}) for rg in sorted(stats)}, 'cities': cities,
       'types': {k: v for k, v in TYPES.items()}}
json.dump(idx, open(f'{out}/index.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(final), 'places;', dict(dropped))
for rg, c in sorted(stats.items()): print(rg, sum(c.values()), dict(c.most_common()))
tot = collections.Counter()
for c in stats.values(): tot.update(c)
print('all', dict(tot.most_common()))
print('by source', collections.Counter(it[6] for it in final))
