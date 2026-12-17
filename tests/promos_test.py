#!/usr/bin/env python3
"""Test of Krudo's promos: the report server's promo routes, then (with OUTDIR) the promos section on Krudo and the moderator page in a browser.
Usage: python3 tests/promos_test.py [OUTDIR] [API] [SITE]
Expects the Worker at API (MOD_KEY=modkey-test-123) and the site at SITE, as in .github/workflows/test.yml.
Without OUTDIR only the API checks run (no browser needed)."""
import datetime, json, os, sys, urllib.request, urllib.error

OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] != '-' else ''
API = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8787'
SITE = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8788'
MOD = 'modkey-test-123'
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
fails, errors = [], []
TODAY = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=8)).date()
def day(n): return (TODAY + datetime.timedelta(days=n)).isoformat()


def call(path, body=None, key=None):
    h = {'Accept': 'application/json'}
    data = None
    if body is not None: data = json.dumps(body).encode(); h['Content-Type'] = 'application/json'
    if key: h['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request(API + path, data=data, headers=h, method='POST' if data is not None else 'GET')
    try:
        with opener.open(req, timeout=20) as r: return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        b = e.read()
        try: return e.code, json.loads(b)
        except Exception: return e.code, b


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)


def public_ids():
    s, j = call('/api/promos')
    return [p['id'] for p in j.get('promos', [])] if s == 200 else None


# ---------- API ----------
seed = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'promos.json')))['promos']
check('seed file: every promo has an id, kind and https source', all(p.get('id') and p.get('kind') and str(p.get('src', '')).startswith('https://') for p in seed))
check('seed file: ids are unique', len({p['id'] for p in seed}) == len(seed))
s, j = call('/api/mod/promos', key='nope')
check('promo list needs the moderator key', s == 401, s)
s, j = call('/api/mod/promos/import', {'promos': seed}, key=MOD)
check('seed promos load', s == 200 and j.get('added') == len(seed) and not j.get('bad'), j)
s, j = call('/api/mod/promos/import', {'promos': seed}, key=MOD)
check('loading again adds nothing', s == 200 and j.get('added') == 0, j)

base = {'brand': 'Petron', 'what': 'Test lang', 'who': '', 'area': 'Metro Manila', 'src': 'https://www.petron.com/latest-promotions/', 'srcname': 'Petron'}
ids = {}
for name, kind, start, end in (('ended', 'raffle', day(-10), day(-1)), ('today', 'discount', day(-3), day(0)), ('soon', 'freebie', day(2), day(5)), ('ongoing', 'points', None, None)):
    s, j = call('/api/mod/promos', dict(base, kind=kind, title='TEST promo ' + name, start=start, end=end), key=MOD)
    check('moderator adds the %s promo' % name, s == 200 and j.get('id'), j)
    ids[name] = j.get('id')
pub = public_ids()
check('ended promo is not public', ids['ended'] not in pub, pub)
check('promo ending today is still public', ids['today'] in pub, pub)
check('upcoming promo is public', ids['soon'] in pub, pub)
check('ongoing promo is public', ids['ongoing'] in pub, pub)
check('seed promos that have not ended are public', all(p['id'] in pub for p in seed if not p.get('end') or p['end'] >= day(0)), pub)
s, j = call('/api/promos');
ongo = [p for p in j['promos'] if p['id'] == ids['ongoing']]
check('ongoing promo gets "Tuloy-tuloy"', ongo and ongo[0]['until'] == 'Tuloy-tuloy', ongo)

for bad, why in ((dict(base, kind='raffle', title='x', src='http://x'), 'non-https source'), (dict(base, kind='lotto', title='x'), 'unknown kind'),
                 (dict(base, kind='raffle', title='x', start='2026-12-31', end='2026-12-01'), 'end before start'), (dict(base, kind='raffle', title='x', end='31/12/2026'), 'bad date'),
                 (dict(base, kind='raffle', title=''), 'no title')):
    s, j = call('/api/mod/promos', bad, key=MOD)
    check('refused: ' + why, s == 400, (s, j))

