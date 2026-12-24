# Corrects the points in data/commute/towns.json. The GeoNames POSTAL points that towns.py starts from put about 100 towns more than
# 3 km from the town itself, often on a village of the same name (Samal, Bataan was in Cebu; Zamboanga City was 116 km off).
# The check is GeoNames' other list, its town centres, which carry the PSGC code of their town, so namesakes are told apart by province.
# Usage: node -e "console.log(JSON.stringify(require('all-the-cities').filter(x=>x.country==='PH')))" > ph.json   (npm i all-the-cities)
#        python3 -I tools/commute/towns_fix.py ph.json [data/commute/towns.json]
# Run it after towns.py. A second run changes nothing. An Overpass export of place=city|town given to towns.py is better still.
import collections, json, math, os, re, sys, unicodedata

FAR = 3.0  # km: closer than this, both points are in the town and ours stays
# Checked by hand (Dec 24, 2026) against the national roads in OpenStreetMap: here the town centre list is the wrong or the doubtful one
KEEP = {'Bacolod, Lanao del Norte', 'Bamban, Tarlac', 'Kalawit, Zamboanga del Norte', 'Kapalong, Davao del Norte', 'Paracelis, Mountain Province',
        'San Jose, Dinagat Islands', 'Siayan, Zamboanga del Norte', 'Tigbao, Zamboanga del Sur', 'Valderrama, Antique'}
# Neither list is right: Rodriguez was in Marikina in one and in the mountains in the other. This is Montalban Church, in the town centre (OSM route stop).
HAND = {'Rodriguez, Rizal': (14.7294, 121.1424)}


def km(a, b):
    return 6371 * math.hypot(math.radians(b[1] - a[1]) * math.cos(math.radians(a[0])), math.radians(b[0] - a[0]))


def norm(n):
    n = ''.join(c for c in unicodedata.normalize('NFD', n.lower()) if not unicodedata.combining(c))
    n = re.sub(r'^city of |\bcity\b', '', n)
    for a, b in (('sto', 'santo'), ('sta', 'santa'), ('gen', 'general')): n = re.sub(r'\b%s\b\.?' % a, b, n)
    return re.sub('[^a-z]', '', n)


def main(src, path):
    by = collections.defaultdict(list)
    for x in json.load(open(src)):
        if x.get('muni'): by[norm(x['name'])].append((x['muni'][:4], x['featureCode'].startswith(('PPLA', 'PPLC')), x['population'], tuple(x['loc']['coordinates'][::-1])))
    d = json.load(open(path)); vote = collections.defaultdict(collections.Counter)
    for n, la, lo in d['towns']:
        t, p = n.rsplit(', ', 1)
        for c in by[norm(t)]:
            if km((la, lo), c[3]) < FAR: vote[p][c[0]] += 1
    code = {p: v.most_common(1)[0][0] for p, v in vote.items()}   # our province name -> its PSGC code
    moved = checked = 0
    for r in d['towns']:
        n, la, lo = r; t, p = n.rsplit(', ', 1)
        if n in HAND: to = HAND[n]
        else:
            c = [x for x in by[norm(t)] if x[0] == code.get(p)]; c = [x for x in c if x[1]] or c   # town centres first, else a village of that name
            if not c: continue
            checked += 1
            if n in KEEP or min(km((la, lo), x[3]) for x in c) <= FAR: continue
            to = max(c, key=lambda x: x[2])[3]
        to = [round(v, 4) for v in to]
        if [la, lo] != to: print(f'{n}: {la}, {lo} -> {to[0]}, {to[1]} ({km((la, lo), to):.1f} km)'); r[1:] = to; moved += 1
    json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{moved} moved; {checked} of {len(d["towns"])} towns could be checked')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'data/commute/towns.json')
