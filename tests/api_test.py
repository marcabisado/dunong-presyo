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

# ---------- one report, many fuels ----------
P = next(x for x in stations[17:] if x['brand'] == 'Phoenix')
G, H = dev(), dev()
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 95', 'price': 72.0}, {'fuel': 'Diesel', 'price': 84.0}, {'fuel': 'Diesel Plus', 'price': 70.0}]}, dev=G)
res = {x['fuel']: x for x in j.get('results', [])} if s == 200 else {}
check('one report saves three fuels', s == 200 and len(res) == 3 and j.get('skipped') == [], (s, j))
check('each fuel is checked against DOE on its own', res.get('Diesel Plus', {}).get('status') == 'held' and res.get('RON 95', {}).get('status') == 'ok' and res.get('Diesel', {}).get('status') == 'ok' and j.get('status') == 'held', j)
multi_id = j.get('id')
bp = board()[P['id']]['p']
check('board shows every fuel of the report', bp.get('RON 95', {}).get('price') == 72.0 and bp.get('Diesel', {}).get('price') == 84.0 and bp.get('Diesel Plus', {}).get('held') is True, bp)
s, j = call('/api/mod', key=MOD)
check('moderator sees the held fuel of the report', s == 200 and any(h['station'] == P['id'] and h['fuel'] == 'Diesel Plus' for h in j.get('held', [])), j.get('held', [])[:2] if s == 200 else j)
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 95', 'price': 72.5}, {'fuel': 'RON 91', 'price': 70.0}]}, dev=G)
check('a fuel sent again within 3 h is skipped, the new one is saved', s == 200 and j.get('skipped') == ['RON 95'] and [x['fuel'] for x in j.get('results', [])] == ['RON 91'], (s, j))
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 95', 'price': 73.0}]}, dev=G)
check('a report with only repeated fuels is refused', s == 429, (s, j))
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 97', 'price': 75.0}, {'fuel': 'RON 97', 'price': 76.0}]}, dev=dev())
check('the same fuel twice in one report is refused', s == 400, (s, j))
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 97', 'price': 75.0}, {'fuel': 'RON 100', 'price': 5}]}, dev=dev())
check('one silly price refuses the whole report and names the fuel', s == 400 and 'RON 100' in str(j.get('error', '')), (s, j))
check('nothing from a refused report is saved', 'RON 97' not in board()[P['id']]['p'])
s, j = call('/api/reports', {'station': P['id'], 'prices': []}, dev=dev())
check('a report with no prices is refused', s == 400, (s, j))
s, j = call('/api/reports', {'station': P['id'], 'prices': [{'fuel': 'RON 95', 'price': 72.0}, {'fuel': 'Diesel', 'price': 84.5}]}, dev=H)
res = {x['fuel']: x for x in j.get('results', [])} if s == 200 else {}
check('in a report from another phone, a same price confirms and a new price is saved', s == 200 and res.get('RON 95', {}).get('confirmed') and res['RON 95']['id'] == multi_id and not res.get('Diesel', {}).get('confirmed') and j.get('id') == res.get('Diesel', {}).get('id') and j.get('confirmed') is False, j)
check('the confirmed fuel counts one confirmation', board()[P['id']]['p']['RON 95']['confirms'] == 1)
s, j = call('/api/reports/%s/photo' % multi_id, dev=G, method='PUT', raw=jpeg)
bp = board()[P['id']]['p']
check('one photo covers every fuel of the report', s == 200 and bp['RON 95'].get('photo') and bp['RON 95']['photo'] == bp['Diesel Plus'].get('photo'), (s, j, bp))
check('the photo also backs the held fuel of the report', bp['Diesel Plus'].get('held') is False, bp.get('Diesel Plus'))
s, j = call('/api/mod/report/%s' % multi_id, {'action': 'delete', 'all': True}, key=MOD)
bp = board()[P['id']]['p']
check('moderator deletes every fuel of one report at once', s == 200 and j.get('n') == 3 and 'Diesel Plus' not in bp and 'RON 95' not in bp, (s, j, bp))
check('the other phone\'s price and the later report stay', bp.get('Diesel', {}).get('price') == 84.5 and bp.get('RON 91', {}).get('price') == 70.0, bp)
s, j = call('/api/mod/report/%s' % multi_id, {'action': 'dance'}, key=MOD)
check('unknown moderator action is refused', s == 400, (s, j))

