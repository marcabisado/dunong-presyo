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

def config(api=API, esri=''):
    return ("window.PRESYO={api:%s,site:%s,turnstile:'',reportCities:['paranaque'],esriKey:%s,email:'dunong.org@gmail.com'};"
            % (json.dumps(api), json.dumps(SITE), json.dumps(esri)))


CONFIG = config()


def check(name, cond, detail=''):
    print(('ok   ' if cond else 'FAIL ') + name + ('' if cond else '  ' + str(detail)[:300]))
    if not cond: fails.append(name)


def local_only(ctx, cfg=None, seen=None):
    """Answer requests to other hosts (analytics beacon, fonts, map tiles) with an empty reply, so the test needs no internet."""
    def other(r):
        if seen is not None: seen.append(r.request.url)
        r.fulfill(status=204, body='')
    ctx.route(lambda u: not u.startswith(('http://127.0.0.1', 'http://localhost', 'data:', 'blob:')), other)
    ctx.route('**/assets/config.js*', lambda r: r.fulfill(status=200, content_type='application/javascript', body=cfg or CONFIG))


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
        # station names: the brand on a yellow tag with dark letters, the branch (street) big under it
        tag = pg.locator('#board .sname .sbrand').first
        tag_bg = tag.evaluate('e => getComputedStyle(e).backgroundColor')
        br_size = pg.locator('#board .sname .sbranch').first.evaluate('e => parseFloat(getComputedStyle(e).fontSize)')
        check(name + ': station names show the brand on a yellow tag and a big branch name', tag_bg == 'rgb(255, 214, 48)' and br_size >= 19, (tag_bg, br_size))
        check(name + ': no-report stations use the same name style', pg.locator('#board2 .sname .sbrand').count() >= 1)
        check(name + ': estimate badge on older reports after the weekly change', pg.locator('#board .badge.est').count() >= 1 and 'Ngayong linggo' in pg.locator('#st-sum').inner_text(), pg.locator('#st-sum').inner_text())
        nr = pg.locator('#board2 li').first.text_content() if pg.locator('#board2 li').count() else ''
        check(name + ': stations with no report show a DOE-based estimate for this week', '≈' in nr and 'Tantiya: DOE' in nr, nr)
        check(name + ': report button shown', pg.locator('#btn-report').is_visible())
        check(name + ': guide links listed', pg.locator('a[href*="/guides/"]').count() >= 8)
        # the station map: a pin per station, OpenStreetMap credit, no Satellite button without a key
        pg.wait_for_selector('#kmap:not([hidden]) .kpin', timeout=15000)
        pins = pg.locator('#kmap .leaflet-marker-icon').count()
        check(name + ': map shows a pin per station', pins >= 50, pins)
        check(name + ': map credits OpenStreetMap', 'OpenStreetMap' in pg.locator('#kmap .leaflet-control-attribution').inner_text())
        check(name + ': no Satellite button without a key', pg.locator('#kmap [data-layer="sat"]').count() == 0)
        est_pins = pg.locator('#kmap .kpin.k-none b', has_text='≈').count()
        check(name + ': pins without a report show an estimated price', est_pins >= 10, est_pins)
        toned = pg.locator('#kmap .kpin.t-lo, #kmap .kpin.t-mid, #kmap .kpin.t-hi').count()
        check(name + ': pins are colored below, near or above the average', toned >= 2, toned)
        check(name + ': map says what the colors compare with', 'Kulay ng pin' in pg.locator('#kmap-avg').inner_text() and '₱' in pg.locator('#kmap-avg').inner_text(), pg.locator('#kmap-avg').inner_text())
        check(name + ': map legend explains the colors', 'average' in pg.locator('#kmap').inner_text(), pg.locator('#kmap').inner_text()[-400:])
        pg.screenshot(path='%s/krudo-%s.png' % (OUT, name), full_page=True)
        pg.locator('#kmap').screenshot(path='%s/map-%s.png' % (OUT, name))
        # "Sa mapa" on a reported station zooms in and opens its pin
        pg.locator('#board [data-map]').first.click()
        # phones get a short card along the bottom of the map; wider screens a pop-up over the pin
        card = '#kmap .kmap-sheet .kpop' if name == 'phone' else '#kmap .leaflet-popup .kpop'
        pg.wait_for_selector(card, timeout=8000)
        pop = pg.locator(card).inner_text()
        check(name + ': pin shows the station and its price', '₱' in pop and 'Daan papunta' in pop, pop)
        check(name + ': pin says how its price compares with the average', 'average' in pop, pop)
        check(name + ': pin shows the brand tag and the branch', pg.locator(card + ' .sbrand').count() == 1 and pg.locator(card + ' .sbranch').count() == 1, pop)
        check(name + ': the price card has the right form for the screen', pg.locator('#kmap .leaflet-popup').count() == (0 if name == 'phone' else 1) and pg.locator('#kmap .kmap-sheet:not([hidden])').count() == (1 if name == 'phone' else 0))
        check(name + ': zoomed-in pins show prices', pg.locator('#kmap .kmap-map.lo').count() == 0)
        pg.wait_for_timeout(600)
        pg.locator('#kmap').screenshot(path='%s/map-pin-%s.png' % (OUT, name))
        pg.locator(card + ' [data-rep]').click()
        check(name + ': I-report from the map opens the form', pg.locator('#dlg-report[open]').count() == 1 and pg.locator('#rp-chosen').is_visible())
        pg.keyboard.press('Escape')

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
            pg.locator('#rp-chosen').screenshot(path='%s/report-chosen.png' % OUT)
            check('chosen station shows the brand tag and the branch', pg.locator('#rp-chosen .sbrand').inner_text().strip().lower() == 'shell' and pg.locator('#rp-chosen .sbranch').count() == 1, pg.locator('#rp-chosen').inner_text())
            rows = pg.locator('#rp-rows').inner_text()
            check('report form has a box for each fuel the station sells, by brand name', pg.locator('#rp-rows [data-g]').count() == 5 and 'V-Power Diesel' in rows and 'FuelSave Gasoline' in rows, rows)
            check('fuels the brand does not list are under "Iba pang gas"', pg.locator('#rp-more').is_visible() and pg.locator('#rp-rows2 [data-g]').count() == 2)
            pg.fill('#rp-rows [data-g="Diesel"]', '83.10')
            pg.fill('#rp-rows [data-g="RON 95"]', '7')
            pg.click('#rp-go')
            check('a wrong price is named before sending', 'V-Power Gasoline' in pg.locator('#rp-err').inner_text() and pg.locator('.rp-row.bad').count() == 1, pg.locator('#rp-err').inner_text())
            pg.fill('#rp-rows [data-g="RON 95"]', '')
            pg.fill('#rp-rows [data-g="Diesel Plus"]', '88.90')
            pg.fill('#rp-nick', 'Test')
            pg.screenshot(path='%s/report-form.png' % OUT)
            pg.click('#rp-go')
            pg.wait_for_selector('.toast', timeout=15000)
            t = pg.locator('.toast').first.inner_text()
            check('one report sends two fuels from the page', t.startswith('Salamat') and '2 presyo' in t, t)
            pg.wait_for_timeout(1500)
            pg.screenshot(path='%s/after-report.png' % OUT, full_page=True)
            # the station list in dark mode (the yellow tag keeps its dark letters)
            pg.emulate_media(color_scheme='dark'); pg.wait_for_timeout(200)
            pg.locator('#board').screenshot(path='%s/stations-dark.png' % OUT)
            pg.emulate_media(color_scheme='light'); pg.wait_for_timeout(200)
            pg.locator('#board').screenshot(path='%s/stations-light.png' % OUT)
            # brand fuel names, the leaderboard and the price board pictures
            check('fuel names line names the brands', 'Diesel Max (Petron)' in pg.locator('#fuel-names').inner_text(), pg.locator('#fuel-names').inner_text())
            pg.wait_for_selector('#leader:not([hidden]) #lb li', timeout=10000)
            lb = pg.locator('#lb').inner_text()
            check('leaderboard ranks fresh prices with brand fuel names', pg.locator('#lb li').count() >= 1 and ('Diesel Max' in lb or 'FuelSave Diesel' in lb), lb)
            check('leaderboard offers barangays', pg.locator('#lb-area option').count() >= 5, pg.locator('#lb-area option').count())
            check('cheapest per barangay table filled', pg.locator('#lb-tbl tbody tr').count() >= 1)
            pg.locator('#leader').screenshot(path='%s/leaderboard.png' % OUT)
            area = pg.locator('#lb-area option').nth(1).get_attribute('value')
            pg.select_option('#lb-area', area); pg.wait_for_timeout(200)
            check('leaderboard follows the barangay', area in pg.locator('#h-lb-place').inner_text())
            pg.select_option('#lb-area', '')

            def save_img(name):
                pg.wait_for_function("document.getElementById('pb-img').src.startsWith('data:image/png')", timeout=10000)
                size = pg.evaluate("[document.getElementById('pb-img').naturalWidth, document.getElementById('pb-img').naturalHeight]")
                data = pg.evaluate("document.getElementById('pb-img').src.split(',')[1]")
                import base64
                open('%s/%s' % (OUT, name), 'wb').write(base64.b64decode(data))
                return size
            pg.locator('#lb [data-pb]').first.click()
            pg.wait_for_selector('#dlg-board[open]')
            size = save_img('price-board.png')
            check('price board picture is 1080 x 1350', size == [1080, 1350], size)
            with pg.expect_download() as dl:
                pg.click('#pb-dl')
            check('price board downloads as a PNG', dl.value.suggested_filename.endswith('.png') and dl.value.suggested_filename.startswith('krudo-'), dl.value.suggested_filename)
            check('Facebook link carries the station link', 'facebook.com/sharer' in pg.get_attribute('#pb-fb', 'href') and '%3Fs%3D' in pg.get_attribute('#pb-fb', 'href'))
            pg.screenshot(path='%s/price-board-dialog.png' % OUT)
            pg.keyboard.press('Escape')
            pg.click('#lb-share'); pg.wait_for_selector('#dlg-board[open]')
            check('leaderboard picture made', save_img('leaderboard-picture.png') == [1080, 1350])
            pg.keyboard.press('Escape')
            # a shared station link opens that station's board
            sid = pg.locator('#lb [data-pb]').first.get_attribute('data-pb')
            pg.goto(SITE + '/krudo/?s=' + sid, wait_until='networkidle')
            pg.wait_for_selector('#dlg-board[open]', timeout=15000)
            check('shared station link opens its price board', pg.locator('#dlg-board[open]').count() == 1)
            pg.keyboard.press('Escape')
            # a board for a station with no report yet still draws, from the map
            none = pg.locator('#board2 [data-pb]').first
            if none.count():
                none.click(); pg.wait_for_selector('#dlg-board[open]')
                save_img('price-board-empty.png'); pg.keyboard.press('Escape')
            # empty submit shows a plain error
            pg.click('#btn-report'); pg.wait_for_selector('#dlg-report[open]')
            pg.click('#rp-go')
            check('missing station explained', 'Piliin' in pg.locator('#rp-err').inner_text())
            pg.fill('#rp-q', 'Petron'); pg.wait_for_selector('#rp-list [data-pick]')
            pg.locator('#rp-list [data-pick]').first.click()
            pg.click('#rp-go')
            check('a report with no price explained', 'kahit isang presyo' in pg.locator('#rp-err').inner_text(), pg.locator('#rp-err').inner_text())
            pg.keyboard.press('Escape')
            # add-a-station dialog opens
            pg.click('#btn-add')
            check('add-station dialog opens', pg.locator('#dlg-add[open]').count() == 1)
            pg.keyboard.press('Escape')
        ctx.close()

    # the station price card on phones: a short card along the bottom of the map, never covering most of it,
    # with the tapped station still in sight above it; checked at common phone widths, light and dark, Tagalog and English
    PHONE_JS = """() => {
      const map = document.querySelector('#kmap .kmap-map').getBoundingClientRect();
      const sh = document.querySelector('#kmap .kmap-sheet');
      const box = sh.getBoundingClientRect(), inner = sh.querySelector('.kmap-sheet-in');
      const acts = sh.querySelector('.kpop-acts');
      return {mapH: map.height, mapTop: map.top, mapL: map.left, mapR: map.right, sheetH: box.height, sheetTop: box.top,
              scrolls: inner.scrollHeight > inner.clientHeight + 1, actsFit: !acts || acts.scrollWidth <= acts.clientWidth + 1 && [...acts.children].every(b => b.scrollWidth <= b.clientWidth + 1 && b.getBoundingClientRect().right <= box.right + 1),
              wide: document.documentElement.scrollWidth > window.innerWidth + 1};
    }"""
    for w, h in ((360, 740), (390, 844), (414, 896)):
        for scheme in ('light', 'dark'):
            for lang in ('tl', 'en'):
                tag = '%d-%s-%s' % (w, scheme, lang)
                ctx = br.new_context(viewport={'width': w, 'height': h}, locale='fil-PH', timezone_id='Asia/Manila', color_scheme=scheme, has_touch=True, is_mobile=True)
                local_only(ctx)
                ctx.add_init_script("try{localStorage.setItem('presyo.lang','%s')}catch(e){}" % lang)
                pg = ctx.new_page(); watch(pg, 'phone-card-' + tag)
                pg.goto(SITE + '/krudo/', wait_until='networkidle')
                pg.wait_for_selector('#kmap:not([hidden]) .kpin', timeout=15000)
                pg.locator('#kmap').scroll_into_view_if_needed(); pg.wait_for_timeout(400)
                # tap the pin lowest on the map: the one most likely to end up under the card
                pins = pg.locator('#kmap .leaflet-marker-icon')
                mb = pg.locator('#kmap .kmap-map').bounding_box()
                best, by = None, -1
                for i in range(pins.count()):
                    b = pins.nth(i).locator('.kpin').bounding_box()
                    if b and b['y'] > mb['y'] + 60 and b['y'] + b['height'] < mb['y'] + mb['height'] - 30 and mb['x'] + 30 < b['x'] + b['width'] / 2 < mb['x'] + mb['width'] - 30 and b['y'] > by:
                        best, by = i, b['y']
                if best is None:
                    check(tag + ': a pin to tap on the map', False); ctx.close(); continue
                pin = pins.nth(best).locator('.kpin')
                pin.tap(); pg.wait_for_selector('#kmap .kmap-sheet:not([hidden]) .kpop', timeout=8000); pg.wait_for_timeout(700)
                m = pg.evaluate(PHONE_JS)
                pb = pin.bounding_box()
                check(tag + ': price card opens as a short card, not a pop-up', pg.locator('#kmap .leaflet-popup').count() == 0)
                check(tag + ': card covers at most half the map', m['sheetH'] <= m['mapH'] * 0.5 + 1, m)
                check(tag + ': tapped station stays in sight above the card', pb and pb['y'] >= m['mapTop'] - 1 and pb['y'] + pb['height'] <= m['sheetTop'] + 1 and m['mapL'] <= pb['x'] and pb['x'] + pb['width'] <= m['mapR'], (pb, m))
                check(tag + ': tapped station is marked on the map', pg.locator('#kmap .leaflet-marker-icon.ksel').count() == 1)
                check(tag + ': card buttons fit inside the card', m['actsFit'], m)
                check(tag + ': page does not scroll sideways', not m['wide'], m)
                txt = pg.locator('#kmap .kmap-sheet .kpop').inner_text()
                check(tag + ': card is in the chosen language', ('Directions' in txt) if lang == 'en' else ('Daan papunta' in txt), txt[:200])
                if m['scrolls']:
                    pg.locator('#kmap .kmap-sheet-in').evaluate('e => e.scrollTop = e.scrollHeight')
                    check(tag + ': long card scrolls inside to its buttons', pg.locator('#kmap .kmap-sheet [data-pb]').is_visible())
                    pg.locator('#kmap .kmap-sheet-in').evaluate('e => e.scrollTop = 0')
                pg.locator('#kmap').screenshot(path='%s/phone-card-%s.png' % (OUT, tag))
                if w == 390 and scheme == 'light' and lang == 'tl':
                    pg.screenshot(path='%s/phone-card-page-%s.png' % (OUT, tag))
                # × closes it; a tap on the map closes it too
                pg.locator('#kmap .kmap-sheet-x').tap(); pg.wait_for_timeout(200)
                check(tag + ': × closes the card', pg.locator('#kmap .kmap-sheet:not([hidden])').count() == 0 and pg.locator('#kmap .ksel').count() == 0)
                pin.tap(); pg.wait_for_selector('#kmap .kmap-sheet:not([hidden])', timeout=5000)
                # an empty spot on the map (no pin, no button) above the card
                spot = pg.evaluate("""() => {
                  const r = document.querySelector('#kmap .kmap-map').getBoundingClientRect(), top = document.querySelector('#kmap .kmap-sheet').getBoundingClientRect().top;
                  for (let y = r.top + 60; y < top - 10; y += 12) for (let x = r.left + 60; x < r.right - 20; x += 12) {
                    const e = document.elementFromPoint(x, y);
                    if (e && e.closest('#kmap .leaflet-container') && !e.closest('.leaflet-marker-icon, .leaflet-control, .leaflet-interactive')) return [x, y];
                  }
                  return null; }""")
                if spot: pg.mouse.click(spot[0], spot[1]); pg.wait_for_timeout(300)
                check(tag + ': a tap on the map closes the card', pg.locator('#kmap .kmap-sheet:not([hidden])').count() == 0)
                ctx.close()

    # with an Esri key the Satellite button shows and switches the map to imagery tiles
    seen = []
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='fil-PH', timezone_id='Asia/Manila')
    local_only(ctx, config(esri='test-key'), seen)
    pg = ctx.new_page(); watch(pg, 'satellite')
    pg.goto(SITE + '/krudo/', wait_until='networkidle')
    pg.wait_for_selector('#kmap:not([hidden]) [data-layer="sat"]', timeout=15000)
    pg.click('#kmap [data-layer="sat"]'); pg.wait_for_timeout(800)
    check('Satellite switches to imagery', pg.locator('#kmap.sat').count() == 1 and any('static-map-tiles-api.arcgis.com' in u and '/arcgis/imagery/' in u and 'token=test-key' in u for u in seen))
    check('Satellite credits Esri', 'Esri' in pg.locator('#kmap .leaflet-control-attribution').inner_text())
    pg.click('#kmap [data-layer="street"]'); pg.wait_for_timeout(300)
    check('Mapa switches back to the street map', pg.locator('#kmap.sat').count() == 0)
    ctx.close()

    # English and Tagalog switch: Tagalog by default, English on a tap, kept on this browser, back to Tagalog on a tap
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='fil-PH', timezone_id='Asia/Manila')
    local_only(ctx)
    pg = ctx.new_page(); watch(pg, 'language')
    pg.goto(SITE + '/krudo/', wait_until='networkidle')
    pg.wait_for_selector('#board li', timeout=15000)
    check('Tagalog is the default', pg.locator('h1').inner_text().startswith('Saan') and pg.evaluate('document.documentElement.lang') == 'fil' and pg.get_attribute('.lgb[data-l="tl"]', 'aria-pressed') == 'true')
    pg.click('.lgb[data-l="en"]'); pg.wait_for_timeout(400)
    check('English switches the page text', pg.locator('h1').inner_text() == 'Where is gas cheapest today?' and pg.locator('#btn-report').inner_text() == 'Report a price', pg.locator('h1').inner_text())
    check('English switches the title and page language', pg.title().startswith('Krudo: Gas Prices') and pg.evaluate('document.documentElement.lang') == 'en', pg.title())
    check('English switches the fuel buttons', 'Gasoline 95' in pg.locator('#fuels').inner_text(), pg.locator('#fuels').inner_text())
    check('English switches the map buttons', 'Where am I' in pg.locator('#kmap').inner_text(), pg.locator('#kmap').inner_text()[:200])
    check('English switches the DOE heading', pg.locator('#h-doe').inner_text().startswith('DOE price range in'), pg.locator('#h-doe').inner_text())
    check('English notes the guides are in Tagalog', pg.locator('text=The guides are in Tagalog for now.').first.is_visible())
    pg.click('#btn-report'); pg.wait_for_selector('#dlg-report[open]')
    check('English report form', pg.locator('#rp-h').inner_text() == 'Report a price' and pg.locator('#rp-rows [data-g]').first.get_attribute('placeholder') == 'e.g. 68.60' and 'Price per liter' in pg.locator('#dlg-report').inner_text())
    pg.keyboard.press('Escape')
    pg.screenshot(path='%s/krudo-english.png' % OUT, full_page=True)
    pg.reload(wait_until='networkidle'); pg.wait_for_selector('#board li', timeout=15000)
    check('English is kept after a reload', pg.locator('h1').inner_text() == 'Where is gas cheapest today?' and pg.evaluate("localStorage.getItem('presyo.lang')") == 'en')
    pg.goto(SITE + '/', wait_until='networkidle')
    check('home page follows the choice', pg.locator('h1').inner_text() == 'Know the price before you buy', pg.locator('h1').inner_text())
    pg.goto(SITE + '/pangako/', wait_until='networkidle')
    check('promise page follows the choice', pg.locator('h1').inner_text() == 'Our promise', pg.locator('h1').inner_text())
    pg.click('.lgb[data-l="tl"]'); pg.wait_for_timeout(300)
    check('Tagalog switches back', pg.locator('h1').inner_text() == 'Ang pangako namin' and pg.evaluate("localStorage.getItem('presyo.lang')") == 'tl')
    ctx.close()

    # when the report server can't be reached, the map still shows the stations with DOE ranges
    ctx = br.new_context(viewport={'width': 390, 'height': 844}, locale='fil-PH', timezone_id='Asia/Manila')
    local_only(ctx, config(api='http://127.0.0.1:9'))
    pg = ctx.new_page()
    pg.goto(SITE + '/krudo/', wait_until='networkidle')
    pg.wait_for_selector('#kmap:not([hidden]) .kpin', timeout=15000)
    check('map works without the report server', pg.locator('#kmap .leaflet-marker-icon').count() >= 50)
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
    # fuel grades guide: Tagalog and English pages, linked both ways
    tlg, eng = '/guides/ron-91-95-97-alin-ang-para-sa-sasakyan-mo/', '/en/guides/ron-91-95-97-which-gasoline-is-right-for-you/'
    pg.goto(SITE + tlg, wait_until='networkidle')
    check('fuel grades guide has the brand table', pg.locator('td:has-text("V-Power Racing")').count() == 1 and pg.locator('td:has-text("Extreme 97")').count() == 1)
    check('fuel grades guide links its English page', pg.locator('link[rel=alternate][hreflang=en][href$="%s"]' % eng).count() == 1 and pg.locator('.lsw a[data-l=en]').count() == 1)
    r = pg.goto(SITE + eng, wait_until='networkidle')
    check('English fuel grades guide loads', r.status == 200 and pg.locator('html[lang=en]').count() == 1 and 'difference' in pg.locator('h1').inner_text(), pg.locator('h1').inner_text())
    check('English fuel grades guide cites sources', pg.locator('h2:has-text("Sources")').count() == 1 and pg.locator('ul.srcs li').count() >= 10)
    check('English fuel grades guide links back to Tagalog', pg.locator('link[rel=alternate][hreflang=fil][href$="%s"]' % tlg).count() == 1)
    pg.screenshot(path='%s/guide-en-fuel-grades.png' % OUT, full_page=True)
    pg.click('.lsw a[data-l=tl]'); pg.wait_for_load_state('networkidle')
    check('language switch opens the Tagalog guide', pg.url.endswith(tlg) and pg.evaluate("localStorage.getItem('presyo.lang')") == 'tl', pg.url)
    pg.evaluate("localStorage.setItem('presyo.lang','en')")
    pg.goto(SITE + tlg, wait_until='networkidle')
    check('saved English choice opens the English guide', pg.url.endswith(eng), pg.url)
    pg.evaluate("localStorage.removeItem('presyo.lang')")
    pg.goto(SITE + '/en/guides/', wait_until='networkidle')
    check('English guides index links the English fuel grades guide', pg.locator('main a[href="%s"]' % eng).count() == 1)
    for w in (390, 1280):
        pg.set_viewport_size({'width': w, 'height': 900 if w > 500 else 844})
        for lang, u in (('tl', tlg), ('en', eng)):
            pg.evaluate("localStorage.setItem('presyo.lang', %r)" % lang)
            pg.goto(SITE + u, wait_until='networkidle')
            sw = pg.evaluate('document.documentElement.scrollWidth')
            check('fuel grades guide %s fits %d px (no sideways scroll)' % (lang, w), sw <= w, sw)
            pg.screenshot(path='%s/fuel-grades-%s-%d.png' % (OUT, lang, w), full_page=True)
    pg.evaluate("localStorage.removeItem('presyo.lang')")
    pg.set_viewport_size({'width': 390, 'height': 844})
    r = pg.goto(SITE + '/pangako/', wait_until='networkidle')
    check('promise page loads', r.status == 200)
    pg.screenshot(path='%s/pangako.png' % OUT, full_page=True)
    r = pg.goto(SITE + '/404.html', wait_until='networkidle')
    check('404 page loads', r.status == 200)

    pg.goto(SITE + '/mod/', wait_until='networkidle')
    pg.fill('#key', 'modkey-test-123'); pg.click('#login button')
    pg.wait_for_selector('#app:not([hidden])', timeout=15000)
    check('moderator page opens with the key', pg.locator('#summary').inner_text().strip() != '')
    check('moderator page lists the weekly change', 'Diesel −₱4.00' in pg.locator('#adjlist').inner_text() and pg.locator('#adj-week').input_value() != '', pg.locator('#adjlist').inner_text())
    pg.screenshot(path='%s/mod.png' % OUT, full_page=True)
    ctx.close()
    br.close()

for e in errors: print('PAGE ERROR', e)
check('no page errors', not errors, errors)
print('all passed' if not fails else '%d failed: %s' % (len(fails), ', '.join(fails)))
sys.exit(1 if fails else 0)
