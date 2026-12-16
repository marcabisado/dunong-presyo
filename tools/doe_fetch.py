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
NCR_PRODUCTS = ['RON 97/100', 'RON 100', 'RON 97', 'RON 95', 'RON 91', 'Diesel', 'Diesel Plus', 'Kerosene']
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
    if re.match(r'^(?:gasoline )?\(?ron ?97 ?/ ?(?:ron ?)?100\)?$', t):
        return 'RON 97/100'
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
    """Read the DOE file by where each word sits on the page.
    DOE's table has no lines between products, so pdfplumber's table finder stacks a whole city into one cell.
    Instead: find the header line (brand names), use each header word's position as a column, then read every
    product line and give each number to the nearest column."""
    import pdfplumber
    cities, ncr, texts = {}, {}, []
    st = {'cols': None, 'area': False, 'prod_x': None, 'label_end': None, 'block': None, 'pending': None, 'summary': False}
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for n, page in enumerate(pdf.pages, 1):
            texts.append(page.extract_text() or '')
            prev = None
            for line in page_lines(page):
                read_line(line, n, st, cities, ncr, prev)
                prev = line
    close_block(st, cities)
    return cities, ncr, '\n'.join(texts)


def page_lines(page, tol=3.0):
    words = page.extract_words(x_tolerance=1.5, y_tolerance=2, keep_blank_chars=False)
    words.sort(key=lambda w: (round(w['top']), w['x0']))
    lines = []
    for w in words:
        mid = (w['top'] + w['bottom']) / 2
        if lines and abs(lines[-1]['mid'] - mid) <= tol:
            lines[-1]['words'].append(w)
        else:
            lines.append({'mid': mid, 'words': [w]})
    for ln in lines:
        ln['words'].sort(key=lambda w: w['x0'])
        ln['text'] = ' '.join(w['text'] for w in ln['words'])
    return lines


HEAD_WORDS = {'petron': 'Petron', 'shell': 'Shell', 'caltex': 'Caltex', 'phoenix': 'Phoenix', 'total': 'Total', 'totalenergies': 'Total',
              'flying': 'Flying V', 'unioil': 'Unioil', 'seaoil': 'Seaoil', 'ptt': 'PTT', 'independent': 'Independent',
              'independents': 'Independent', 'others': 'Independent', 'overall': 'range', 'common': 'common'}
IS_NUM = re.compile(r'^\d{2,3}(?:[.,]\d{1,2})?$')


def header_cols(line):
    """Column centers from a header line, or None when the line is not a brand header."""
    cols, ws = [], line['words']
    for i, w in enumerate(ws):
        k = norm(w['text']).strip('.:')
        name = HEAD_WORDS.get(k)
        if not name:
            continue
        x0, x1 = w['x0'], w['x1']
        if name == 'Flying V' and i + 1 < len(ws) and norm(ws[i + 1]['text']) == 'v':
            x1 = ws[i + 1]['x1']
        if name == 'range' and i + 1 < len(ws) and norm(ws[i + 1]['text']) == 'range':
            x1 = ws[i + 1]['x1']
        if name == 'common' and i + 1 < len(ws) and norm(ws[i + 1]['text']) == 'price':
            x1 = ws[i + 1]['x1']
        cols.append([name, (x0 + x1) / 2])
    brands = [c for c in cols if c[0] not in ('range', 'common')]
    return cols if len(brands) >= 3 else None


