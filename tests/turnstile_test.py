#!/usr/bin/env python3
"""Bot check (Turnstile) test, with Cloudflare's public test keys that always pass.
Expects a second local Worker at API that has TURNSTILE_SECRET set to the always-pass test secret
(see .github/workflows/test.yml), and the site at SITE. Checks that a report with no token is refused,
and that a report sent from the page (which loads the real Turnstile script) goes through.
Usage: python3 tests/turnstile_test.py OUTDIR [API] [SITE]"""
import json, os, secrets, sys, urllib.request, urllib.error
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
API = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8789'
SITE = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8788'
TEST_SITEKEY = '1x00000000000000000000AA'   # Cloudflare's documented always-pass site key
os.makedirs(OUT, exist_ok=True)
fails = []

def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)

def post(path, body):
    req = urllib.request.Request(API + path, json.dumps(body).encode(), {'Content-Type': 'application/json', 'X-Device': secrets.token_hex(16)})
    try:
        with urllib.request.urlopen(req) as r: return r.status, json.load(r)
    except urllib.error.HTTPError as e: return e.code, json.load(e)

with urllib.request.urlopen(SITE + '/data/stations/paranaque.json') as r:
    stations = json.load(r)['stations']
req = urllib.request.Request(API + '/api/mod/stations/import', json.dumps({'city': 'paranaque', 'stations': stations}).encode(),
                             {'Content-Type': 'application/json', 'Authorization': 'Bearer modkey-test-123'})
urllib.request.urlopen(req).read()
with urllib.request.urlopen(API + '/api/board?city=paranaque') as r:
    st = [s for s in json.load(r)['stations'] if s['brand'] == 'Caltex'][0]
s, j = post('/api/reports', {'station': st['id'], 'fuel': 'RON 91', 'price': 71.0})
check('report without a bot check token is refused', s == 403, (s, j))
check('the refusal says why and asks the page to retry', j.get('bot') == 'missing-input-response' and j.get('retry') is True, j)
with urllib.request.urlopen(API + '/api/health') as r:
    check('health says the bot check is on', json.load(r).get('bot') is True)

cfg = ("window.PRESYO={api:%s,site:%s,turnstile:%s,reportCities:['paranaque'],esriKey:'',email:'dunong.org@gmail.com'};"
       % (json.dumps(API), json.dumps(SITE), json.dumps(TEST_SITEKEY)))
with sync_playwright() as pw:
    br = pw.chromium.launch()
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='fil-PH', timezone_id='Asia/Manila')
    ok_hosts = ('http://127.0.0.1', 'http://localhost', 'data:', 'blob:', 'https://challenges.cloudflare.com')
    ctx.route(lambda u: not u.startswith(ok_hosts), lambda r: r.fulfill(status=204, body=''))
    ctx.route('**/assets/config.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body=cfg))
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: print('page error:', e))
    pg.on('console', lambda m: m.type == 'error' and print('console:', m.text[:300]))
    pg.on('requestfailed', lambda r: print('request failed:', r.url[:120], r.failure))
    pg.goto(SITE + '/krudo/', wait_until='networkidle')
    try:
        pg.wait_for_function("document.getElementById('board').children.length || /Wala pang report/.test(document.body.innerText)", timeout=20000)
    except Exception:
        pg.screenshot(path='%s/turnstile-noboard.png' % OUT, full_page=True)
        print(pg.locator('body').inner_text()[:1500])
        raise
    pg.click('#btn-report'); pg.wait_for_selector('#dlg-report[open]')
    pg.fill('#rp-q', 'Caltex')
    pg.wait_for_selector('#rp-list [data-pick]')
    pg.locator('#rp-list [data-pick]').first.click()
    pg.select_option('#rp-fuel', 'RON 91')
    pg.fill('#rp-price', '71.20')
    pg.click('#rp-go')   # sent right away: the page must wait for the token, not send without one
    pg.wait_for_selector('.toast', timeout=30000)
    t = pg.locator('.toast').first.inner_text()
    check('report with the bot check goes through from the page', t.startswith('Salamat'), t)
    pg.screenshot(path='%s/turnstile-report.png' % OUT)
    # an old or used token: the server says retry, and the page gets a new token and sends once more by itself
    sent = []
    def once_old(route):
        if route.request.method != 'POST': return route.continue_()
        sent.append(json.loads(route.request.post_data or '{}').get('token', ''))
        if len(sent) == 1:
            route.fulfill(status=403, content_type='application/json', headers={'Access-Control-Allow-Origin': '*'},
                          body=json.dumps({'error': 'Hindi pumasa ang bot check. Subukan ulit.', 'bot': 'timeout-or-duplicate', 'retry': True}))
        else: route.continue_()
    pg.route('**/api/reports', once_old)
    pg.wait_for_selector('.toast', state='detached', timeout=15000)
    pg.click('#btn-report'); pg.wait_for_selector('#dlg-report[open]')
    pg.fill('#rp-q', 'Caltex'); pg.wait_for_selector('#rp-list [data-pick]')
    pg.locator('#rp-list [data-pick]').last.click()
    pg.select_option('#rp-fuel', 'Diesel')
    pg.fill('#rp-price', '84.20')
    pg.click('#rp-go')
    pg.wait_for_selector('.toast', timeout=30000)
    t = pg.locator('.toast').first.inner_text()
    check('after an old-token refusal the page sends again with a new token', t.startswith('Salamat') and len(sent) == 2 and all(sent), (t, len(sent)))
    br.close()
if fails: sys.exit('%d check(s) failed' % len(fails))
print('all bot check tests passed')
