#!/usr/bin/env python3
"""Browser test of the Dunong Presyo pages (the home page and Krudo), run after tests/api_test.py (which loads the station list).
Usage: python3 tests/browser_test.py OUTDIR [API] [SITE]
Serves nothing itself: expects the Worker at API and the site at SITE, as in .github/workflows/test.yml.
Points the page at the local Worker by swapping assets/config.js, then checks:
the Dunong Presyo home page, Krudo's DOE table, the station board, a price report from a new phone,
an old reporter link forwarding to Krudo, the guides, 404, the promise page
and the moderator page. Saves screenshots to OUTDIR and fails on any page error."""
import os, sys, json
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
API = sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:8787'
SITE = sys.argv[3] if len(sys.argv) > 3 else 'http://127.0.0.1:8788'
os.makedirs(OUT, exist_ok=True)
fails, errors = [], []

CONFIG = ("window.PRESYO={api:%s,site:%s,turnstile:'',reportCities:['paranaque'],email:'dunong.org@gmail.com'};"
          % (json.dumps(API), json.dumps(SITE)))


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)


def local_only(ctx):
    """Answer requests to other hosts (analytics beacon, fonts) with an empty reply, so the test needs no internet."""
    ctx.route(lambda u: not u.startswith(('http://127.0.0.1', 'http://localhost', 'data:', 'blob:')),
              lambda r: r.fulfill(status=204, body=''))
    ctx.route('**/assets/config.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=CONFIG))


def watch(page, label):
    page.on('pageerror', lambda e: errors.append('%s: %s' % (label, e)))
    page.on('console', lambda m: m.type == 'error' and 'favicon' not in m.text and errors.append('%s console: %s' % (label, m.text)))


with sync_playwright() as pw:
    br = pw.chromium.launch()
    for name, vp in (('phone', {'width': 390, 'height': 844}), ('desktop', {'width': 1280, 'height': 900})):
        ctx = br.new_context(viewport=vp, locale='fil-PH', timezone_id='Asia/Manila')
        local_only(ctx)
        pg = ctx.new_page(); watch(pg, 'home-' + name)
        pg.goto(SITE + '/krudo/', wait_until='networkidle')
        check(name + ': Krudo title', pg.title().startswith('Krudo'), pg.title())
        rows = pg.locator('#doe tbody tr').count()
        check(name + ': DOE table has brand rows', rows >= 4, rows)
        check(name + ': DOE source line shown', 'Department of Energy' in pg.locator('#doe-src').inner_text())
        pg.wait_for_selector('#board li', timeout=15000)
        check(name + ': station board filled', pg.locator('#board li').count() >= 1)
        check(name + ': report button shown', pg.locator('#btn-report').is_visible())
        check(name + ': guide links listed', pg.locator('a[href*="/guides/"]').count() >= 8)
        pg.screenshot(path='%s/krudo-%s.png' % (OUT, name), full_page=True)

        if name == 'phone':
            # switch fuel and check the table follows
            pg.locator('#fuels button', has_text='Diesel').first.click()
            pg.wait_for_timeout(400)
            # a price report from this new phone
            pg.click('#btn-report')
            pg.wait_for_selector('#dlg-report[open]')
            pg.fill('#rp-q', 'Shell')
            pg.wait_for_selector('#rp-list [data-pick]')
            pg.locator('#rp-list [data-pick]').last.click()
            check('station picked', pg.locator('#rp-chosen').is_visible())
            pg.select_option('#rp-fuel', 'Diesel')
            pg.fill('#rp-price', '83.10')
            pg.fill('#rp-nick', 'Test')
            pg.screenshot(path='%s/report-form.png' % OUT)
            pg.click('#rp-go')
            pg.wait_for_selector('.toast', timeout=15000)
            t = pg.locator('.toast').first.inner_text()
            check('report sent from the page', t.startswith('Salamat'), t)
            pg.wait_for_timeout(1500)
            pg.screenshot(path='%s/after-report.png' % OUT, full_page=True)
            # empty submit shows a plain error
            pg.click('#btn-report'); pg.wait_for_selector('#dlg-report[open]')
            pg.click('#rp-go')
            check('missing station explained', 'Piliin' in pg.locator('#rp-err').inner_text())
            pg.keyboard.press('Escape')
            # add-a-station dialog opens
            pg.click('#btn-add')
            check('add-station dialog opens', pg.locator('#dlg-add[open]').count() == 1)
            pg.keyboard.press('Escape')
        ctx.close()

    ctx = br.new_context(viewport={'width': 390, 'height': 844})
    local_only(ctx)
    pg = ctx.new_page(); watch(pg, 'pages')
    r = pg.goto(SITE + '/', wait_until='networkidle')
    check('Dunong Presyo home loads', r.status == 200 and 'Dunong Presyo' in pg.title(), pg.title())
    check('home links to Krudo', pg.locator('a#app-krudo[href="/krudo/"]').count() == 1)
    check('home lists the guides', pg.locator('main a[href^="/guides/"]').count() >= 8)
    pg.screenshot(path='%s/home.png' % OUT, full_page=True)
    pg.click('#app-krudo'); pg.wait_for_load_state('networkidle')
    check('Krudo opens from the home page', pg.url.rstrip('/').endswith('/krudo'), pg.url)
    pg.goto(SITE + '/?r=testcode123', wait_until='networkidle')
    check('old reporter link forwards to Krudo', '/krudo/' in pg.url and pg.evaluate("localStorage.getItem('presyo.code')") == 'testcode123', pg.url)
    pg.evaluate("localStorage.removeItem('presyo.code')")
    pg.goto(SITE + '/guides/', wait_until='networkidle')
    links = pg.eval_on_selector_all('main a[href*="/guides/"]', 'as => [...new Set(as.map(a => a.getAttribute("href")))]')
    check('guides index lists 8 guides', len([l for l in links if l.rstrip('/') not in ('/guides', '')]) >= 8, links)
    pg.screenshot(path='%s/guides-index.png' % OUT, full_page=True)
    for href in links:
        if href.rstrip('/').endswith('/guides'): continue
        r = pg.goto(SITE + href if href.startswith('/') else href, wait_until='networkidle')
        slug = href.rstrip('/').split('/')[-1]
        check('guide %s loads' % slug, r.status == 200 and pg.locator('h1').count() == 1, r.status)
        check('guide %s cites sources' % slug, pg.locator('text=Pinagkunan').count() >= 1)
        if 'lingguhang' in slug:
            check('trend chart drawn', pg.locator('svg').count() >= 1 and '<!--TREND-->' not in pg.content())
        pg.screenshot(path='%s/guide-%s.png' % (OUT, slug), full_page=True)
    r = pg.goto(SITE + '/pangako/', wait_until='networkidle')
    check('promise page loads', r.status == 200)
    pg.screenshot(path='%s/pangako.png' % OUT, full_page=True)
    r = pg.goto(SITE + '/404.html', wait_until='networkidle')
    check('404 page loads', r.status == 200)

    pg.goto(SITE + '/mod/', wait_until='networkidle')
    pg.fill('#key', 'modkey-test-123'); pg.click('#login button')
    pg.wait_for_selector('#app:not([hidden])', timeout=15000)
    check('moderator page opens with the key', pg.locator('#summary').inner_text().strip() != '')
    pg.screenshot(path='%s/mod.png' % OUT, full_page=True)
    ctx.close()
    br.close()

for e in errors: print('PAGE ERROR', e)
check('no page errors', not errors, errors)
print('all passed' if not fails else '%d failed: %s' % (len(fails), ', '.join(fails)))
sys.exit(1 if fails else 0)
