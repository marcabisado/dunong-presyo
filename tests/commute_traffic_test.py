#!/usr/bin/env python3
"""Browser test of Commute Mo's live traffic (assets/commute-traffic.js) with made-up TomTom tiles.
Usage: python3 tests/commute_traffic_test.py [SITE] [OUTDIR]
SITE serves the built site (default: starts python3 -m http.server on port 8779 in the repo). The report server is not
needed: /api/traffic/... is answered by the test with tiles drawn along the trip's own rides. Checks:
no tiles (204) → no live row, times unchanged; jammed roads (25% of free-flow speed) → a live row, the trip takes longer
than in heavy traffic estimates; empty roads → about the light-traffic time; a closed lane on the other side of the road
is ignored; tiles are asked once and shared. Set USE_SYSTEM_CHROME=1 to use /usr/bin/google-chrome."""
import os, sys, json, math, struct, subprocess, time, datetime
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1] if len(sys.argv) > 1 else None
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/shots'
os.makedirs(OUT, exist_ok=True)
os.environ['NO_PROXY'] = '*'
API = 'https://traffic.test'
Z, EXT = 12, 4096
# start and destination; TRAFFIC_TRIP='@lat,lng|@lat,lng' tries another (it needs a jeep, bus or UV ride)
TRIP = os.environ.get('TRAFFIC_TRIP', '@14.65340,121.05330|@14.59900,120.98420').split('|')
CHROME = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable') if os.path.exists(p) and os.environ.get('USE_SYSTEM_CHROME')), None)
fails = []


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:400]))
    if not cond: fails.append(name)


# ---------- a tiny Mapbox vector tile writer (only lines, as TomTom's traffic flow tiles) ----------
def varint(n):
    out = b''
    while True:
        b = n & 0x7f; n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n: return out


def field(num, wire, payload):
    key = varint((num << 3) | wire)
    if wire == 0: return key + varint(payload)
    if wire == 1: return key + payload
    return key + varint(len(payload)) + payload


def zz(n): return (n << 1) ^ (n >> 31)


def world(lat, lng):
    W = EXT * 2 ** Z
    s = math.sin(math.radians(lat))
    return (lng + 180) / 360 * W, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * W


def tile(lines_, tx, ty, v4=False):
    """lines_: [(points [[lat,lng]...], relative speed, category)] → one tile's bytes"""
    keys = ['road_type', 'traffic_level'] if v4 else ['road_category', 'relative_speed']
    vals, feats = [], b''
    for pts, r, cat in lines_:
        geom, px, py = [], 0, 0
        xy = [world(*p) for p in pts]
        xy = [(round(x - tx * EXT), round(y - ty * EXT)) for x, y in xy]
        geom.append((1 << 3) | 1); geom += [zz(xy[0][0] - px), zz(xy[0][1] - py)]; px, py = xy[0]
        geom.append(((len(xy) - 1) << 3) | 2)
        for x, y in xy[1:]: geom += [zz(x - px), zz(y - py)]; px, py = x, y
        vals.append(field(1, 2, cat.encode())); vals.append(field(3, 1, struct.pack('<d', r)))
        tags = [0, len(vals) - 2, 1, len(vals) - 1]
        feats += field(2, 2, field(2, 2, b''.join(varint(t) for t in tags)) + field(3, 0, 2) + field(4, 2, b''.join(varint(g) for g in geom)))
    layer = field(15, 0, 2) + field(1, 2, b'Traffic flow') + feats + b''.join(field(3, 2, k.encode()) for k in keys) + b''.join(field(4, 2, v) for v in vals) + field(5, 0, EXT)
    return field(3, 2, layer)


