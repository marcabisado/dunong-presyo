#!/usr/bin/env python3
"""End-to-end test of the Krudo report Worker running locally (npx wrangler dev, see worker/README.md).
Usage: python3 tests/api_test.py [API] [SITE]   (defaults http://127.0.0.1:8787 and http://127.0.0.1:8788)
Needs MOD_KEY=modkey-test-123 and BACKUP_KEY=backup-test-456 in worker/.dev.vars, and the site served at SITE
(the Worker reads SITE/data/doe/latest.json for the hold check). Uses only the standard library."""
import json, os, sys, secrets, urllib.request, urllib.error

API = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8787'
SITE = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8788'
MOD, BACKUP = 'modkey-test-123', 'backup-test-456'
os.environ['NO_PROXY'] = '*'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
fails = []


def call(path, body=None, dev=None, key=None, method=None, raw=None, ctype=None):
    h = {'Accept': 'application/json'}
    data = None
    if raw is not None:
        data = raw; h['Content-Type'] = ctype or 'image/jpeg'
    elif body is not None:
        data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    if dev: h['X-Device'] = dev
    if key: h['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request(API + path, data=data, headers=h, method=method or ('POST' if data is not None else 'GET'))
    try:
        with opener.open(req, timeout=20) as r:
            b = r.read()
            return r.status, (json.loads(b) if b[:1] in (b'{', b'[') else b)
    except urllib.error.HTTPError as e:
        b = e.read()
        try: return e.code, json.loads(b)
        except Exception: return e.code, b


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)


def dev(): return secrets.token_hex(16)


def board():
    s, j = call('/api/board?city=paranaque')
    return {x['id']: x for x in j['stations']} if s == 200 else {}


stations = json.load(opener.open(SITE + '/data/stations/paranaque.json'))['stations']
s, j = call('/api/mod', key='wrong')
check('mod needs the right key', s == 401, s)
s, j = call('/api/mod/stations/import', {'city': 'paranaque', 'stations': stations}, key=MOD)
check('import stations', s == 200 and j.get('added', 0) >= 0, j)
s, j = call('/api/mod/stations/import', {'city': 'paranaque', 'stations': stations}, key=MOD)
check('import again adds nothing', s == 200 and j.get('added') == 0, j)
b = board()
check('board lists the stations', len(b) == len(stations), len(b))
check('board says photos are on when R2 is bound', call('/api/board?city=paranaque')[1].get('photos') is True)
petron = next(x for x in stations if x['brand'] == 'Petron')
shell = next(x for x in stations if x['brand'] == 'Shell')
A, B, Cc, D = dev(), dev(), dev(), dev()

s, j = call('/api/reports', {'station': petron['id'], 'fuel': 'Diesel', 'price': 83.5, 'nick': 'Test A'}, dev=A)
check('report inside DOE range is shown', s == 200 and j.get('status') == 'ok', j)
rid = j.get('id')
s, j = call('/api/reports', {'station': petron['id'], 'fuel': 'Diesel', 'price': 83.6}, dev=A)
check('same phone, same station and fuel within 3 h is refused', s == 429, (s, j))
s, j = call('/api/reports', {'station': petron['id'], 'fuel': 'Diesel', 'price': 83.5}, dev=B)
check('same price from another phone counts as a confirmation', s == 200 and j.get('confirmed') and j.get('id') == rid, j)
r = board()[petron['id']]['p']['Diesel']
check('board shows the report with 1 confirmation', r['price'] == 83.5 and r['confirms'] == 1 and not r['held'], r)
s, j = call('/api/reports/%s/confirm' % rid, {}, dev=A)
check('reporter cannot confirm own report', s == 400, (s, j))

s, j = call('/api/reports', {'station': shell['id'], 'fuel': 'Diesel', 'price': 70.0}, dev=Cc)
check('price far below DOE range is held', s == 200 and j.get('status') == 'held', j)
hid = j.get('id')
check('held report shows as held', board()[shell['id']]['p']['Diesel']['held'] is True)
s, j = call('/api/mod', key=MOD)
check('moderator sees the held report with the DOE range', s == 200 and any(h['id'] == hid and h.get('doe') for h in j['held']), j if s != 200 else j['held'][:1])
s, j = call('/api/reports/%s/confirm' % hid, {}, dev=D)
check('a second phone confirming releases the hold', s == 200 and board()[shell['id']]['p']['Diesel']['held'] is False, (s, j))

