# Sets the points in data/commute/towns.json from OpenStreetMap and adds the towns that are missing.
# The postal-code points that towns.py starts from put many towns on a village of the same name far away (Samal, Bataan was in Cebu,
# Zamboanga City was 116 km off), and left out towns that shared a point with a neighbor (Legazpi, Pagadian, Ilagan).
# Usage: python3 -I tools/commute/towns_osm.py EXPORT.json [data/commute/towns.json]     (a second run changes nothing)
#
# EXPORT.json comes from https://overpass-turbo.eu (Export > "raw data directly from Overpass API", then save the page):
#   [out:json][timeout:180][bbox:4.5,116.9,21.2,126.7];
#   node[place~"^(city|town)$"];
#   out;
# Towns are matched by name and province. The province comes from the PSGC code (ref, or old_ref) on each town in OpenStreetMap,
# so the many towns called San Isidro or San Jose are told apart. Town labels already in the file never change (shared links use them).
# Left out: Metro Manila, Bulacan, Pampanga, Cavite and Laguna, which are in PLACES and PROV_PLACES of assets/commute.js.
import collections, json, math, re, sys, unicodedata

CORE = {'03014', '03054', '04021', '04034'}
SAME = 3.0   # km: two points this near with the same name are the same town (used to learn which code is which province)

NEAR = 25.0  # km: a town with no code in OpenStreetMap is taken for ours when it is this near
# towns with no code in OpenStreetMap that are missing from our list, and Isabela City, whose own code belongs to no province
HAND = {'Pagadian': 'Zamboanga del Sur', 'Isabela': 'Basilan', 'Basilisa': 'Dinagat Islands'}

def km(a, b):
    return 6371 * math.hypot(math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])), math.radians(b[0] - a[0]))


def norm(n):
    n = ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if not unicodedata.combining(c))
    n = re.sub(r'\(.*?\)', '', n)
    n = re.sub(r'^(city|municipality|science city|island garden city) of |\bcity\b', '', n)
    for a, b in (('sto', 'santo'), ('sta', 'santa'), ('gen', 'general')): n = re.sub(r'\b%s\b\.?' % a, b, n)
    return re.sub('[^a-z]', '', n)


def main(src, path):
    O = []
    for e in json.load(open(src))['elements']:
        t = e.get('tags', {}); kind = t.get('admin_type:PH', '')
        if e['type'] != 'node' or not (kind == 'municipality' or kind.endswith('city')): continue
        ref, old = t.get('ref', ''), t.get('old_ref', '')
        names = {norm(v) for k in ('name', 'name:en', 'alt_name', 'alt_name:en', 'old_name', 'official_name', 'official_name:en') for v in t.get(k, '').split(';') if v.strip()}
        O.append({'n': t.get('name:en') or t['name'], 'names': names, 'city': kind.endswith('city'), 'ref': ref if re.fullmatch(r'\d{10}', ref) else '', 'old': old if re.fullmatch(r'\d{9}', old) else (ref if re.fullmatch(r'\d{9}', ref) else ''), 'in': t.get('is_in:province', ''), 'p': (e['lat'], e['lon'])})
    d = json.load(open(path)); T = d['towns']; by = collections.defaultdict(list)
    for o in O:
        for n in o['names']: by[n].append(o)
    keys = lambda o: [k for k in ('N' + o['ref'][:5] if o['ref'] else '', 'O' + o['old'][:4] if o['old'] else '', 'I' + o['in'] if o['in'] else '') if k]
    vote = collections.defaultdict(collections.Counter)
    for n, la, lo in T:
        t, p = n.rsplit(', ', 1)
        for o in by[norm(t)]:
            if km((la, lo), o['p']) < SAME:
                for k in keys(o): vote[k][p] += 1
    prov = {k: v.most_common(1)[0][0] for k, v in vote.items()}
    for o in O:
        c = collections.Counter(prov[k] for k in keys(o) if k in prov); o['prov'] = c.most_common(1)[0][0] if c else ''
    used = set(); moved = []; none = []
    for r in T:
        t, p = r[0].rsplit(', ', 1); c = [o for o in by[norm(t)] if o['prov'] == p and id(o) not in used]
        c = [o for o in c if norm(o['n']) == norm(t)] or c
        if not c: none.append(r[0]); continue
        o = min(c, key=lambda o: km(r[1:], o['p'])); used.add(id(o)); to = [round(v, 4) for v in o['p']]; k = km(r[1:], to)
        if to != r[1:]:
            if k > SAME: moved.append((k, r[0]))
            r[1:] = to
    # towns with no PSGC code in OpenStreetMap: the nearest one of that name, when it is near or the only one left
    left = [o for o in O if not o['prov'] and id(o) not in used]
    for r in sorted((r for r in T if r[0] in none), key=lambda r: min((km(r[1:], o['p']) for o in left if norm(r[0].rsplit(', ', 1)[0]) in o['names']), default=9e9)):
        t = norm(r[0].rsplit(', ', 1)[0]); c = [o for o in left if t in o['names'] and id(o) not in used]
        if not c: continue
        o = min(c, key=lambda o: km(r[1:], o['p'])); k = km(r[1:], o['p'])
        if k > NEAR and (len(c) > 1 or sum(norm(n.rsplit(', ', 1)[0]) == t for n in none) > 1): continue
        used.add(id(o)); none.remove(r[0]); r[1:] = [round(v, 4) for v in o['p']]
        if k > SAME: moved.append((k, r[0]))
    for o in left: o['prov'] = HAND.get(o['n'], '')
    added = []; odd = []
    for o in O:
        if id(o) in used or o['ref'].startswith('13') or o['old'].startswith('13') or o['ref'][:5] in CORE or o['old'][:4] in ('0314', '0354', '0421', '0434') or o['in'] in ('Bulacan', 'Pampanga', 'Cavite', 'Laguna'): continue
        if not o['prov'] or o['prov'] not in {r[0].rsplit(', ', 1)[1] for r in T}: odd.append((o['n'], o['ref'], o['old'], o['in'])); continue
        n = re.sub(r'^City of (.+)$', r'\1', o['n']); n = n + ' City' if o['city'] and not n.endswith('City') else n
        T.append([f"{n}, {o['prov']}", *(round(v, 4) for v in o['p'])]); added.append(T[-1][0])
    T.sort(key=lambda r: r[0])
    d['src'] = 'OpenStreetMap contributors (ODbL) and GeoNames postal points via ph-geo (CC BY 4.0); province names from PSA PSGC via open-admin-data (CC BY 4.0)'
    json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    for k, n in sorted(moved, reverse=True): print(f'{n}: moved {k:.1f} km')
    print('ADDED', '; '.join(added)); print('NO MATCH (left as they were)', none); print('SKIPPED, province unknown', odd)
    print(f'{len(moved)} moved more than {SAME:.0f} km, {len(added)} added, {len(none)} not matched, {len(T)} towns in all')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'data/commute/towns.json')
