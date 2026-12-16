#!/usr/bin/env python3
"""Dunong Presyo: read the DOE's weekly NCR pump price PDF and save it as data for the site.

Run by .github/workflows/doe.yml (Monday to Thursday, 9 AM Manila) and by hand:
    python3 tools/doe_fetch.py                 # look for a new week on the DOE listing page
    python3 tools/doe_fetch.py --pdf FILE.pdf  # parse a PDF you downloaded yourself (--url to record its address)
    python3 tools/doe_fetch.py --force         # parse the newest file again even if it is already saved

What it writes (only when every check passes; otherwise it exits with an error and changes nothing):
    data/doe/<week-start>.json   that week's prices
    data/doe/latest.json         a copy of the newest week
    data/doe/weeks.json          the list of saved weeks, newest first
    data/doe/trend.json          NCR common price and range per product per week (for the trend guide)

The DOE changes file names and hosts from week to week, so the newest link is always taken from the
listing page, never guessed. The page may build its links with JavaScript; if a plain fetch finds no PDF
links, Playwright (headless Chrome) is used when it is installed.

Source: Department of Energy, Oil Industry Management Bureau. DOE site content is public domain unless
otherwise stated; every page that shows this data credits the DOE and links the week's PDF.
Made by Dunong (https://dunong.org).
"""
import argparse, datetime as dt, io, json, os, re, sys, unicodedata, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'doe')
LISTING = 'https://doe.gov.ph/data-and-prices/liquid-fuels/retail-pump-prices/ncr-pump-prices'
UA = 'Mozilla/5.0 (compatible; DunongPresyoBot/1.0; +https://presyo.dunong.org/)'

CITIES = [  # (key, display name, spellings that may appear in the PDF)
    ('makati', 'Makati', ['makati']),
    ('paranaque', 'Parañaque', ['paranaque', 'paranaque city']),
    ('caloocan', 'Caloocan', ['caloocan']),
    ('quezon-city', 'Quezon City', ['quezon city', 'quezon']),
    ('taguig', 'Taguig', ['taguig']),
    ('manila', 'Manila', ['manila', 'city of manila']),
    ('pasig', 'Pasig', ['pasig']),
    ('marikina', 'Marikina', ['marikina']),
    ('valenzuela', 'Valenzuela', ['valenzuela']),
    ('navotas', 'Navotas', ['navotas']),
    ('pasay', 'Pasay', ['pasay']),
    ('muntinlupa', 'Muntinlupa', ['muntinlupa']),
    ('mandaluyong', 'Mandaluyong', ['mandaluyong']),
    ('san-juan', 'San Juan', ['san juan']),
    ('las-pinas', 'Las Piñas', ['las pinas']),
    ('malabon', 'Malabon', ['malabon']),
    ('pateros', 'Pateros', ['pateros']),
]
REQUIRED_CITY = 'paranaque'   # the launch city must always be in the file
MIN_CITIES = 8

PRODUCTS = ['RON 100', 'RON 97', 'RON 95', 'RON 91', 'Diesel', 'Diesel Plus', 'Kerosene']
BRANDS = ['Petron', 'Shell', 'Caltex', 'Phoenix', 'Unioil', 'Seaoil', 'PTT', 'Total', 'Flying V', 'Independent']
LOW, HIGH = 30.0, 160.0          # any price outside this is a parse error, not a price
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'])}
MONTHS.update({m[:3]: v for m, v in list(MONTHS.items())}); MONTHS['sept'] = 9


def norm(s):
    s = unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'[^a-z0-9.#/ +-]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def city_of(text):
    t = norm(text).replace(' city', '').replace('city of ', '').strip(' .:-')
    if not t:
        return None
    for key, _, names in CITIES:
        for n in names:
            n2 = n.replace(' city', '')
            if t == n2 or t == n:
                return key
    return None


def city_in(text):
    """A city named anywhere in a short heading line."""
    t = ' ' + norm(text) + ' '
    if len(t) > 60:
        return None
    for key, _, names in CITIES:
        for n in names:
            if ' ' + n + ' ' in t:
                return key
    return None


