#!/usr/bin/env python3
"""Dunong Presyo site builder. Run from anywhere: python3 tools/build.py
Dunong Presyo is the strand home at /, and Krudo (the gas price app) lives at /krudo/.
- Builds the guides at /guides/<slug>/ and /guides/index.html from tools/guides.py
- Draws the weekly NCR trend chart (from data/doe/trend.json) into the trend guide
- Inserts the shared Dunong bar, family footer, analytics beacon and guide list into the home, Krudo and promise pages (re-run safe)
- Writes 404.html, and sitemap.xml unless HIDE_FROM_SEARCH is on
The DOE workflow runs this after each new week, so the trend guide stays current.
"""
import os, re, sys, html, json, hashlib, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from guides import GUIDES

SITE = 'https://presyo.dunong.org'
# True while the site is live but not announced: every page gets noindex and there is no sitemap.
# Set to False (and run this script) when you want Google to list Dunong Presyo and Krudo.
HIDE_FROM_SEARCH = True
HIDE_TAG = '<meta name="robots" content="noindex,nofollow" data-hide>'
DBAR = open(os.path.join(ROOT, 'tools/snippets/dbar.html'), encoding='utf-8').read().strip()
DFAM = open(os.path.join(ROOT, 'tools/snippets/dfam.html'), encoding='utf-8').read().strip()
BEACON = """<!--lan--><script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "77a8cf904a3b4189ab30166551de8e02"}'></script><!--/lan-->"""
PAGES = ['/index.html', '/krudo/index.html', '/pangako/index.html']
TREND_PRODUCTS = [('RON 95', 'Gasolina 95', '#2f7fd0'), ('RON 91', 'Gasolina 91', '#1f6b3a'), ('Diesel', 'Diesel', '#b5541c')]
HEAD_FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap" media="print" onload="this.media='all'"><noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;500;600;700&display=swap"></noscript>
<link rel="stylesheet" href="/assets/presyo.css">"""


def esc(s): return html.escape(s, quote=True)


def dfam_for(path):
    return DFAM.replace('page=https%3A%2F%2Fpresyo.dunong.org%2F', 'page=' + html.escape(SITE + path).replace(':', '%3A').replace('/', '%2F'))


def guide_cards(limit=None):
    gs = GUIDES[:limit] if limit else GUIDES
    return '<div class="ggrid">' + ''.join('<a href="/guides/%s/"><b>%s %s</b><span>%s</span></a>' % (g['slug'], g['icon'], esc(g['title']), esc(g['desc'])) for g in gs) + '</div>'


def insert_shared(text, path):
    subs = [
        (r'<!--DBAR-->|<!-- dunong-bar -->.*?<!-- /dunong-bar -->', DBAR),
        (r'<!--DFAM-->|<!-- dunong-family -->.*?<!-- /dunong-family -->', dfam_for(path)),
        (r'<!--BEACON-->|<!--lan-->.*?<!--/lan-->', BEACON),
        (r'<!--GUIDES-->|<!-- guides -->.*?<!-- /guides -->', '<!-- guides -->' + guide_cards() + '<!-- /guides -->'),
    ]
    for pat, rep in subs:
        text = re.sub(pat, lambda m: rep, text, count=1, flags=re.S)
    return text


# ---------------------------------------------------------------- trend
def load_trend():
    p = os.path.join(ROOT, 'data/doe/trend.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'weeks': []}


def trend_svg(weeks):
    W, H, L, R, T, B = 720, 340, 56, 16, 18, 46
    pts = [(w, p) for w in weeks for p, _, _ in TREND_PRODUCTS if w['ncr'].get(p, {}).get('range')]
    if not pts:
        return '<p>Wala pang DOE data.</p>'
    vals = [v for w, p in pts for v in w['ncr'][p]['range'] + ([w['ncr'][p]['common']] if w['ncr'][p].get('common') else [])]
    lo, hi = int(min(vals) // 5 * 5), int(-(-max(vals) // 5) * 5)
    n = len(weeks)
    X = lambda i: L + ((W - L - R) * (i / (n - 1)) if n > 1 else (W - L - R) / 2)
    Y = lambda v: T + (H - T - B) * (hi - v) / (hi - lo)
    out = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-labelledby="tr-t tr-d" xmlns="http://www.w3.org/2000/svg">' % (W, H),
           '<title id="tr-t">Lingguhang presyo ng gas sa Metro Manila</title><desc id="tr-d">Common price at saklaw ng presyo bawat linggo, mula sa DOE NCR price monitoring.</desc>']
    for v in range(lo, hi + 1, 5):
        out.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="currentColor" stroke-opacity=".15"/><text x="%d" y="%.1f" font-size="12" text-anchor="end" fill="currentColor" fill-opacity=".7">₱%d</text>' % (L, W - R, Y(v), Y(v), L - 6, Y(v) + 4, v))
    step = max(1, n // 6)
    for i, w in enumerate(weeks):
        if i % step == 0 or i == n - 1:
            out.append('<text x="%.1f" y="%d" font-size="12" text-anchor="middle" fill="currentColor" fill-opacity=".7">%s</text>' % (X(i), H - B + 18, esc(w['label'].split(',')[0])))
    for p, name, col in TREND_PRODUCTS:
        idx = [i for i, w in enumerate(weeks) if w['ncr'].get(p, {}).get('range')]
        if not idx:
            continue
        if len(idx) > 1:
            top = ' '.join('%.1f,%.1f' % (X(i), Y(weeks[i]['ncr'][p]['range'][1])) for i in idx)
            bot = ' '.join('%.1f,%.1f' % (X(i), Y(weeks[i]['ncr'][p]['range'][0])) for i in reversed(idx))
            out.append('<polygon points="%s %s" fill="%s" fill-opacity=".13"/>' % (top, bot, col))
        else:
            i = idx[0]; r = weeks[i]['ncr'][p]['range']
            out.append('<line x1="%.1f" x2="%.1f" y1="%.1f" y2="%.1f" stroke="%s" stroke-opacity=".35" stroke-width="14" stroke-linecap="round"/>' % (X(i) + (TREND_PRODUCTS.index((p, name, col)) - 1) * 22, X(i) + (TREND_PRODUCTS.index((p, name, col)) - 1) * 22, Y(r[0]), Y(r[1]), col))
        cs = [(i, weeks[i]['ncr'][p].get('common')) for i in idx if weeks[i]['ncr'][p].get('common')]
        off = 0 if len(idx) > 1 else (TREND_PRODUCTS.index((p, name, col)) - 1) * 22
        if len(cs) > 1:
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2.5"/>' % (' '.join('%.1f,%.1f' % (X(i), Y(c)) for i, c in cs), col))
        for i, c in cs:
            out.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"><title>%s %s: ₱%.2f</title></circle>' % (X(i) + off, Y(c), col, esc(name), esc(weeks[i]['label']), c))
    out.append('</svg>')
    legend = '<p class="src">' + ' · '.join('<span style="color:%s;font-weight:700">●</span> %s' % (c, n) for _, n, c in TREND_PRODUCTS) + '. Tuldok at linya: common price. Kulay na guhit o lugar: saklaw mula pinakamura hanggang pinakamahal.</p>'
    return ''.join(out) + legend


def trend_block():
    t = load_trend()
    weeks = t.get('weeks', [])
    rows = ''.join('<tr><td>%s</td>%s</tr>' % (esc(w['label']), ''.join('<td class="n">%s</td>' % (('₱%.2f' % w['ncr'][p]['common']) if w['ncr'].get(p, {}).get('common') else '–') for p, _, _ in TREND_PRODUCTS)) for w in reversed(weeks))
    table = '<div class="tablewrap"><table class="doe"><thead><tr><th scope="col">Linggo</th>%s</tr></thead><tbody>%s</tbody></table></div>' % (''.join('<th scope="col" class="n">%s<br><small>common price</small></th>' % esc(n) for _, n, _ in TREND_PRODUCTS), rows)
    last = weeks[-1]['label'] if weeks else ''
    note = '<p class="src">Buong Metro Manila, mula sa DOE NCR price monitoring. Huling linggo: %s. %d linggo ang nasa chart; nadadagdagan ito bawat linggo.</p>' % (esc(last), len(weeks))
    return '<figure style="margin:18px 0">' + trend_svg(weeks) + '</figure>' + note + table


# ---------------------------------------------------------------- guides
GUIDE_CSS = """
main{padding:24px 14px 56px;padding:clamp(24px,4vw,40px) max(4vw,14px) 56px}
.art{max-width:740px;margin:0 auto}
.hero .nav{display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px 12px;font-size:15px;margin-bottom:16px}
.hero .nav a{color:inherit;font-weight:600;text-decoration:none}.hero .nav a.made{font-weight:400;font-size:13px;opacity:.75}
.toc{display:flex;flex-wrap:wrap;gap:6px 14px;padding:12px 16px;border:1px solid var(--line);border-radius:12px;background:var(--card);font-size:15px;margin:0 0 20px}.toc b{width:100%}.toc a{text-decoration:none}
.art h2.sh{margin-top:36px}.art p,.art li{line-height:1.6}.art ul,.art ol{padding-left:1.3em}.art li{margin:5px 0}
.note{color:var(--soft);font-size:14.5px;border-top:1px solid var(--line);padding-top:12px;margin-top:28px}
.art table{border-collapse:collapse;width:100%;font-size:15px;margin:10px 0}.art th,.art td{border:1px solid var(--line);padding:7px 9px;text-align:left}.art th{background:var(--band)}
.srcs{font-size:14.5px}.srcs li{margin:6px 0}
.cta{display:flex;flex-wrap:wrap;align-items:center;gap:12px 20px;margin:36px 0 0;padding:18px 20px;border-radius:16px;background:var(--mat);color:#13233a}.cta p{margin:0;flex:1 1 240px;font-weight:600;color:#13233a}
.more{margin:34px 0 0}.more a{display:block;padding:10px 0;border-top:1px solid var(--line);text-decoration:none;color:inherit}.more a b{color:var(--acd)}
"""


def toc(body):
    out, n = [], 0
    for t in re.findall(r'<h2>(.*?)</h2>', body):
        n += 1
        body = body.replace('<h2>%s</h2>' % t, '<h2 class="sh" id="s%d">%s</h2>' % (n, t), 1)
        out.append('<a href="#s%d">%s</a>' % (n, re.sub('<.*?>', '', t)))
    return out, body.replace('<h3>', '<h3 class="sh">')


def guide_page(g):
    path = '/guides/%s/' % g['slug']
    tocs, body = toc(g['body'])
    body = body.replace('<!--TREND-->', trend_block())
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g['h1'], "description": g['desc'], "url": SITE + path, "inLanguage": "fil",
          "dateModified": g['updated'], "author": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"},
          "publisher": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"}, "image": SITE + "/assets/og.png"}
    srcs = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(u), esc(n)) for n, u in g.get('sources', []))
    more = ''.join('<a href="/guides/%s/"><b>%s</b><br><span class="muted">%s</span></a>' % (x['slug'], esc(x['title']), esc(x['desc'])) for x in GUIDES if x['slug'] != g['slug'])
    updated = g['updated']
    if '<!--TREND-->' in g['body']:
        t = load_trend()
        if t.get('weeks'):
            updated = max(updated, t['weeks'][-1]['week'])
    return f'''<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="fil">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(g['title'])} · Dunong Presyo</title>
<meta name="description" content="{esc(g['desc'])}">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><meta name="theme-color" content="#cfe2f7">
<meta property="og:type" content="article"><meta property="og:site_name" content="Dunong Presyo"><meta property="og:title" content="{esc(g['h1'])}"><meta property="og:description" content="{esc(g['desc'])}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{HEAD_FONTS}
<style>{GUIDE_CSS}</style>
{BEACON}
</head>
<body>
{DBAR}
<header class="hero"><div class="hero-in">
 <div class="nav"><a href="/guides/">‹ Mga gabay</a><span><a href="/krudo/">Krudo: presyo ng gas ngayon</a> · <a class="made" href="https://dunong.org" target="_blank" rel="noopener">Made by Dunong</a></span></div>
 <small>Dunong Presyo · {g['icon']}</small>
 <h1>{esc(g['h1'])}</h1>
 <p>{esc(g['lead'])}</p>
</div></header>
<main><article class="art">
<nav class="toc"><b>Nilalaman</b>{''.join(tocs)}</nav>
{body}
<h2 class="sh">Pinagkunan</h2>
<ul class="srcs">{srcs}</ul>
<div class="cta"><p>Tingnan sa Krudo kung saan pinakamura ang gas ngayon, at i-report ang presyo na nakita mo para makatulong sa kapwa driver.</p><a class="btn" href="/krudo/">Buksan ang Krudo ›</a></div>
<div class="more"><h2 class="sh">Iba pang gabay</h2>{more}</div>
<p class="tiny" style="margin-top:24px">Na-update: {updated} · Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a> · <a href="/pangako/">Pangako</a></p>
</article></main>
{dfam_for(path)}
</body>
</html>
'''


def guides_index():
    path = '/guides/'
    return f'''<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="fil">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mga gabay sa presyo ng gas · Dunong Presyo</title><meta name="description" content="Libreng gabay sa Taglish: paano basahin ang DOE price monitoring, kailan nagbabago ang presyo ng gas, RON 91 vs 95, diesel vs diesel plus, tipid sa gas, at fuel subsidy para sa PUV drivers.">
<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><meta name="theme-color" content="#cfe2f7">
<meta property="og:title" content="Mga gabay sa presyo ng gas"><meta property="og:image" content="{SITE}/assets/og.png"><meta property="og:url" content="{SITE}{path}">
{HEAD_FONTS}
<style>main{{padding-top:20px;padding-bottom:56px}}.hero .nav{{display:flex;justify-content:space-between;gap:12px;font-size:15px;margin-bottom:20px}}.hero .nav a{{color:inherit;font-weight:600;text-decoration:none}}.ggrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px}}.ggrid a{{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;text-decoration:none;color:inherit}}.ggrid a b{{display:block;font-size:18px;line-height:1.25;margin:0 0 4px}}.ggrid a span{{color:var(--soft);font-size:15px}}</style>
{BEACON}
</head>
<body>
{DBAR}
<header class="hero"><div class="hero-in"><div class="nav"><a href="/">‹ Dunong Presyo</a><a href="/krudo/">Krudo: presyo ng gas ›</a></div><small>Dunong Presyo</small><h1>Mga gabay sa presyo ng gas</h1><p>Paano basahin ang DOE data, kailan nagbabago ang presyo, at paano makatipid. Libre, sa simpleng salita.</p></div></header>
<main class="wrap">{guide_cards()}</main>
<footer class="foot"><div class="in"><a href="/">Dunong Presyo</a><a href="/krudo/">Krudo</a><a href="/pangako/">Pangako</a><span>Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a></span></div></footer>
{dfam_for(path)}
</body>
</html>
'''


def not_found():
    return f'''<!DOCTYPE html>
<html lang="fil"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Walang ganitong page · Dunong Presyo</title><meta name="robots" content="noindex">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
{HEAD_FONTS}
{BEACON}
</head><body>
{DBAR}
<header class="hero"><div class="hero-in"><small>Dunong Presyo</small><h1>Walang ganitong page</h1><p>Baka nagbago ang address. Narito ang Krudo, ang presyo ng gas ngayon, at ang mga gabay.</p></div></header>
<main class="wrap"><p class="row"><a class="btn" href="/krudo/">Krudo: presyo ng gas ngayon ›</a><a class="btn line" href="/">Dunong Presyo</a></p>{guide_cards()}</main>
{dfam_for('/404')}
</body></html>
'''


def write(path, text):
    full = os.path.join(ROOT, path.lstrip('/'))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(text)


def main():
    today = datetime.date.today().isoformat()
    urls = [('/', today), ('/krudo/', today), ('/guides/', today), ('/pangako/', '2026-12-17')]
    keep = {g['slug'] for g in GUIDES}
    gdir = os.path.join(ROOT, 'guides')
    for g in GUIDES:
        write('/guides/%s/index.html' % g['slug'], guide_page(g))
        urls.append(('/guides/%s/' % g['slug'], today if '<!--TREND-->' in g['body'] else g['updated']))
    if os.path.isdir(gdir):
        for d in os.listdir(gdir):
            if os.path.isdir(os.path.join(gdir, d)) and d not in keep:
                print('note: guides/%s is not in tools/guides.py any more' % d)
    write('/guides/index.html', guides_index())
    for path in PAGES:
        full = os.path.join(ROOT, path.lstrip('/'))
        t = open(full, encoding='utf-8').read()
        open(full, 'w', encoding='utf-8').write(insert_shared(t, path.replace('index.html', '')))
    write('/404.html', not_found())
    hide_from_search()
    stamp_assets()
    if HIDE_FROM_SEARCH:
        if os.path.exists(os.path.join(ROOT, 'sitemap.xml')): os.remove(os.path.join(ROOT, 'sitemap.xml'))
        write('/robots.txt', 'User-agent: *\nAllow: /\nDisallow: /mod/\n')
        print('built %d guides, index, 404 (hidden from search: noindex, no sitemap)' % len(GUIDES))
        return
    write('/sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE, u, d) for u, d in urls) + '</urlset>\n')
    write('/robots.txt', 'User-agent: *\nAllow: /\nDisallow: /mod/\nSitemap: %s/sitemap.xml\n' % SITE)
    print('built %d guides, index, 404, sitemap (%d urls)' % (len(GUIDES), len(urls)))


ASSET_REF = re.compile(r'((?:src|href)=["\'])(/assets/[\w./-]+\.(?:js|css))(?:\?v=[0-9a-f]+)?(["\'])')


def stamp_assets():
    """Add ?v=<hash of the file> to every /assets/*.js and *.css link, so a changed file gets a new address.
    Cloudflare tells browsers to keep files in /assets/ for 4 hours, so without this an update can show up
    with old scripts (the pages themselves are kept only 10 minutes)."""
    hashes = {}
    def h(path):
        if path not in hashes:
            full = os.path.join(ROOT, path.lstrip('/'))
            hashes[path] = hashlib.sha1(open(full, 'rb').read()).hexdigest()[:10] if os.path.exists(full) else ''
        return hashes[path]
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith('.') and x not in ('tools', 'tests', 'worker', 'data', 'node_modules')]
        for f in files:
            if not f.endswith('.html'): continue
            full = os.path.join(d, f)
            t = open(full, encoding='utf-8').read()
            new = ASSET_REF.sub(lambda m: m.group(1) + m.group(2) + ('?v=' + h(m.group(2)) if h(m.group(2)) else '') + m.group(3), t)
            if new != t: open(full, 'w', encoding='utf-8').write(new)


def hide_from_search():
    """Add or remove the noindex tag on every page, so one switch hides or shows the whole site."""
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith('.') and x not in ('tools', 'tests', 'worker', 'data', 'node_modules')]
        for f in files:
            if not f.endswith('.html'): continue
            full = os.path.join(d, f)
            t = open(full, encoding='utf-8').read()
            new = t.replace(HIDE_TAG, '')
            if HIDE_FROM_SEARCH and 'name="robots"' not in new:
                new = re.sub(r'(<meta charset="utf-8">)', r'\1' + HIDE_TAG, new, count=1)
            if new != t: open(full, 'w', encoding='utf-8').write(new)


if __name__ == '__main__':
    main()
    import dunong_follow  # follow strip under the Dunong bar; channels live in dunong.org/assets/follow.js
    print('follow strip: %d pages updated' % dunong_follow.apply_all(ROOT, 'presyo'))
