#!/usr/bin/env python3
"""Krudo: add each station's barangay ("area") to data/stations/<city>.json, for the leaderboard per barangay.

    python3 tools/osm_areas.py paranaque

Asks OpenStreetMap for the city's barangay boundaries (admin_level 10) and checks which one holds each station.
Only the "area" field changes; names, brands and ids stay as they are, so the stations on the report server still match.
A station outside every boundary keeps no area and is still ranked in the city's leaderboard.
Data © OpenStreetMap contributors, available under the ODbL. Made by Dunong (https://dunong.org).
"""
import json, os, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from osm_stations import OVERPASS, OSM_NAMES, UA  # noqa: E402
from doe_fetch import CITIES  # noqa: E402


def rings(rel):
    """Join a relation's outer ways into closed rings of (lat, lon)."""
    ways = [[(p['lat'], p['lon']) for p in m['geometry']] for m in rel.get('members', []) if m.get('type') == 'way' and m.get('role') in ('outer', '') and m.get('geometry')]
    out = []
    while ways:
        ring = ways.pop(0)
        changed = True
        while ring[0] != ring[-1] and changed:
            changed = False
            for i, w in enumerate(ways):
                if w[0] == ring[-1]: ring += w[1:]
                elif w[-1] == ring[-1]: ring += w[::-1][1:]
                elif w[-1] == ring[0]: ring = w[:-1] + ring
                elif w[0] == ring[0]: ring = w[::-1][:-1] + ring
                else: continue
                ways.pop(i); changed = True; break
        out.append(ring)
    return out


def inside(lat, lon, ring):
    hit = False
    for i in range(len(ring)):
        (y1, x1), (y2, x2) = ring[i], ring[i - 1]
        if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
            hit = not hit
    return hit


def main(city):
    if city not in {k for k, _, _ in CITIES}:
        raise SystemExit('Unknown city key: %s' % city)
    name = OSM_NAMES.get(city) or next(n for k, n, _ in CITIES if k == city)
    q = '[out:json][timeout:120];area["name"="%s"]["boundary"="administrative"]["admin_level"~"^(6|7)$"]->.a;rel["boundary"="administrative"]["admin_level"="10"](area.a);out geom;' % name
    data = None
    for url in OVERPASS:
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': UA})
            data = json.load(urllib.request.urlopen(req, timeout=150)); break
        except Exception as e:
            print('Overpass failed at', url, e)
    if data is None:
        raise SystemExit('ERROR: OpenStreetMap could not be reached.')
    areas = []
    for el in data.get('elements', []):
        nm = (el.get('tags') or {}).get('name')
        if nm:
            areas.append((nm, rings(el)))
    print('%d barangays from OpenStreetMap' % len(areas))
    p = os.path.join(ROOT, 'data', 'stations', city + '.json')
    doc = json.load(open(p, encoding='utf-8'))
    found = 0
    for s in doc['stations']:
        hit = next((nm for nm, rs in areas if any(inside(s['lat'], s['lng'], r) for r in rs)), None)
        if hit:
            s['area'] = hit; found += 1
        else:
            s.pop('area', None)
    json.dump(doc, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%d of %d stations have a barangay' % (found, len(doc['stations'])))
    by = {}
    for s in doc['stations']:
        by[s.get('area', '(wala)')] = by.get(s.get('area', '(wala)'), 0) + 1
    print(', '.join('%s %d' % kv for kv in sorted(by.items())))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'paranaque')