def product_of(text):
    t = norm(text).replace('-', ' ')
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        return None
    m = re.match(r'^(?:gasoline )?\(?ron ?(100|97|95|91)\)?$', t)
    if m:
        return 'RON ' + m.group(1)
    if re.match(r'^(premium )?diesel ?(plus|\+|premium)$', t) or t in ('diesel plus', 'diesel+', 'premium diesel'):
        return 'Diesel Plus'
    if t == 'diesel':
        return 'Diesel'
    if t in ('kerosene', 'kerosine'):
        return 'Kerosene'
    return None


def brand_of(text):
    t = norm(text).replace(' ', '')
    for b in BRANDS:
        if t == b.lower().replace(' ', ''):
            return b
    if t in ('totalenergies', 'total energies'):
        return 'Total'
    if t in ('independents', 'others', 'independentdealers'):
        return 'Independent'
    if t == 'flyingv' or t == 'flying-v':
        return 'Flying V'
    return None


NUM = r'(\d{2,3}(?:[.,]\d{1,2})?)'


def cell_range(text):
    """'77.30 - 77.90' -> [77.3, 77.9]; '77.30' -> [77.3, 77.3]; '-', '#N/A', '' -> None."""
    t = str(text or '').replace('\n', ' ').replace('–', '-').replace('—', '-').replace('₱', '').replace('P', '')
    nums = [float(x.replace(',', '.')) for x in re.findall(NUM, t)]
    if not nums:
        return None
    if len(nums) == 1:
        return [nums[0], nums[0]]
    if len(nums) == 2:
        return [nums[0], nums[1]]
    raise ValueError('too many numbers in a cell: %r' % text)


def cell_price(text):
    r = cell_range(text)
    if r is None:
        return None
    return r[0] if r[0] == r[1] else None


# ---------------------------------------------------------------- finding the newest file

def http_get(url, binary=False):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if binary else data.decode('utf-8', 'replace')


def week_from_name(name, today=None):
    """Start date of the week a file name or title talks about, e.g.
    'NCR LF Price Monitoring 8-14 December 2026' -> 2026-12-08,
    'December 29, 2026 - January 4, 2027' -> 2026-12-29, 'Dec 29 - Jan 4 2027' -> 2026-12-29."""
    t = norm(urllib.parse.unquote(name)).replace('/', ' ')
    t = re.sub(r'(\d)(st|nd|rd|th)\b', r'\1', t)
    years = [int(y) for y in re.findall(r'\b(20\d\d)\b', t)]
    toks = re.findall(r'[a-z]+|\d+', t)
    first_day = first_mon = None
    for i, tok in enumerate(toks):
        if tok in MONTHS:
            mon = MONTHS[tok]
            # "8-14 December" (days before the month) or "December 8-14" (days after)
            before = toks[i - 1] if i > 0 and toks[i - 1].isdigit() and int(toks[i - 1]) <= 31 else None
            before2 = toks[i - 2] if i > 1 and toks[i - 2].isdigit() and int(toks[i - 2]) <= 31 else None
            after = toks[i + 1] if i + 1 < len(toks) and toks[i + 1].isdigit() and int(toks[i + 1]) <= 31 else None
            day = before2 if (before and before2) else (before or after)
            if day:
                first_day, first_mon = int(day), mon
                break
    if not first_day:
        return None
    year = years[0] if years else (today or dt.date.today()).year
    # "Dec 29 - Jan 4 2027": the only year named belongs to the end; the start is a year earlier
    if len(years) == 1 and first_mon == 12 and re.search(r'\bjan', t) and t.index(str(years[0])) > t.find('jan'):
        year -= 1
    try:
        return dt.date(year, first_mon, first_day)
    except ValueError:
        return None


def pdf_links(html, base):
    out = []
    for m in re.finditer(r'href\s*=\s*["\']([^"\']+)["\']', html, re.I):
        href = m.group(1).replace('&amp;', '&')
        full = urllib.parse.urljoin(base, href)
        name = urllib.parse.unquote(full)
        if '.pdf' in name.lower() and 'ncr' in name.lower():
            if full not in out:
                out.append(full)
    return out


def links_with_browser(url):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(channel='chrome')
        except Exception:
            b = p.chromium.launch()
        pg = b.new_page(user_agent=UA)
        pg.goto(url, wait_until='networkidle', timeout=90000)
        hrefs = pg.eval_on_selector_all('a[href]', 'els => els.map(e => e.href)')
        b.close()
    return pdf_links(''.join('<a href="%s">' % h for h in hrefs), url)


