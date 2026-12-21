#!/usr/bin/env python3
"""Browser test of Commute Mo's trip mode and route reports, run after tests/api_test.py.
Usage: python3 tests/commute_trip_test.py OUTDIR [API] [SITE]
Expects the Worker at API and the site at SITE, as in .github/workflows/test.yml. Checks:
the "Simulan ang biyahe" button on each trip; trip mode opening with the GPS dot; a ride followed point by point
with the "Malapit na" and "Bumaba na" alerts (vibration, sound); moving on to the next step by itself; the end of the trip;
a reload offering to continue the trip; and a route report sent from a trip and seen on the moderator list.
Saves screenshots to OUTDIR and fails on any page error."""
import os, sys, json, math, time, urllib.request
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
API = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8787'
SITE = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8788'
MOD = 'modkey-test-123'
# start and destination (SM North EDSA to Greenbelt by default); TRIP='@lat,lng|@lat,lng' tries another
TRIP = os.environ.get('TRIP', '@14.65660,121.02970|@14.55240,121.02130')
os.makedirs(OUT, exist_ok=True)
os.environ['NO_PROXY'] = '*'
fails, errors = [], []
CONFIG = ("window.PRESYO={api:%s,site:%s,turnstile:'',reportCities:['paranaque'],esriKey:'',email:'dunong.org@gmail.com'};" % (json.dumps(API), json.dumps(SITE)))
CHROME = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable') if os.path.exists(p) and os.environ.get('USE_SYSTEM_CHROME')), None)

# records vibrations and beeps instead of making them
SPY = """
window.__vib=[];navigator.vibrate=p=>{window.__vib.push(p);return true};
window.__beeps=0;const AC=window.AudioContext;if(AC){const o=AC.prototype.createOscillator;AC.prototype.createOscillator=function(){window.__beeps++;return o.call(this)}}
"""


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)


def mod(path):
    req = urllib.request.Request(API + path, headers={'Authorization': 'Bearer ' + MOD})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=20) as r: return json.loads(r.read())


def lerp(a, b, k): return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]


def along(pts, n):
    """n points evenly along a line of [lat, lng] points"""
    d = [0]
    for i in range(1, len(pts)):
        d.append(d[-1] + math.hypot(pts[i][0] - pts[i - 1][0], (pts[i][1] - pts[i - 1][1]) * math.cos(math.radians(pts[i][0]))))
    out = []
    for k in range(n + 1):
        s = d[-1] * k / n
        i = max(0, min(len(pts) - 2, next((j for j in range(1, len(d)) if d[j] >= s), len(d) - 1) - 1))
        seg = (d[i + 1] - d[i]) or 1
        out.append(lerp(pts[i], pts[i + 1], (s - d[i]) / seg))
    return out


