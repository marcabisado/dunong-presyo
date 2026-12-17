import json, sys
from playwright.sync_api import sync_playwright
URL = 'https://presyo.dunong.org/krudo/'
with sync_playwright() as pw:
    br = pw.chromium.launch()
    for name, vp, city in (('desktop', {'width': 1366, 'height': 900}, None), ('phone', {'width': 390, 'height': 844}, None), ('desktop-makati', {'width': 1366, 'height': 900}, 'makati')):
        ctx = br.new_context(viewport=vp, locale='fil-PH', timezone_id='Asia/Manila')
        pg = ctx.new_page()
        log = []
        pg.on('console', lambda m: log.append('console %s: %s' % (m.type, m.text)))
        pg.on('pageerror', lambda e: log.append('pageerror: %s' % e))
        pg.on('requestfailed', lambda r: log.append('failed: %s %s' % (r.url, r.failure)))
        def resp(r):
            u = r.url
            if any(k in u for k in ('/assets/', '/data/', 'presyo-api', '/krudo/')) or r.status >= 400:
                h = r.headers
                log.append('resp %s %s cache=%s age=%s cf=%s' % (r.status, u, h.get('cache-control'), h.get('age'), h.get('cf-cache-status')))
        pg.on('response', resp)
        if city:
            pg.goto(URL, wait_until='domcontentloaded'); pg.evaluate("localStorage.setItem('presyo.city', %s)" % json.dumps(city))
        pg.goto(URL, wait_until='networkidle', timeout=60000)
        pg.wait_for_timeout(8000)
        info = pg.evaluate("""() => ({
          kmap: !!document.getElementById('kmap'), hidden: document.getElementById('kmap') ? document.getElementById('kmap').hidden : null,
          pins: document.querySelectorAll('#kmap .leaflet-marker-icon').length, tiles: document.querySelectorAll('#kmap img.leaflet-tile-loaded').length,
          L: typeof window.L, KM: typeof window.KrudoMap, city: document.getElementById('city').value, sum: document.getElementById('st-sum').textContent,
          scripts: [...document.scripts].map(s => s.src).filter(Boolean), h: document.querySelector('#kmap .kmap-map') ? document.querySelector('#kmap .kmap-map').getBoundingClientRect().height : null })""")
        print('=====', name); print(json.dumps(info, ensure_ascii=False, indent=1))
        for l in log: print('  ', l[:300])
        pg.screenshot(path='shot-%s.png' % name, full_page=False)
        if not info['hidden'] and info['kmap']:
            pg.locator('#kmap').screenshot(path='map-%s.png' % name)
        ctx.close()
    br.close()