def newest_link():
    html = http_get(LISTING)
    links = pdf_links(html, LISTING)
    if not links:
        print('No PDF links in the plain page; trying a headless browser.')
        links = links_with_browser(LISTING)
    if not links:
        raise SystemExit('ERROR: no NCR PDF links found on %s (the page may have moved).' % LISTING)
    dated = [(week_from_name(u.rsplit('/', 1)[-1]), i, u) for i, u in enumerate(links)]
    with_date = [d for d in dated if d[0]]
    if with_date:
        with_date.sort(key=lambda d: (d[0], -d[1]), reverse=True)
        return with_date[0][2], with_date[0][0]
    return links[0], None   # no date in any name: the page lists newest first


# ---------------------------------------------------------------- parsing the PDF

def parse_pdf(data):
    import pdfplumber
    cities, ncr, texts, state = {}, {}, [], {'city': None, 'cols': None}
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ''
            texts.append(text)
            parse_page(page, cities, ncr, state)
    full = '\n'.join(texts)
    return cities, ncr, full


def heading_city_above(page, top):
    """A city name printed as a heading just above a table (when the table has no AREA column)."""
    words = page.extract_words(keep_blank_chars=True, use_text_flow=True) or []
    lines = {}
    for w in words:
        if w['bottom'] <= top + 1:
            lines.setdefault(round(w['top']), []).append(w['text'])
    for y in sorted(lines, reverse=True):
        c = city_in(' '.join(lines[y]))
        if c:
            return c
        if top - y > 120:
            break
    return None


def parse_page(page, cities, ncr, state):
    tables = page.find_tables()
    for tb in tables:
        rows = tb.extract()
        if not rows:
            continue
        # a table that runs over a page break keeps the city (and columns) it had before the break
        cols = state['cols']  # column index -> ('brand', name) | ('common',) | ('range',) | ('area',) | ('product',)
        city = heading_city_above(page, tb.bbox[1]) or state['city']
        is_summary = state.get('summary', False)
        for raw in rows:
            cells = [(c or '').strip() for c in raw]
            joined = norm(' '.join(cells))
            # a header row (full brand header, or the NCR summary's PRODUCT | OVERALL RANGE | COMMON PRICE)
            if 'product' in joined or 'overall' in joined or 'common' in joined:
                full = map_header(cells)
                if full:
                    cols, is_summary = full, False
                    continue
                if 'overall' in joined and 'common' in joined and not any(product_of(c) for c in cells):
                    cols, is_summary = map_header(cells, summary=True), True
                    continue
            if cols is None:
                c = city_in(' '.join(cells)) if len([x for x in cells if x]) == 1 else None
                if c:
                    city = c
                continue
            nonempty = [c for c in cells if c]
            if len(nonempty) == 1 and city_in(nonempty[0]) and not product_of(nonempty[0]):
                city = city_in(nonempty[0]); continue
            if re.search(r'\b(ncr|summary|metro manila|overall)\b', joined) and len(nonempty) == 1:
                city = '_ncr'; continue
            prod = None
            for i, kind in cols.items():
                if kind[0] == 'area' and cells[i]:
                    c = city_of(cells[i]) or city_in(cells[i])
                    if c:
                        city = c
                    elif re.search(r'\b(ncr|metro manila|overall|summary)\b', norm(cells[i])):
                        city = '_ncr'
                if kind[0] == 'product':
                    prod = product_of(cells[i])
            if not prod:
                # the product may sit in the first cell when there is no PRODUCT header in the row
                prod = product_of(cells[0]) if cells else None
            if not prod:
                continue
            row = {'brands': {}, 'common': None, 'range': None}
            for i, kind in cols.items():
                if i >= len(cells):
                    continue
                if kind[0] == 'brand':
                    r = cell_range(cells[i])
                    if r:
                        row['brands'][kind[1]] = r
                elif kind[0] == 'common':
                    row['common'] = cell_price(cells[i])
                elif kind[0] == 'range':
                    row['range'] = cell_range(cells[i])
            if not row['brands'] and row['common'] is None and row['range'] is None:
                continue
            target = '_ncr' if (is_summary or city == '_ncr') else city
            if target == '_ncr':
                ncr[prod] = {'range': row['range'], 'common': row['common']}
            elif target:
                if prod in cities.get(target, {}):
                    raise ValueError('%s appears twice for %s (page %d): a city heading was probably missed' % (prod, target, page.page_number))
                cities.setdefault(target, {})[prod] = row
            else:
                raise ValueError('found prices for %s but no city name near them (page %d)' % (prod, page.page_number))
        state.update(city=city, cols=cols, summary=is_summary)


