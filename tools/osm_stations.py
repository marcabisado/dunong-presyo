#!/usr/bin/env python3
"""Dunong Presyo: list a city's fuel stations from OpenStreetMap (places tagged amenity=fuel).

    python3 tools/osm_stations.py paranaque      -> data/stations/paranaque.json

The list is a starting point: the moderator checks each name, brand and street before importing it
(moderator page › Stations › Import). Data © OpenStreetMap contributors, available under the ODbL;
every page that shows stations carries the "© OpenStreetMap contributors" credit.
Made by Dunong (https://dunong.org).
"""
import json, os, re, sys, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from doe_fetch import CITIES, brand_of  # noqa: E402

OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
OSM_NAMES = {'paranaque': 'Parañaque', 'quezon-city': 'Quezon City', 'las-pinas': 'Las Piñas', 'san-juan': 'San Juan'}
UA = 'DunongPresyo/1.0 (+https://presyo.dunong.org/)'
BRAND_WORDS = [('petron', 'Petron'), ('shell', 'Shell'), ('caltex', 'Caltex'), ('phoenix', 'Phoenix'), ('unioil', 'Unioil'),
               ('seaoil', 'Seaoil'), ('sea oil', 'Seaoil'), ('ptt', 'PTT'), ('totalenergies', 'Total'), ('total', 'Total'),
               ('flying v', 'Flying V'), ('flyingv', 'Flying V'), ('cleanfuel', 'Cleanfuel'), ('jetti', 'Jetti'), ('rephil', 'Rephil')]


def brand(tags):
    for k in ('brand', 'operator', 'name'):
        v = (tags.get(k) or '').lower()
        for w, b in BRAND_WORDS:
            if w in v:
                return b
    return 'Independent'


def slug(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def main(city):
    if city not in {k for k, _, _ in CITIES}:
        raise SystemExit('Unknown city key: %s' % city)
    name = OSM_NAMES.get(city) or next(n for k, n, _ in CITIES if k == city)
    q = '[out:json][timeout:90];area["name"="%s"]["boundary"="administrative"]["admin_level"~"^(6|7)$"]->.a;nwr["amenity"="fuel"](area.a);out center tags;' % name
    data = None
    for url in OVERPASS:
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
            data = json.load(urllib.request.urlopen(req, timeout=120)); break
        except Exception as e:
            print('Overpass failed at', url, e)
    if data is None:
        raise SystemExit('ERROR: OpenStreetMap could not be reached.')
    out = []
    for el in data.get('elements', []):
        t = el.get('tags', {})
        lat = el.get('lat') or (el.get('center') or {}).get('lat'); lng = el.get('lon') or (el.get('center') or {}).get('lon')
        if lat is None:
            continue
        b = brand(t)
        street = ' '.join(x for x in [t.get('addr:housenumber', ''), t.get('addr:street', '')] if x).strip()
        nm = t.get('name') or (b if b != 'Independent' else 'Gas station')
        out.append({'id': 'osm-%s%d' % (el['type'][0], el['id']), 'name': nm, 'brand': b, 'street': street,
                    'lat': round(lat, 6), 'lng': round(lng, 6), 'city': city, 'source': 'osm'})
    out.sort(key=lambda s: (s['brand'], s['name'], s['street']))
    os.makedirs(os.path.join(ROOT, 'data', 'stations'), exist_ok=True)
    p = os.path.join(ROOT, 'data', 'stations', city + '.json')
    json.dump({'city': city, 'name': name, 'credit': '© OpenStreetMap contributors (ODbL)', 'stations': out}, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d stations written to %s' % (len(out), p))
    by = {}
    for s in out:
        by[s['brand']] = by.get(s['brand'], 0) + 1
    print(', '.join('%s %d' % kv for kv in sorted(by.items(), key=lambda kv: -kv[1])))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'paranaque')