# ---------- weekly adjustment (announced price change applied to older reports as an estimate) ----------
import time, datetime
petrons = [x for x in stations if x['brand'] == 'Petron' and x['id'] != petron['id']]
shells = [x for x in stations if x['brand'] == 'Shell' and x['id'] != shell['id']]
S = shells[0]
s, j = call('/api/reports', {'station': S['id'], 'fuel': 'RON 95', 'price': 75.0, 'code': code}, dev=dev())
xid = j.get('id')
s, j = call('/api/reports', {'station': S['id'], 'fuel': 'Diesel', 'price': 83.0, 'code': code}, dev=dev())
s, j = call('/api/reports', {'station': petrons[0]['id'], 'fuel': 'Diesel', 'price': 78.5}, dev=dev())
check('before the adjustment, a price 4.50 below the DOE range is held', s == 200 and j.get('status') == 'held', j)
time.sleep(1.5)
manila = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
week = manila.strftime('%Y-%m-%d')
nowms = int(time.time() * 1000)
s, j = call('/api/mod/adjust', {'week': week, 'gasoline': -0.4, 'diesel': -4}, key='wrong')
check('adjustment needs the moderator key', s == 401, s)
s, j = call('/api/mod/adjust', {'week': week, 'gasoline': 30, 'diesel': -4}, key=MOD)
check('adjustment over 25 pesos is refused', s == 400, (s, j))
s, j = call('/api/mod/adjust', {'week': '17/12/2026', 'gasoline': -0.4}, key=MOD)
check('adjustment needs a YYYY-MM-DD date', s == 400, (s, j))
s, j = call('/api/mod/adjust', {'week': week, 'gasoline': '', 'diesel': None, 'kerosene': ''}, key=MOD)
check('adjustment needs at least one number', s == 400, (s, j))
s, j = call('/api/mod/adjust', {'week': week, 'gasoline': -0.4, 'diesel': -4, 'kerosene': '', 'note': 'test', 'eff': nowms}, key=MOD)
check('moderator saves the week\'s change', s == 200 and j.get('diesel') == -4 and j.get('kerosene') is None, j)
time.sleep(0.5)
bj = call('/api/board?city=paranaque')[1]
p = {x['id']: x for x in bj['stations']}[S['id']]['p']
g, d = p.get('RON 95', {}), p.get('Diesel', {})
check('older gasoline report becomes an estimate', g.get('est') is True and g.get('price') == 74.6 and g.get('reported') == 75.0 and g.get('adj') == -0.4, g)
check('older diesel report becomes an estimate', d.get('est') is True and d.get('price') == 79.0, d)
check('board says this week\'s change', (bj.get('adjust') or [{}])[0].get('diesel') == -4, bj.get('adjust'))
s, j = call('/api/adjust')
check('public list of changes', s == 200 and j['adjust'][0]['week'] == week and len(j.get('next', '')) == 10, j)
s, j = call('/api/reports/%s/confirm' % xid, {}, dev=dev())
check('"Tama ito" on an estimate asks for a fresh report', s == 409, (s, j))
s, j = call('/api/reports', {'station': petrons[1]['id'], 'fuel': 'Diesel', 'price': 78.5}, dev=dev())
check('after a -4 diesel change, the DOE hold range moves down too', s == 200 and j.get('status') == 'ok', j)
s, j = call('/api/reports', {'station': S['id'], 'fuel': 'RON 95', 'price': 74.5, 'code': code}, dev=dev())
g = board()[S['id']]['p']['RON 95']
check('a new driver report replaces the estimate', g['price'] == 74.5 and not g.get('est'), g)
s, j = call('/api/mod', key=MOD)
check('moderator page lists the change and the coming Tuesday', s == 200 and j['adjust'][0]['week'] == week and j.get('nextWeek'), j.get('adjust') if s == 200 else j)
s, j = call('/api/mod/adjust/' + week, {'action': 'delete'}, key=MOD)
d = board()[S['id']]['p']['Diesel']
check('deleting the change brings back the reported price', s == 200 and d['price'] == 83.0 and not d.get('est'), d)
# saved again so the browser test and screenshots show estimates
s, j = call('/api/mod/adjust', {'week': week, 'gasoline': -0.4, 'diesel': -4, 'kerosene': -4.3, 'note': 'test', 'eff': nowms}, key=MOD)
check('change saved again', s == 200, j)

# Commute Mo: route reports (wrong or missing routes)
RD = dev()
rr = {'kind': 'missing-route', 'msg': 'Jeep from SM Fairview to Quiapo via Commonwealth is missing.', 'route': 'Jeep Fairview-Quiapo',
      'frm': 'SM Fairview', 'dest': 'Quiapo', 'trip': '1. Walk', 'link': SITE + '/commute/?from=SM+Fairview&to=Quiapo', 'contact': 'test@example.com', 'lang': 'en', 'el': 9000}