def map_header(cells, summary=False):
    cols = {}
    for i, c in enumerate(cells):
        t = norm(c)
        b = brand_of(c)
        if b:
            cols[i] = ('brand', b)
        elif 'common' in t:
            cols[i] = ('common',)
        elif 'range' in t or 'overall' in t:
            cols[i] = ('range',)
        elif t in ('area', 'city', 'city/municipality', 'municipality'):
            cols[i] = ('area',)
        elif 'product' in t:
            cols[i] = ('product',)
    brands = sum(1 for v in cols.values() if v[0] == 'brand')
    if summary:
        return cols if any(v[0] == 'range' for v in cols.values()) else None
    return cols if brands >= 3 else None


def monitoring_dates(text):
    """'Monitoring Date: December 8-11, 2026' style line, kept as written for the page."""
    m = re.search(r'monitor\w*\s*(?:period|date|dates)?\s*[:\-]?\s*([A-Za-z]+\.?\s*\d{1,2}\s*[-–]\s*(?:[A-Za-z]+\.?\s*)?\d{1,2},?\s*\d{4})', text, re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else None


# ---------------------------------------------------------------- checks and saving

def summarize_ncr(cities, ncr):
    """Fill the NCR summary from the city rows where the file's own summary is missing a product."""
    for p in PRODUCTS:
        if p in ncr and ncr[p].get('range'):
            continue
        lows = [b[0] for c in cities.values() if p in c for b in c[p]['brands'].values()]
        highs = [b[1] for c in cities.values() if p in c for b in c[p]['brands'].values()]
        commons = [c[p]['common'] for c in cities.values() if p in c and c[p]['common']]
        if lows:
            mode = max(set(commons), key=commons.count) if commons else None
            ncr[p] = {'range': [min(lows), max(highs)], 'common': mode, 'computed': True}
    return ncr


def check(cities, ncr):
    problems = []
    if len(cities) < MIN_CITIES:
        problems.append('only %d cities found (%s)' % (len(cities), ', '.join(sorted(cities))))
    if REQUIRED_CITY not in cities:
        problems.append('%s is missing' % REQUIRED_CITY)
    for ck, rows in cities.items():
        filled = [p for p, r in rows.items() if r['brands']]
        if len(filled) < 3:
            problems.append('%s has prices for only %d products' % (ck, len(filled)))
        for p, r in rows.items():
            vals = list(r['brands'].items()) + ([('common', [r['common']] * 2)] if r['common'] else []) + ([('range', r['range'])] if r['range'] else [])
            for name, (lo, hi) in vals:
                if lo > hi:
                    problems.append('%s %s %s: low %.2f above high %.2f' % (ck, p, name, lo, hi))
                if not (LOW <= lo <= HIGH and LOW <= hi <= HIGH):
                    problems.append('%s %s %s: %.2f-%.2f outside %d-%d' % (ck, p, name, lo, hi, LOW, HIGH))
    for p, r in ncr.items():
        if r.get('range') and r['range'][0] > r['range'][1]:
            problems.append('NCR %s: range low above high' % p)
    return problems


def label_for(week):
    end = week + dt.timedelta(days=6)
    m = lambda d: d.strftime('%b').replace('Sep', 'Set')
    if week.month == end.month:
        return '%s %d–%d, %d' % (m(week), week.day, end.day, end.year)
    return '%s %d – %s %d, %d' % (m(week), week.day, m(end), end.day, end.year)


def build_record(cities, ncr, week, url, text):
    order = {k: i for i, (k, _, _) in enumerate(CITIES)}
    names = {k: n for k, n, _ in CITIES}
    return {
        'week': week.isoformat(),
        'label': label_for(week),
        'checked': monitoring_dates(text),
        'source': url,
        'listing': LISTING,
        'fetched': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'products': PRODUCTS,
        'brands': BRANDS,
        'cities': {k: {'name': names[k], 'rows': {p: cities[k][p] for p in PRODUCTS if p in cities[k]}} for k in sorted(cities, key=lambda k: order[k])},
        'ncr': {p: ncr[p] for p in PRODUCTS if p in ncr},
        'credit': 'Department of Energy, Oil Industry Management Bureau (NCR LF Price Monitoring)',
    }


def save(rec, data_dir=DATA):
    os.makedirs(data_dir, exist_ok=True)
    js = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + '\n'
    open(os.path.join(data_dir, rec['week'] + '.json'), 'w', encoding='utf-8').write(js(rec))
    weeks_p = os.path.join(data_dir, 'weeks.json')
    weeks = json.load(open(weeks_p, encoding='utf-8')) if os.path.exists(weeks_p) else []
    weeks = [w for w in weeks if w['week'] != rec['week']] + [{'week': rec['week'], 'label': rec['label'], 'file': rec['week'] + '.json', 'source': rec['source']}]
    weeks.sort(key=lambda w: w['week'], reverse=True)
    open(weeks_p, 'w', encoding='utf-8').write(js(weeks))
    if weeks[0]['week'] == rec['week']:
        open(os.path.join(data_dir, 'latest.json'), 'w', encoding='utf-8').write(js(rec))
    # trend: NCR common price and range per product, oldest first
    trend = {'products': PRODUCTS, 'weeks': []}
    for w in reversed(weeks):
        r = json.load(open(os.path.join(data_dir, w['file']), encoding='utf-8'))
        trend['weeks'].append({'week': r['week'], 'label': r['label'], 'ncr': {p: {'common': v.get('common'), 'range': v.get('range')} for p, v in r['ncr'].items()}})
    open(os.path.join(data_dir, 'trend.json'), 'w', encoding='utf-8').write(js(trend))


def dump_debug(data, url, folder):
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, 'source.pdf'), 'wb').write(data)
    open(os.path.join(folder, 'source-url.txt'), 'w').write(url + '\n')
    try:
        import pdfplumber
        out, txt = [], []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for page in pdf.pages:
                txt.append('=== page %d\n%s' % (page.page_number, page.extract_text() or ''))
                for tb in page.find_tables():
                    out.append({'page': page.page_number, 'bbox': [round(x, 1) for x in tb.bbox], 'rows': tb.extract()})
        open(os.path.join(folder, 'text.txt'), 'w', encoding='utf-8').write('\n'.join(txt))
        open(os.path.join(folder, 'tables.json'), 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1))
    except Exception as e:
        print('debug dump failed:', e)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf'); ap.add_argument('--url', default='')
    ap.add_argument('--week', help='YYYY-MM-DD start of the week, when the file name has no date')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--data', default=DATA)
    ap.add_argument('--debug', help='folder to save the PDF, its text and its raw tables (for fixing the parser)')
    a = ap.parse_args(argv)
    if a.pdf:
        data, url = open(a.pdf, 'rb').read(), a.url or os.path.basename(a.pdf)
        week = dt.date.fromisoformat(a.week) if a.week else week_from_name(a.url or a.pdf)
    else:
        url, week = newest_link()
        print('Newest NCR file:', url)
        latest_p = os.path.join(a.data, 'latest.json')
        if os.path.exists(latest_p) and not a.force:
            latest = json.load(open(latest_p, encoding='utf-8'))
            if latest.get('source') == url or (week and latest.get('week') == week.isoformat()):
                print('Already saved (%s). Nothing to do.' % latest.get('label'))
                return 0
        data = http_get(url, binary=True)
    if a.debug:
        dump_debug(data, url, a.debug)
    if not data.startswith(b'%PDF'):
        raise SystemExit('ERROR: the downloaded file is not a PDF.')
    cities, ncr, text = parse_pdf(data)
    if not week:
        week = week_from_name(text[:600])
    if not week:
        raise SystemExit('ERROR: could not tell which week this file covers. Run again with --week YYYY-MM-DD.')
    summarize_ncr(cities, ncr)
    problems = check(cities, ncr)
    if problems:
        print('ERROR: the file did not pass the checks, so nothing was saved:', file=sys.stderr)
        for p in problems[:40]:
            print('  -', p, file=sys.stderr)
        return 1
    rec = build_record(cities, ncr, week, url, text)
    save(rec, a.data)
    print('Saved %s: %d cities, %d NCR products.' % (rec['label'], len(rec['cities']), len(rec['ncr'])))
    return 0


if __name__ == '__main__':
    sys.exit(main())