s, j = call('/api/mod/promos', dict(base, id=ids['today'], kind='discount', title='TEST promo today edited', start=day(-3), end=day(0)), key=MOD)
check('moderator edits a promo', s == 200)
s, j = call('/api/promos')
check('edit shows on the public list', any(p['title'] == 'TEST promo today edited' for p in j['promos']), j)
s, j = call('/api/mod/promo/' + ids['today'], {'action': 'hide'}, key=MOD)
check('hidden promo leaves the public list', s == 200 and ids['today'] not in public_ids())
s, j = call('/api/mod/promo/' + ids['today'], {'action': 'show'}, key=MOD)
check('shown again', s == 200 and ids['today'] in public_ids())
victim = seed[-1]['id']
s, j = call('/api/mod/promo/' + victim, {'action': 'delete'}, key=MOD)
s2, j2 = call('/api/mod/promos/import', {'promos': seed}, key=MOD)
check('deleted seed promo does not come back on a new load', s == 200 and j2.get('added') == 0 and victim not in public_ids(), (j, j2))
s, j = call('/api/mod/promos', key=MOD)
check('moderator list has ended promos too', s == 200 and ids['ended'] in [p['id'] for p in j['promos']] and victim not in [p['id'] for p in j['promos']], j)
for k in ('ended', 'soon', 'ongoing'):
    call('/api/mod/promo/' + ids[k], {'action': 'delete'}, key=MOD)

