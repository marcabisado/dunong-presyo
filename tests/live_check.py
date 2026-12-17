"""Opens the live Krudo page and checks that a station with a driver report shows a colored pin.

Used by the deploy workflow right after its test report goes in (before the report is deleted).
Usage: python3 tests/live_check.py STATION_ID PRICE OUT_DIR
"""
import sys
from playwright.sync_api import sync_playwright

station, price, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
url = 'https://presyo.dunong.org/krudo/'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 412, 'height': 900}, device_scale_factor=2)
    pg.goto(url, wait_until='networkidle')
    pg.wait_for_selector('#kmap:not([hidden]) .kpin', timeout=30000)
    pg.wait_for_timeout(1500)
    colored = pg.locator('#kmap .kpin:not(.k-none)').count()
    gray = pg.locator('#kmap .kpin.k-none').count()
    text = pg.locator('body').inner_text()
    shown = ('%.2f' % price) in text
    pg.screenshot(path=out + '/krudo-live.png', full_page=False)
    pg.locator('#kmap').screenshot(path=out + '/krudo-map.png')
    b.close()
print('colored pins:', colored, 'gray pins:', gray, 'test price on page:', shown)
if colored < 1 or not shown:
    sys.exit('The test report did not show on the live page.')