s, j = call('/api/route-report', dict(rr, msg='short'), dev=RD)
check('route report: too short is refused', s == 400, j)
s, j = call('/api/route-report', dict(rr, kind='nope'), dev=RD)
check('route report: unknown kind is refused', s == 400, j)
s, j = call('/api/route-report', dict(rr, el=500), dev=RD)
check('route report: sent too fast is refused', s == 400, j)
s, j = call('/api/route-report', dict(rr, msg='buy now http://a.example http://b.example http://c.example'), dev=RD)
check('route report: too many links is refused', s == 400, j)
s, j = call('/api/route-report', dict(rr, hp='http://spam.example', msg='a bot filled the hidden field here'), dev=RD)
check('route report: hidden field answers ok but saves nothing', s == 200 and j.get('id') == 0, j)
s, j = call('/api/route-report', rr, dev=RD)
check('route report saved', s == 200 and j.get('id', 0) > 0, j)
rid = j.get('id')
s, j = call('/api/route-report', rr, dev=RD)
check('route report: the same text twice is saved once', s == 200 and j.get('id') == rid and j.get('dup'), j)
s, j = call('/api/route-report', dict(rr, link='https://evil.example/x', msg='Another report with an outside link given.'), dev=RD)
check('route report with an outside page link saved', s == 200 and j.get('id', 0) > rid, j)
rid2 = j.get('id')
s, j = call('/api/mod/route-reports', key='wrong')
check('route reports need the moderator key', s == 401, s)
s, j = call('/api/mod/route-reports', key=MOD)
mine = {x['id']: x for x in j.get('reports', [])} if s == 200 else {}
check('moderator lists the route reports', s == 200 and rid in mine and rid2 in mine and len([x for x in j['reports'] if 'bot filled' in x['msg']]) == 0, j)
check('moderator sees the details, outside link dropped', mine.get(rid, {}).get('contact') == 'test@example.com' and mine.get(rid, {}).get('route') == 'Jeep Fairview-Quiapo' and not mine.get(rid2, {}).get('link'), mine)
s, j = call('/api/mod/route-report/%d' % rid, {'action': 'done', 'note': 'added'}, key=MOD)
s2, j2 = call('/api/mod/route-reports', key=MOD)
check('done report leaves the new list', s == 200 and rid not in [x['id'] for x in j2['reports']], j2)
s2, j2 = call('/api/mod/route-reports?all=1', key=MOD)
check('done report shows with all=1', any(x['id'] == rid and x['status'] == 'done' and x['note'] == 'added' for x in j2['reports']), j2)
s, j = call('/api/mod/route-report/%d' % rid2, {'action': 'ban'}, key=MOD)
check('moderator deletes and bans', s == 200, j)
s, j = call('/api/route-report', dict(rr, msg='A different report from the banned phone.'), dev=RD)
check('banned phone cannot send route reports', s == 403, j)
call('/api/mod/unban/' + mine.get(rid, {}).get('dev', 'x'), {}, key=MOD)
RD2 = dev()
codes = [call('/api/route-report', dict(rr, msg='Report number %d about a wrong fare.' % n, kind='wrong-fare'), dev=RD2)[0] for n in range(9)]
check('route reports: 8 a day per phone', codes[:8] == [200] * 8 and codes[8] == 429, codes)

s, j = call('/api/backup/run', {}, key='nope')
check('backup needs its key', s == 401, s)
s, j = call('/api/backup/run', {}, key=BACKUP)
check('backup runs', s == 200 and j.get('ok') and j['counts']['reports'] > 0, j)
s, j = call('/api/backup', key=BACKUP)
check('backup files listed', s == 200 and len(j.get('files', [])) >= 6, j)

# Commute Mo live traffic: with no TOMTOM_KEY the Worker answers 204 (no live traffic) and never calls TomTom
s, j = call('/api/traffic/12/3425/1879')
check('traffic with no key: 204', s == 204, (s, j))
s, j = call('/api/traffic/12/0/0')
check('traffic outside the Philippines: 204', s == 204, (s, j))
s, j = call('/api/traffic/13/6850/3758')
check('traffic at another zoom: 204', s == 204, (s, j))

# Commute Mo train advisories: read from the LRTA, LRMC and DOTr MRT-3 pages (live; a page that is down shows "unknown")
s, j = call('/api/advisories')
L = j.get('lines', {}) if s == 200 else {}
check('advisories list every line', s == 200 and all(k in L for k in ('l1', 'l2', 'm3', 'pnr', 'cr')), j)
check('advisories have a known status', all(L[k]['status'] in ('ok', 'notice', 'alert', 'unknown', 'off') for k in L), L)
print('     advisories: ' + ', '.join('%s %s%s' % (L[k]['name'], L[k]['status'], ' (stale)' if L[k].get('stale') else '') for k in L))

print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