# ---------- browser ----------
if OUT:
    from playwright.sync_api import sync_playwright
    os.makedirs(OUT, exist_ok=True)

    def cfg(api):
        return "window.PRESYO={api:%s,site:%s,turnstile:'',reportCities:['paranaque'],esriKey:'',email:'dunong.org@gmail.com'};" % (json.dumps(api), json.dumps(SITE))

    def local_only(ctx, api):
        ctx.route(lambda u: not u.startswith(('http://127.0.0.1', 'http://localhost', 'data:', 'blob:')), lambda r: r.fulfill(status=204, body=''))
        ctx.route('**/assets/config.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body=cfg(api)))

    def watch(page, label):
        page.on('pageerror', lambda e: errors.append('%s: %s' % (label, e)))
        page.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and not (expect_400 and 'status of 400' in m.text) and errors.append('%s console: %s' % (label, m.text)))

    expect_400 = []  # filled only while the form is meant to get a refusal from the server
    live = [p for p in seed if p['id'] != victim and (not p.get('end') or p['end'] >= day(0))]
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for name, vp in (('phone', {'width': 390, 'height': 844}), ('desktop', {'width': 1280, 'height': 900})):
            ctx = br.new_context(viewport=vp, locale='fil-PH', timezone_id='Asia/Manila')
            local_only(ctx, API)
            pg = ctx.new_page(); watch(pg, 'promos-' + name)
            pg.goto(SITE + '/krudo/', wait_until='networkidle')
            pg.wait_for_selector('#pr-list .promo', timeout=15000)
            n = pg.locator('#pr-list .promo').count()
            # the seed promos that have not ended, plus the test promo that ends today
            check(name + ': promos section shows the running promos', n == len(live) + 1, (n, len(live) + 1))
            check(name + ': promo ending today says so', 'Huling araw ngayon' in pg.locator('#pr-list .promo:has-text("TEST promo today edited")').inner_text())
            check(name + ': each promo links its source', pg.locator('#pr-list .promo .src a[href^="https://"]').count() == n)
            check(name + ': summary line', 'promo mula sa' in pg.locator('#pr-sum').inner_text(), pg.locator('#pr-sum').inner_text())
            btn = pg.locator('#pr-kinds button[data-k="points"]')
            if btn.count():
                btn.click()
                pts = len([p for p in live if p['kind'] == 'points'])
                check(name + ': kind filter shows only rewards points', pg.locator('#pr-list .promo').count() == pts, pg.locator('#pr-list .promo').count())
                pg.locator('#pr-kinds button[data-k=""]').click()
            check(name + ': no sideways scroll', pg.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'))
            pg.locator('#promos').scroll_into_view_if_needed()
            pg.locator('#promos').screenshot(path=os.path.join(OUT, 'promos-' + name + '.png'))
            ctx.close()

        # without the report server, the list comes from data/promos.json
        ctx = br.new_context(viewport={'width': 390, 'height': 844}, timezone_id='Asia/Manila')
        local_only(ctx, ''); pg = ctx.new_page(); watch(pg, 'promos-file')
        pg.goto(SITE + '/krudo/', wait_until='networkidle')
        pg.wait_for_selector('#pr-list .promo', timeout=15000)
        want = len([p for p in seed if not p.get('end') or p['end'] >= day(0)])
        check('without the server: promos come from data/promos.json', pg.locator('#pr-list .promo').count() == want, (pg.locator('#pr-list .promo').count(), want))
        ctx.close()

        # moderator page: add a promo with the form, then delete it
        ctx = br.new_context(viewport={'width': 1280, 'height': 900}, timezone_id='Asia/Manila')
        local_only(ctx, API); pg = ctx.new_page(); watch(pg, 'mod-promos')
        pg.on('dialog', lambda d: d.accept())
        pg.goto(SITE + '/mod/', wait_until='networkidle')
        pg.fill('#key', MOD); pg.click('#login button')
        pg.wait_for_selector('#pf-list .it', timeout=15000)
        check('mod: promo list loads', pg.locator('#pf-list .it').count() >= len(live), pg.locator('#pf-list .it').count())
        pg.fill('#pf-brand', 'Seaoil'); pg.select_option('#pf-kind', 'service'); pg.fill('#pf-title', 'TEST Libreng PMS')
        pg.fill('#pf-what', 'Libreng check-up'); pg.fill('#pf-end', day(3)); pg.fill('#pf-src', 'https://www.seaoil.com.ph/'); pg.fill('#pf-srcname', 'Seaoil')
        pg.click('#pf-go')
        pg.wait_for_selector('#pf-list .it:has-text("TEST Libreng PMS")', timeout=10000)
        check('mod: form adds a promo', 'TEST Libreng PMS' in pg.locator('#pf-list').inner_text())
        s, j = call('/api/promos')
        check('mod: new promo is public', any(p['title'] == 'TEST Libreng PMS' for p in j['promos']), j)
        expect_400.append(1)
        pg.fill('#pf-src', 'http://x'); pg.fill('#pf-title', 'x'); pg.fill('#pf-brand', 'x'); pg.click('#pf-go')
        pg.wait_for_function("document.getElementById('pf-err').textContent.length > 0", timeout=5000)
        expect_400.clear()
        check('mod: form shows the server error', 'https' in pg.locator('#pf-err').inner_text(), pg.locator('#pf-err').inner_text())
        pg.locator('#promos-mod').screenshot(path=os.path.join(OUT, 'mod-promos.png'))
        pg.locator('#pf-list .it:has-text("TEST Libreng PMS") button[data-pa="delete"]').click()
        pg.wait_for_function("!document.getElementById('pf-list').textContent.includes('TEST Libreng PMS')", timeout=10000)
        check('mod: delete removes it', 'TEST Libreng PMS' not in pg.locator('#pf-list').inner_text())
        ctx.close(); br.close()

# leave the seed list as it was for later tests
call('/api/mod/promo/' + ids['today'], {'action': 'delete'}, key=MOD)
for e in errors: print('page error: ' + e)
if errors: fails.append('page errors')
print('\n%d failed' % len(fails) if fails else '\nall passed')
sys.exit(1 if fails else 0)