server = None
if not SITE:
    subprocess.run([sys.executable, 'tools/build.py'], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    server = subprocess.Popen([sys.executable, '-m', 'http.server', '8779', '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    SITE = 'http://127.0.0.1:8779'
    time.sleep(1)

MODE = {'lines': [], 'v4': False}
ASKED = []


def on_traffic(route):
    p = route.request.url.split('/api/traffic/')[1].split('?')[0].split('/')
    z, x, y = map(int, p)
    ASKED.append((x, y))
    if not MODE['lines']: return route.fulfill(status=204, headers={'Access-Control-Allow-Origin': '*'})
    route.fulfill(status=200, body=tile(MODE['lines'], x, y, MODE['v4']), headers={'Content-Type': 'application/x-protobuf', 'Access-Control-Allow-Origin': '*'})


RIDES = """() => { const C=CommuteMo, out=[];
 for(let i=0;C.at(i);i++)for(const l of C.at(i).j.legs)if(l.mode!=='walk'&&!/^(l1|l2|m3)$/.test(l.sm)&&l.sm!=='cr'&&l.sm!=='ferry')out.push(l.path||C.routes[l.route].s.slice(l.b,l.i+1).map(s=>[C.stops[s].lat,C.stops[s].lng]));
 return out }"""
# the first shown trip with a road ride
TRIPJS = """() => { let i=0;while(CommuteMo.at(i+1)&&!CommuteMo.at(i).j.legs.some(l=>l.mode!=='walk'&&!/^(l1|l2|m3)$/.test(l.sm)&&l.sm!=='cr'))i++;const j=CommuteMo.at(i).j; return {min:j.min, live:j.live, legs:j.legs.map(l=>({m:l.mode,km:l.km,min:l.min,live:l.live,sm:l.sm})),
 light:j.legs.reduce((s,l)=>s+(l.mode==='walk'?l.min:CommuteMo.mins(l.sm,l.km,'light')),0),
 heavy:j.legs.reduce((s,l)=>s+(l.mode==='walk'?l.min:CommuteMo.mins(l.sm,l.km,'heavy')),0)} }"""


def replan(page, live=True):
    page.evaluate("() => { CommuteTraffic._tiles.clear(); CommuteMo.go() }")
    page.wait_for_function("() => CommuteMo.at(0) && !document.querySelector('.cm-empty')", timeout=60000)
    if live:
        try: page.wait_for_function("() => CommuteMo.at(0) && [0,1,2,3,4,5].some(i=>CommuteMo.at(i)&&CommuteMo.at(i).j.live)", timeout=30000)
        except Exception: pass
    page.wait_for_timeout(3000)


try:
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=CHROME) if CHROME else pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 390, 'height': 900}, locale='fil-PH', timezone_id='Asia/Manila', service_workers='block')
        ctx.route('**/assets/config.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body="window.PRESYO={api:%s,site:%s,turnstile:'',reportCities:['paranaque'],esriKey:'',email:'dunong.org@gmail.com'};" % (json.dumps(API), json.dumps(SITE))))
        ctx.route('**/api/traffic/**', on_traffic)
        ctx.route(API + '/**', lambda r: r.fulfill(status=404, body='{}', headers={'Access-Control-Allow-Origin': '*'}) if '/api/traffic/' not in r.request.url else on_traffic(r))
        page = ctx.new_page()
        # a weekday, 10 AM in Manila: no rush hour, no late-night waits
        page.clock.set_system_time(datetime.datetime(2026, 12, 22, 2, 0, tzinfo=datetime.timezone.utc))
        errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        # Philcoa to Quiapo (jeeps on Commonwealth and Quezon Avenue), leaving now, traffic on Auto
        page.goto(SITE + '/commute/?from=' + TRIP[0] + '&to=' + TRIP[1], wait_until='domcontentloaded')
        try: page.wait_for_function("() => window.CommuteMo && CommuteMo.at(0)", timeout=90000)
        except Exception:
            print(page.evaluate("() => [!!window.CommuteMo, (document.getElementById('c-out')||{}).innerText, location.href]"), errs); raise
        page.wait_for_timeout(3000)
        check('config points at the test server', page.evaluate("() => (window.PRESYO||{}).api") == API)
        check('traffic file loaded', page.evaluate("() => !!window.CommuteTraffic"))

        # 1. no live traffic (204)
        base = page.evaluate(TRIPJS)
        check('204: no live row', page.locator('.cm-trip[open] .cm-tr.live').count() == 0)
        check('204: trip not marked live', not base['live'], base['live'])
        check('204: tiles were asked for', len(ASKED) > 0, ASKED)
        rides = page.evaluate(RIDES)
        check('trip has road rides', len(rides) > 0, base['legs'])

        # 2. jammed: 25% of free flow along every road ride; a closed road the other way must not count
        MODE['lines'] = [(pts, 0.25, 'primary') for pts in rides] + [(list(reversed(pts)), 0.0, 'primary') for pts in rides]
        ASKED.clear(); replan(page)
        jam = page.evaluate(TRIPJS)
        check('jam: trip marked live', bool(jam['live']), jam)
        check('jam: live speed read as about 25%', jam['live'] and abs(jam['live']['r'] - 0.25) < 0.04, jam['live'])
        check('jam: longer than the heavy-traffic estimate', jam['min'] > jam['heavy'], (jam['min'], jam['heavy']))
        check('jam: live row shown and highlighted', page.locator('.cm-trip[open] .cm-tr.live.on').count() == 1)
        check('jam: says TomTom', 'TomTom' in page.locator('.cm-trip[open] .cm-sub').inner_text())
        check('jam: each tile asked once', len(ASKED) == len(set(ASKED)), ASKED)
        page.screenshot(path=os.path.join(OUT, 'traffic-jam.png'), full_page=False)
        page.locator('.cm-trip[open] .cm-traffic').screenshot(path=os.path.join(OUT, 'traffic-jam-bars.png'))

        # 3. empty roads (version 4 tiles: traffic_level, road_type)
        MODE['lines'] = [(pts, 1.0, 'Major road') for pts in rides]; MODE['v4'] = True
        replan(page)
        free = page.evaluate(TRIPJS)
        check('free flow: trip marked live', bool(free['live']), free)
        check('free flow: about the light-traffic time', free['live'] and abs(free['min'] - free['light']) < 2, (free['min'], free['light']))
        check('free flow: faster than jammed', free['min'] < jam['min'], (free['min'], jam['min']))

        # 4. a later departure ignores live traffic
        page.evaluate("() => { const w=document.getElementById('c-when'); w.value='dep'; w.dispatchEvent(new Event('change')); const a=document.getElementById('c-at'); a.value=new Date(Date.now()+8*3600e3+5*3600e3).toISOString().slice(0,16); a.dispatchEvent(new Event('change')) }")
        page.wait_for_timeout(4000)
        later = page.evaluate(TRIPJS)
        check('5 hours later: not live', not later['live'], later['live'])
        check('no page errors', not errs, errs)
        br.close()
finally:
    if server: server.terminate()

print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
