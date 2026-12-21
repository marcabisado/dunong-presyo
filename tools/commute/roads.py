# Builds the street map that Commute Mo uses to draw walking and tricycle paths along real streets.
# Usage: python3 -I tools/commute/roads.py download WORK_DIR [RELEASE]   (needs pyarrow; reads Overture Maps straight from S3)
#        python3 -I tools/commute/roads.py build WORK_DIR                (needs pyarrow, shapely; writes data/commute/roads/)
# Overture's transportation segments come from OpenStreetMap (ODbL), so the map credit stays "OpenStreetMap contributors".
import json, math, os, sys, time
import pyarrow as pa, pyarrow.compute as pc, pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq

X0, X1, Y0, Y1 = 120.4, 121.7, 13.85, 15.5  # Metro Manila, Bulacan, Pampanga, Cavite, Laguna, Rizal (same box as overture.py)
COLS = ['id', 'names', 'class', 'subclass', 'connectors', 'access_restrictions', 'road_flags', 'geometry', 'bbox']


def download(work, rel):
    proxy = os.environ.get('HTTPS_PROXY')
    s3 = fs.S3FileSystem(anonymous=True, region='us-west-2', proxy_options=proxy, connect_timeout=30, request_timeout=180) if proxy else fs.S3FileSystem(anonymous=True, region='us-west-2')
    box = (ds.field('bbox', 'xmax') >= X0) & (ds.field('bbox', 'xmin') <= X1) & (ds.field('bbox', 'ymax') >= Y0) & (ds.field('bbox', 'ymin') <= Y1)
    d = ds.dataset(f'overturemaps-us-west-2/release/{rel}/theme=transportation/type=segment/', filesystem=s3, format='parquet')
    os.makedirs(work, exist_ok=True)
    t = time.time(); tabs = []; n = 0
    for fr in d.get_fragments(filter=box):
        tb = fr.to_table(columns=COLS + ['subtype'], filter=box & (ds.field('subtype') == 'road'))
        if tb.num_rows:
            tabs.append(tb.drop(['subtype'])); n += tb.num_rows
            print('  ', n, 'segments', round(time.time() - t), 's', flush=True)
    pq.write_table(pa.concat_tables(tabs), os.path.join(work, 'roads.parquet'))
    print('roads', n, 'segments', round(time.time() - t), 's')

# Classes people can walk on, and classes a tricycle can use. Overture keeps OSM's highway values as classes.
CLS = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service',
       'pedestrian', 'footway', 'steps', 'path', 'track', 'cycleway', 'bridleway', 'unknown']