def read_line(line, page_no, st, cities, ncr, prev=None):
    low = norm(line['text'])
    # NCR summary ("Prevailing retail prices ... NCR"): its own small table, after the city tables
    if st['cols'] is None and not header_cols(line):
        pass  # page title lines above the first table
    elif 'prevailing' in low or (st['summary'] is False and low.startswith('product') and 'common' in low and 'overall' in low and not header_cols(line)):
        close_block(st, cities)
        st['summary'] = True
        return
    hc = header_cols(line)
    if st['summary'] and not hc and not st['area'] and city_of(line['text']) and not any(IS_NUM.match(w['text']) for w in line['words']):
        st['summary'] = False   # a new city heading after a summary block
    if hc:
        st['summary'] = False
        words = {norm(w['text']): w for w in line['words']}
        if not any(c[0] == 'common' for c in hc) and prev is not None:
            for w in prev['words']:   # "COMMON" printed on the line above the header
                if norm(w['text']) == 'common' and w['x0'] > hc[-1][1] - 80:
                    hc.append(['common', (w['x0'] + w['x1']) / 2])
        st['cols'] = hc
        st['area'] = 'area' in words
        first_brand_x0 = min(w['x0'] for w in line['words'] if HEAD_WORDS.get(norm(w['text']).strip('.:')))
        st['label_end'] = first_brand_x0 - 4
        st['prod_x'] = words['product']['x0'] - 6 if 'product' in words else None
        return
    if st['summary']:
        read_summary_line(line, ncr)
        return
    # "COMMON" printed above the header line, "PRICE" below it: catch a lone column word near the header
    if st['cols'] and not any(c[0] == 'common' for c in st['cols']) and low in ('common', 'common price'):
        w = line['words'][0]
        st['cols'].append(['common', (w['x0'] + line['words'][-1]['x1']) / 2])
        return
    if not any(IS_NUM.match(w['text']) for w in line['words']) and city_of(line['text']) and not (st['cols'] and st['area']):
        # a line with only a city name, in a file without an AREA column: the heading of the next table
        close_block(st, cities)
        st['pending'] = city_of(line['text'])
        return
    if not st['cols']:
        return
    label = [w for w in line['words'] if w['x1'] <= st['label_end'] + 2]
    rest = [w for w in line['words'] if w['x1'] > st['label_end'] + 2]
    if st['area'] and st['prod_x'] is not None:
        area_w = [w for w in label if w['x1'] < st['prod_x'] + 4]
        prod_w = [w for w in label if w['x1'] >= st['prod_x'] + 4]
    else:
        area_w, prod_w = [], label
    product = product_of(' '.join(w['text'] for w in prod_w))
    if not product and prod_w and not rest:
        # a line with only a city name: in files without an AREA column it is the heading of the next table
        ck = city_of(' '.join(w['text'] for w in label)) or city_in(' '.join(w['text'] for w in label))
        if ck and not st['area']:
            close_block(st, cities)
            st['pending'] = ck
            return
        if st['area'] and st['block'] is not None:
            st['block']['area'].extend(w['text'] for w in label)
        return
    if area_w and st['block'] is not None and not product:
        st['block']['area'].extend(w['text'] for w in area_w)
        return
    if not product:
        return
    b = st['block']
    if b is None or product in b['rows'] or (product == 'RON 100' and b['rows']):
        close_block(st, cities)
        b = st['block'] = {'rows': {}, 'area': [], 'city': st['pending'], 'page': page_no}
        st['pending'] = None
    b['area'].extend(w['text'] for w in area_w)
    b['rows'][product] = place_numbers(rest, st['cols'])


def place_numbers(words, cols):
    got = {}
    for w in words:
        t = w['text'].replace(',', '.').replace('₱', '')
        if not IS_NUM.match(t):
            continue
        x = (w['x0'] + w['x1']) / 2
        name = min(cols, key=lambda c: abs(c[1] - x))[0]
        got.setdefault(name, []).append(float(t))
    row = {'brands': {}, 'common': None, 'range': None}
    for name, nums in got.items():
        if len(nums) > 2:
            raise ValueError('%d numbers fell under %s: %r' % (len(nums), name, nums))
        r = [nums[0], nums[-1]]
        if name == 'common':
            row['common'] = nums[0] if len(nums) == 1 else None
            if len(nums) != 1:
                raise ValueError('two numbers fell under Common price: %r' % nums)
        elif name == 'range':
            row['range'] = r
        else:
            row['brands'][name] = r
    return row


def close_block(st, cities):
    b = st.get('block')
    st['block'] = None
    if not b or not b['rows']:
        return
    ck = b['city'] or city_of(' '.join(b['area'])) or city_in(' '.join(b['area']))
    if not ck:
        raise ValueError('found prices for %s but no city name with them (page %d, words %r)' % (', '.join(b['rows']), b['page'], b['area']))
    if ck in cities:
        raise ValueError('%s appears twice (page %d)' % (ck, b['page']))
    cities[ck] = b['rows']


def read_summary_line(line, ncr):
    words = line['words']
    nums = [float(w['text'].replace(',', '.')) for w in words if IS_NUM.match(w['text'].replace(',', '.'))]
    label = ' '.join(w['text'] for w in words if not IS_NUM.match(w['text'].replace(',', '.')) and w['text'] not in ('-', '#N/A', '–'))
    p = product_of(label)
    if not p or not nums:
        return
    if len(nums) >= 3:
        ncr[p] = {'range': [nums[0], nums[1]], 'common': nums[2]}
    elif len(nums) == 2:
        ncr[p] = {'range': [nums[0], nums[1]], 'common': None}
    else:
        ncr[p] = {'range': None, 'common': nums[0]}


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
        if p in ('RON 97', 'RON 100') and 'RON 97/100' in ncr:
            continue  # DOE's own summary counts these two together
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
        'ncr': {p: ncr[p] for p in NCR_PRODUCTS if p in ncr},
        'ncr_products': [p for p in NCR_PRODUCTS if p in ncr],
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
    trend = {'products': NCR_PRODUCTS, 'weeks': []}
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