for i in range(3):
    s, j = call('/api/reports/%s/flag' % hid, {'reason': 'mali %d' % i}, dev=dev())
check('three "Mali ang presyo" hide the report', 'Diesel' not in board()[shell['id']]['p'], board()[shell['id']]['p'])
s, j = call('/api/mod/report/%s' % hid, {'action': 'unflag'}, key=MOD)
check('moderator can clear flags and show it again', s == 200 and 'Diesel' in board()[shell['id']]['p'])

jpeg = bytes([0xFF, 0xD8, 0xFF, 0xE0]) + b'\x00' * 200 + bytes([0xFF, 0xD9])
s, j = call('/api/reports/%s/photo' % rid, dev=B, method='PUT', raw=jpeg)
check('only the reporter can add a photo', s == 403, (s, j))
s, j = call('/api/reports/%s/photo' % rid, dev=A, method='PUT', raw=b'not a jpeg at all')
check('photo must be a JPEG', s == 400, (s, j))
s, j = call('/api/reports/%s/photo' % rid, dev=A, method='PUT', raw=jpeg)
check('reporter adds a photo', s == 200 and j.get('photo'), (s, j))
if s == 200:
    s2, img = call('/img/' + j['photo'])
    check('photo is served', s2 == 200 and img[:2] == b'\xff\xd8', s2)

s, j = call('/api/reports', {'station': petron['id'], 'fuel': 'Gasoline', 'price': 70}, dev=dev())
check('unknown fuel is refused', s == 400, j)
s, j = call('/api/reports', {'station': petron['id'], 'fuel': 'RON 91', 'price': 5}, dev=dev())
check('silly price is refused', s == 400, j)
s, j = call('/api/reports', {'station': 'nope', 'fuel': 'RON 91', 'price': 68}, dev=dev())
check('unknown station is refused', s == 400, j)

s, j = call('/api/stations/suggest', {'city': 'paranaque', 'name': 'Test Fuels Sucat', 'brand': 'Independent', 'street': 'Dr. A. Santos Ave.', 'note': 'tapat ng palengke'}, dev=dev())
check('station suggestion accepted', s == 200, j)
s, j = call('/api/mod', key=MOD)
sug = [x for x in j.get('pending', []) if x['name'] == 'Test Fuels Sucat']
check('moderator sees the suggestion', len(sug) == 1, j.get('pending'))
if sug:
    s, j = call('/api/mod/station/' + sug[0]['id'], {'action': 'approve'}, key=MOD)
    check('approved station appears on the board', s == 200 and sug[0]['id'] in board())

s, j = call('/api/mod/codes', {'name': 'Mang Test', 'city': 'paranaque'}, key=MOD)
check('moderator makes a reporter code', s == 200 and j.get('code'), j)
check('reporter link opens Krudo', str(j.get('link', '')).endswith('/krudo/?r=' + str(j.get('code'))), j)
code = j.get('code')
caltex = next(x for x in stations if x['brand'] == 'Caltex')
s, j = call('/api/reports', {'station': caltex['id'], 'fuel': 'Diesel', 'price': 75.0, 'code': code}, dev=dev())
check('trusted reporter skips the hold', s == 200 and j.get('status') == 'ok' and j.get('trusted'), j)
check('board marks the trusted report', board()[caltex['id']]['p']['Diesel']['trusted'] is True)

E = dev()
s, j = call('/api/reports', {'station': caltex['id'], 'fuel': 'RON 91', 'price': 69.9}, dev=E)
s, j = call('/api/mod/report/%s' % j['id'], {'action': 'ban'}, key=MOD)
s, j = call('/api/reports', {'station': caltex['id'], 'fuel': 'RON 95', 'price': 74.9}, dev=E)
check('banned phone cannot report', s == 429, (s, j))

F = dev(); n429 = 0
for i, st in enumerate(stations[:17]):
    s, j = call('/api/reports', {'station': st['id'], 'fuel': 'Kerosene', 'price': 120 + i / 10}, dev=F)
    n429 += s == 429
check('15 reports per phone per day', n429 == 2, n429)

s, j = call('/api/backup/run', {}, key='nope')
check('backup needs its key', s == 401, s)
s, j = call('/api/backup/run', {}, key=BACKUP)
check('backup runs', s == 200 and j.get('ok') and j['counts']['reports'] > 0, j)
s, j = call('/api/backup', key=BACKUP)
check('backup files listed', s == 200 and len(j.get('files', [])) >= 6, j)

print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