NO_WALK = {'motorway'}
TRI = {'trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'track', 'unknown'}
TILE = 0.025  # tile size in degrees (about 2.8 km)
TOL = 2.5e-5  # simplify edges to about 3 m


def enc(pts):
    """Google encoded polyline (precision 5), ~3 bytes per point."""
    out = []; plat = plng = 0
    for lat, lng in pts:
        for v, pv in ((lat, plat), (lng, plng)):
            d = v - pv; d = ~(d << 1) if d < 0 else d << 1
            while d >= 0x20:
                out.append(chr((0x20 | (d & 0x1f)) + 63)); d >>= 5
            out.append(chr(d + 63))
        plat, plng = lat, lng
    return ''.join(out)


def rules(ar):
    """(walk ok, tricycle ok, one-way for vehicles: 0 none, 1 forward only, -1 backward only) from Overture access rules.
    Rules that only apply to part of a segment, to some times, or to heavy vehicles are left out."""
    walk = tri = True; one = 0
    for r in ar or []:
        if r['access_type'] != 'denied' or r.get('between'):
            continue
        w = r['when'] or {}
        if w.get('during') or w.get('vehicle') or w.get('using') or w.get('recognized'):
            continue
        modes = set(w.get('mode') or [])
        if w.get('heading'):
            if not modes or modes & {'vehicle', 'motor_vehicle', 'motorcycle', 'car'}:
                one = 1 if w['heading'] == 'backward' else -1
            continue
        if not modes:
            walk = tri = False
        else:
            if 'foot' in modes: walk = False
            if modes & {'vehicle', 'motor_vehicle', 'motorcycle'}: tri = False
    return walk, tri, one


def join(E):
    """Joins edges that meet at a corner nobody else uses and have the same name and flags, so there are fewer, longer edges."""
    deg = {}
    for e in E:
        for n in (e[0], e[1]):
            deg[n] = deg.get(n, 0) + 1
    at = {}
    for i, e in enumerate(E):
        for n in (e[0], e[1]):
            if deg[n] == 2: at.setdefault(n, []).append(i)
    alive = [True] * len(E)
    for n, (i, j) in ((n, x) for n, x in at.items() if len(x) == 2):
        if i == j or not (alive[i] and alive[j]): continue
        a, b = E[i], E[j]
        if a[2] != b[2] or a[3] != b[3]: continue
        # orient a to end at n and b to start at n; one-way edges must keep their direction
        if a[1] != n:
            if a[2] & 384: continue
            a = [a[1], a[0], a[2], a[3], a[4][::-1]]
        if b[0] != n:
            if b[2] & 384: continue
            b = [b[1], b[0], b[2], b[3], b[4][::-1]]
        if a[0] == b[1]: continue  # would make a loop
        E[i] = [a[0], b[1], a[2], a[3], a[4] + b[4][1:]]; alive[j] = False
        # the far end of b now belongs to edge i
        for m in (b[1],):
            if m in at: at[m] = [i if x == j else x for x in at[m]]
    return [e for e, ok in zip(E, alive) if ok]


def build(work):
    import shapely, shapely.wkb
    from shapely.geometry import Point
    t = pq.read_table(os.path.join(work, 'roads.parquet'))
    rows = t.to_pylist()
    print(len(rows), 'segments', flush=True)
    node = {}; ncoord = []
    tiles = {}; skipped = 0; edges = 0; E = []
    def nid(cid, q):
        i = node.get(cid)
        if i is None:
            i = node[cid] = len(ncoord); ncoord.append(q)
        return i
    for r in rows:
        cls = r['class'] or 'unknown'; sub = r['subclass']
        flags = {v for x in (r['road_flags'] or []) if not x.get('between') for v in x['values']}
        if sub == 'driveway' or flags & {'is_under_construction', 'is_abandoned'}:
            skipped += 1; continue
        walk, tri, one = rules(r['access_restrictions'])
        walk = walk and cls not in NO_WALK; tri = tri and cls in TRI
        if not walk and not tri:
            skipped += 1; continue
        g = shapely.wkb.loads(r['geometry'])
        if g.geom_type != 'LineString' or g.length == 0:
            skipped += 1; continue
        cs = list(g.coords); con = sorted(r['connectors'] or [], key=lambda c: c['at'])
        if len(con) < 2:
            skipped += 1; continue
        # split at the vertex nearest each connector, so segments that share a connector share its exact point
        cut = []
        for c in con:
            p = g.interpolate(c['at'], normalized=True)
            k = min(range(len(cs)), key=lambda j: (cs[j][0] - p.x) ** 2 + (cs[j][1] - p.y) ** 2)
            if cut and k <= cut[-1][0]:
                if k == cut[-1][0]: continue
                k = cut[-1][0] + 1
                if k >= len(cs): continue
            cut.append((k, c['connector_id']))
        name = (r['names'] or {}).get('primary') or ''
        ci = CLS.index(cls) if cls in CLS else CLS.index('unknown')
        for (a, ca), (b, cb) in zip(cut, cut[1:]):
            part = cs[a:b + 1]
            if len(part) > 2:
                part = list(shapely.simplify(shapely.LineString(part), TOL).coords)
            q = [(round(y * 1e5), round(x * 1e5)) for x, y in part]
            u = nid(ca, q[0]); v = nid(cb, q[-1])
            q[0] = ncoord[u]; q[-1] = ncoord[v]
            if u == v and len(q) <= 2: continue
            # flags: class (5 bits) | walk 32 | tricycle 64 | one-way forward 128 | one-way backward 256 | link 512 | sidewalk/crosswalk 1024
            f = ci | (32 if walk else 0) | (64 if tri else 0) | (128 if one == 1 else 256 if one == -1 else 0) \
                | (512 if sub == 'link' or 'is_link' in flags else 0) | (1024 if sub in ('sidewalk', 'crosswalk') else 0)
            E.append([u, v, f, name, q])
    print(len(E), 'edges before joining', flush=True)
    E = join(E)
    for u, v, f, name, q in E:
        mid = q[len(q) // 2]
        key = (math.floor(mid[0] / 1e5 / TILE), math.floor(mid[1] / 1e5 / TILE))
        tl = tiles.setdefault(key, {'names': {}, 'e': []})
        ni = tl['names'].setdefault(name, len(tl['names']))
        # the app finds shared corners by their exact rounded point, so no node ids are stored
        tl['e'].append([f, ni, enc(q)])
        edges += 1
    out = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'commute', 'roads')
    os.makedirs(out, exist_ok=True)
    for fn in os.listdir(out):
        if fn.endswith('.json'): os.remove(os.path.join(out, fn))
    total = 0; idx = []
    for (ty, tx), tl in sorted(tiles.items()):
        names = [n for n, _ in sorted(tl['names'].items(), key=lambda x: x[1])]
        s = json.dumps({'n': names, 'e': tl['e']}, ensure_ascii=False, separators=(',', ':'))
        open(os.path.join(out, f'{ty}_{tx}.json'), 'w').write(s)
        total += len(s); idx.append([ty, tx])
    json.dump({'tile': TILE, 'tiles': idx, 'src': 'Overture Maps transportation (OpenStreetMap, ODbL)'},
              open(os.path.join(out, 'index.json'), 'w'), separators=(',', ':'))
    print(edges, 'edges', len(node), 'nodes', skipped, 'segments skipped', len(tiles), 'tiles', round(total / 1e6, 1), 'MB')


if __name__ == '__main__':
    cmd, work = sys.argv[1], sys.argv[2]
    if cmd == 'download':
        download(work, sys.argv[3] if len(sys.argv) > 3 else '2026-12-16.0')
    elif cmd == 'build':
        build(work)