with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=CHROME) if CHROME else pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='fil-PH', timezone_id='Asia/Manila',
                         geolocation={'latitude': 14.6566, 'longitude': 121.0290, 'accuracy': 15}, permissions=['geolocation'])
    ctx.route(lambda u: not u.startswith(('http://127.0.0.1', 'http://localhost', 'data:', 'blob:')), lambda r: r.fulfill(status=204, body=''))
    ctx.route('**/assets/config.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body=CONFIG))
    ctx.add_init_script(SPY)
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: errors.append('page: %s' % e))
    pg.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and errors.append('console: %s' % m.text))
    pg.goto(SITE + '/commute/?from=%s&to=%s' % tuple(TRIP.split('|')), wait_until='domcontentloaded')
    pg.wait_for_selector('.cm-trip .ct-go [data-ct-start]', timeout=90000)
    n = pg.locator('.cm-trip').count()
    check('each trip has a start button', pg.locator('[data-ct-start]').count() == n and n >= 1, n)
    check('each trip has a report link', pg.locator('[data-ct-rep]').count() == n)
    check('missing-route button under the results', pg.locator('.ct-missing button').count() == 1)
    pg.screenshot(path=OUT + '/trip-0-results.png', full_page=False)

    pg.locator('.cm-trip').first.locator('[data-ct-start]').click()
    pg.wait_for_selector('#c-trip[open]')
    check('trip mode opens', pg.locator('#c-trip').is_visible())
    pg.wait_for_function("document.querySelector('#ct-gps').textContent.includes('±')", timeout=15000)
    check('GPS position shown', '±15 m' in pg.locator('#ct-gps').inner_text(), pg.locator('#ct-gps').inner_text())
    trip = pg.evaluate('CommuteTrip.trip')
    steps = trip['steps']
    print('     trip:', ' › '.join(s['mode'] for s in steps), '·', len(steps), 'steps')
    check('trip copied with steps and lines', len(steps) >= 2 and all(len(s['pts']) >= 2 for s in steps))
    pg.screenshot(path=OUT + '/trip-1-start.png')

    # follow the trip: walk each walking step, ride each ride, checking the alerts on the rides
    def at(p, acc=12, speed=None):
        pg.evaluate('([la,ln,a,s]) => CommuteTrip._onPos({coords:{latitude:la,longitude:ln,accuracy:a,speed:s}})', [p[0], p[1], acc, speed])

    rides = 0
    for k, s in enumerate(steps):
        cur = pg.evaluate('CommuteTrip.trip.cur')
        if cur != k:
            check('step %d reached in order' % (k + 1), False, cur); break
        if s['mode'] == 'walk':
            for p in along(s['pts'], 6): at(p, speed=1.2)
        else:
            rides += 1
            seen_warn = seen_now = False
            pts = along(s['pts'], 80)
            for i, p in enumerate(pts):
                at(p, speed=6)
                txt = pg.locator('#ct-alert').inner_text() if pg.locator('#ct-alert').is_visible() else ''
                if ('Malapit na' in txt) and not seen_warn:
                    seen_warn = True
                    if rides == 1: pg.screenshot(path=OUT + '/trip-2-warn.png')
                if 'Bumaba na' in txt and not seen_now:
                    seen_now = True
                    if rides == 1: pg.screenshot(path=OUT + '/trip-3-getoff.png')
                if pg.evaluate('CommuteTrip.trip.cur') != k or pg.evaluate('CommuteTrip.trip.done'): break
            w = pg.evaluate('CommuteTrip.trip.warned[%d]' % k) or {}
            check('ride %d (%s): "get ready" alert' % (rides, s['mode']), w.get('warn') == 1, w)
            check('ride %d (%s): "get off now" alert' % (rides, s['mode']), w.get('now') == 1, w)
        if k == 0 and s['mode'] == 'walk':
            pg.screenshot(path=OUT + '/trip-1b-walked.png')
    vib = pg.evaluate('window.__vib')
    check('phone vibrated for the alerts', len(vib) >= 2 * rides, vib)
    check('beeped for the alerts', pg.evaluate('window.__beeps') >= 5 * rides - 1, pg.evaluate('window.__beeps'))
    check('trip ends at the destination', pg.evaluate('CommuteTrip.trip.done') is True, pg.evaluate('CommuteTrip.trip.cur'))
    check('arrival shown', 'Nakarating ka na' in pg.locator('#ct-now').inner_text(), pg.locator('#ct-now').inner_text())
    pg.screenshot(path=OUT + '/trip-4-arrived.png')

    # back one step, then a reload offers to continue
    pg.locator('#ct-prev').click()
    check('back goes to the last step', pg.evaluate('CommuteTrip.trip.done') is False)
    pg.reload(wait_until='domcontentloaded')
    pg.wait_for_selector('.ct-resume', timeout=90000)
    check('reload offers to continue the trip', trip['a'] in pg.locator('.ct-resume').inner_text(), pg.locator('.ct-resume').inner_text())
    pg.screenshot(path=OUT + '/trip-5-resume.png')
    pg.locator('.ct-resume [data-r=go]').click()
    pg.wait_for_selector('#c-trip[open]')
    check('trip continues at the same step', pg.evaluate('CommuteTrip.trip.cur') == len(steps) - 1)
    pg.on('dialog', lambda d: d.accept())
    pg.locator('#ct-end').click()
    check('end trip closes trip mode', not pg.locator('#c-trip').is_visible() and pg.evaluate("localStorage.getItem('commute.trip')") is None)

    # report a problem with a trip
    pg.wait_for_selector('.cm-trip [data-ct-rep]', timeout=90000)
    pg.locator('.cm-trip').first.locator('[data-ct-rep]').click()
    pg.wait_for_selector('#c-rep[open]')
    check('report form opens with this trip', trip['a'][:20] in pg.locator('#cr-ctx').text_content() and pg.locator('#cr-kind').input_value() == 'wrong-route')
    pg.locator('#cr-msg').fill('ab')
    pg.locator('#cr-go').click()
    check('too-short report stopped on the page', 'Isulat' in pg.locator('#cr-err').inner_text())
    note = 'Test: the jeep now turns at Quezon Avenue (%d).' % time.time()
    pg.locator('#cr-route').fill('Jeep test route')
    pg.locator('#cr-msg').fill(note)
    pg.screenshot(path=OUT + '/trip-6-report.png')
    pg.wait_for_timeout(3100)
    pg.locator('#cr-go').click()
    pg.wait_for_selector('#cr-ok:not([hidden])', timeout=15000)
    check('report sent', 'Salamat' in pg.locator('#cr-ok').inner_text(), pg.locator('#cr-err').inner_text())
    got = [r for r in mod('/api/mod/route-reports')['reports'] if r['msg'] == note]
    check('moderator sees the report with the trip', got and got[0]['route'] == 'Jeep test route' and trip['a'][:20] in (got[0]['trip'] or '') and got[0]['frm'], got)
    pg.locator('#cr-x').click()

    # English labels
    pg.locator('.lgb[data-l=en]').first.click()
    check('English labels', 'Start trip' in pg.locator('[data-ct-start]').first.inner_text() and 'Missing or wrong route' in pg.locator('.ct-missing button').inner_text())
    pg.locator('.lgb[data-l=tl]').first.click()

    # the moderator page lists route reports
    mp = ctx.new_page()
    mp.on('pageerror', lambda e: errors.append('mod: %s' % e))
    mp.goto(SITE + '/mod/', wait_until='domcontentloaded')
    mp.locator('#key').fill(MOD); mp.locator('#login button').click()
    mp.wait_for_selector('#rr-list .it', timeout=15000)
    check('moderator page shows the route report', note in mp.locator('#rr-list').inner_text())
    mp.locator('#rr-h').scroll_into_view_if_needed()
    mp.screenshot(path=OUT + '/trip-7-mod.png')
    br.close()

for e in errors: print('ERROR', e)
if errors: fails.append('page errors')
print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
