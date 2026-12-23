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
from guides_topics import GUIDES as TGUIDES, TOPICS, REDIRECTS
import apps as APPMOD

SITE = 'https://presyo.dunong.org'
# True while the site is live but not announced: every page gets noindex and there is no sitemap.
# Set to False (and run this script) when you want Google to list Dunong Presyo and Krudo.
HIDE_FROM_SEARCH = False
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


def gas_url(g, lang='tl'):
    """A gas guide's address; only guides with an 'en' part have an English page."""
    if lang == 'en' and g.get('en'): return '/en/guides/%s/' % g['en']['slug']
    return '/guides/%s/' % g['slug']


def gas_text(g, key, lang='tl'):
    return g['en'][key] if lang == 'en' and g.get('en') else g[key]


def guide_cards(limit=None, lang='tl'):
    gs = GUIDES[:limit] if limit else GUIDES
    return '<div class="ggrid">' + ''.join('<a href="%s"><b>%s %s</b><span>%s</span></a>' % (gas_url(g, lang), g['icon'], esc(gas_text(g, 'title', lang)), esc(gas_text(g, 'desc', lang))) for g in gs) + '</div>'


def tg_url(g, lang):
    return ('/guides/%s/' if lang == 'tl' else '/en/guides/%s/') % g[lang]['slug']


def topic_list(lang):
    """[(topic tuple, [guides])] for the new topics, then gas (Krudo) guides in Tagalog."""
    out = [(t, [g for g in TGUIDES if g['topic'] == t[0]]) for t in TOPICS]
    return out


def grouped_cards(lang, gas=True):
    h = []
    for t, gs in topic_list(lang):
        h.append('<h3 class="gh">%s %s</h3><div class="ggrid">' % (t[1], esc(t[2] if lang == 'tl' else t[3])))
        h.append(''.join('<a href="%s"><b>%s %s</b><span>%s</span></a>' % (tg_url(g, lang), g['icon'], esc(g[lang]['title']), esc(g[lang]['desc'])) for g in gs))
        h.append('</div>')
    if gas:
        h.append('<h3 class="gh">⛽ %s</h3>' % ('Gas at Krudo' if lang == 'tl' else 'Gas and Krudo (mostly in Tagalog)'))
        h.append(guide_cards(lang=lang))
    return ''.join(h)


def home_guides():
    return ('<div data-ab="tl">' + grouped_cards('tl') + '</div><div data-ab="en" lang="en">' + grouped_cards('en') + '</div>')


def insert_shared(text, path):
    subs = [
        (r'<!--DBAR-->|<!-- dunong-bar -->.*?<!-- /dunong-bar -->', DBAR),
        (r'<!--DFAM-->|<!-- dunong-family -->.*?<!-- /dunong-family -->', dfam_for(path)),
        (r'<!--BEACON-->|<!--lan-->.*?<!--/lan-->', BEACON),
        (r'<!--GUIDES-->|<!-- guides -->.*?<!-- /guides -->', '<!-- guides -->' + (home_guides() if path == '/' else guide_cards()) + '<!-- /guides -->'),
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
    body = body.replace('<table>', '<div class="tablewrap"><table>').replace('</table>', '</table></div>')  # tables scroll inside their box on phones
    return out, body.replace('<h3>', '<h3 class="sh">')


def guide_page(g, lang='tl'):
    """A gas guide page. Guides with an 'en' part also get an English page, linked both ways with hreflang and a language switch."""
    tl = lang == 'tl'
    L = g if tl else dict(g['en'], icon=g['icon'], updated=g['updated'])
    two = bool(g.get('en'))
    path = gas_url(g, lang)
    W = (lambda a, b: a if tl else b)
    tocs, body = toc(L['body'])
    body = body.replace('<!--TREND-->', trend_block())
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": L['h1'], "description": L['desc'], "url": SITE + path, "inLanguage": "fil" if tl else "en",
          "dateModified": g['updated'], "author": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"},
          "publisher": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"}, "image": SITE + "/assets/og.png"}
    srcs = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(u), esc(n)) for n, u in g.get('sources', []))
    others = [x for x in GUIDES if x['slug'] != g['slug']]
    if not tl:  # English guides first, then the Tagalog ones (marked)
        others = [x for x in others if x.get('en')] + [x for x in others if not x.get('en')]
    more = ''.join('<a href="%s"><b>%s</b>%s<br><span class="muted">%s</span></a>' % (gas_url(x, lang), esc(gas_text(x, 'title', lang)), '' if tl or x.get('en') else ' <span class="muted">(Tagalog)</span>', esc(gas_text(x, 'desc', lang))) for x in others)
    updated = g['updated']
    if '<!--TREND-->' in g['body']:
        t = load_trend()
        if t.get('weeks'):
            updated = max(updated, t['weeks'][-1]['week'])
    alt = lsw = lsw_js = ''
    LSW_CSS = '.lsw a{text-decoration:none;display:inline-flex;align-items:center}'
    if two:
        tu, eu = gas_url(g, 'tl'), gas_url(g, 'en')
        alt = f'<link rel="alternate" hreflang="fil" href="{SITE}{tu}"><link rel="alternate" hreflang="en" href="{SITE}{eu}">\n{LANG_REDIRECT}'
        pt, pe = ('true', 'false') if tl else ('false', 'true')
        lsw = f' <div class="lsw" role="group" aria-label="Wika / Language"><a class="lgb" href="{tu}" hreflang="fil" lang="fil" data-l="tl" aria-pressed="{pt}">Tagalog</a><a class="lgb" href="{eu}" hreflang="en" lang="en" data-l="en" aria-pressed="{pe}">English</a></div>\n'
        lsw_js = "<script>document.querySelectorAll('.lsw a').forEach(function(a){a.addEventListener('click',function(){try{localStorage.setItem('presyo.lang',a.getAttribute('data-l'))}catch(e){}})})</script>\n"
    return f'''<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="{'fil' if tl else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(L['title'])} · Dunong Presyo</title>
<meta name="description" content="{esc(L['desc'])}">
<link rel="canonical" href="{SITE}{path}">
{alt}<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><meta name="theme-color" content="#cfe2f7">
<meta property="og:type" content="article"><meta property="og:site_name" content="Dunong Presyo"><meta property="og:title" content="{esc(L['h1'])}"><meta property="og:description" content="{esc(L['desc'])}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{HEAD_FONTS}
<style>{GUIDE_CSS}{LSW_CSS if two else ''}</style>
{BEACON}
</head>
<body>
{DBAR}
<header class="hero"><div class="hero-in">
{lsw} <div class="nav"><a href="{W('/guides/', '/en/guides/')}">‹ {W('Mga gabay', 'Guides')}</a><span><a href="/krudo/">{W('Krudo: presyo ng gas ngayon', 'Krudo: gas prices today')}</a> · <a class="made" href="https://dunong.org" target="_blank" rel="noopener">Made by Dunong</a></span></div>
 <small>Dunong Presyo · {g['icon']}</small>
 <h1>{esc(L['h1'])}</h1>
 <p>{esc(L['lead'])}</p>
</div></header>
<main><article class="art">
<nav class="toc"><b>{W('Nilalaman', 'Contents')}</b>{''.join(tocs)}</nav>
{body}
<h2 class="sh">{W('Pinagkunan', 'Sources')}</h2>
<ul class="srcs">{srcs}</ul>
<div class="cta"><p>{W('Tingnan sa Krudo kung saan pinakamura ang gas ngayon, at i-report ang presyo na nakita mo para makatulong sa kapwa driver.', 'See on Krudo where gas is cheapest today, and report the price you saw to help other drivers.')}</p><a class="btn" href="/krudo/">{W('Buksan ang Krudo ›', 'Open Krudo ›')}</a></div>
<div class="more"><h2 class="sh">{W('Iba pang gabay', 'More guides')}</h2>{more}</div>
<p class="tiny" style="margin-top:24px">{W('Na-update', 'Updated')}: {updated} · Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a> · <a href="/pangako/">{W('Pangako', 'Our promise')}</a></p>
</article></main>
{lsw_js}{dfam_for(path)}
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


# ---------------------------------------------------------------- topic guides (Tagalog and English pages)
LANG_REDIRECT = """<script>/* Same Tagalog or English choice as the rest of Dunong Presyo: open the other language's page if that was chosen */
(function(){try{var v=localStorage.getItem('presyo.lang'),h=document.documentElement.lang==='en'?'en':'tl';if((v==='en'||v==='tl')&&v!==h){var a=document.querySelector('link[rel=alternate][hreflang='+(v==='en'?'en':'fil')+']');if(a)location.replace(new URL(a.href).pathname+location.hash)}}catch(e){}})()</script>"""


def topic_of(key):
    for t in TOPICS:
        if t[0] == key: return t
    return None


def tguide_page(g, lang):
    L = g[lang]
    other = 'en' if lang == 'tl' else 'tl'
    path, opath = tg_url(g, lang), tg_url(g, other)
    t = topic_of(g['topic'])
    tl = lang == 'tl'
    tocs, body = toc(L['body'])
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": L['h1'], "description": L['desc'], "url": SITE + path, "inLanguage": "fil" if tl else "en",
          "dateModified": g['updated'], "author": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"},
          "publisher": {"@type": "Organization", "name": "Dunong", "url": "https://dunong.org"}, "image": SITE + "/assets/og.png"}
    srcs = ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (esc(u), esc(n)) for n, u in g.get('sources', []))
    same = [x for x in TGUIDES if x['topic'] == g['topic'] and x['key'] != g['key']]
    rest = [x for x in TGUIDES if x['topic'] != g['topic']]
    more = ''.join('<a href="%s"><b>%s</b><br><span class="muted">%s</span></a>' % (tg_url(x, lang), esc(x[lang]['title']), esc(x[lang]['desc'])) for x in same + rest)
    W = (lambda a, b: a if tl else b)
    return f"""<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="{'fil' if tl else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(L['title'])} · Dunong Presyo</title>
<meta name="description" content="{esc(L['desc'])}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="fil" href="{SITE}{tg_url(g, 'tl')}"><link rel="alternate" hreflang="en" href="{SITE}{tg_url(g, 'en')}">
{LANG_REDIRECT}
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/icon-180.png"><meta name="theme-color" content="#cfe2f7">
<meta property="og:type" content="article"><meta property="og:site_name" content="Dunong Presyo"><meta property="og:title" content="{esc(L['h1'])}"><meta property="og:description" content="{esc(L['desc'])}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/assets/og.png"><meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{HEAD_FONTS}
<style>{GUIDE_CSS}.lsw a{{text-decoration:none;display:inline-flex;align-items:center}}</style>
{BEACON}
</head>
<body>
{DBAR}
<header class="hero"><div class="hero-in">
 <div class="lsw" role="group" aria-label="Wika / Language"><a class="lgb" href="{tg_url(g, 'tl')}" hreflang="fil" lang="fil" data-l="tl" aria-pressed="{'true' if tl else 'false'}">Tagalog</a><a class="lgb" href="{tg_url(g, 'en')}" hreflang="en" lang="en" data-l="en" aria-pressed="{'false' if tl else 'true'}">English</a></div>
 <div class="nav"><a href="{W('/guides/', '/en/guides/')}">‹ {W('Mga gabay', 'Guides')}</a><span><a href="{t[4]}">{esc(W(t[5][0], t[5][1]))}</a> · <a class="made" href="https://dunong.org" target="_blank" rel="noopener">Made by Dunong</a></span></div>
 <small>Dunong Presyo · {g['icon']} {esc(W(t[2], t[3]))}</small>
 <h1>{esc(L['h1'])}</h1>
 <p>{esc(L['lead'])}</p>
</div></header>
<main><article class="art">
<nav class="toc"><b>{W('Nilalaman', 'Contents')}</b>{''.join(tocs)}</nav>
{body}
<h2 class="sh">{W('Pinagkunan', 'Sources')}</h2>
<ul class="srcs">{srcs}</ul>
<div class="cta"><p>{esc(W('Gamitin ang libreng tool para sa sarili mong numero.', 'Use the free tool with your own numbers.'))}</p><a class="btn" href="{t[4]}">{esc(W(t[5][0], t[5][1]))}</a></div>
<div class="more"><h2 class="sh">{W('Iba pang gabay', 'More guides')}</h2>{more}</div>
<p class="tiny" style="margin-top:24px">{W('Na-update', 'Updated')}: {g['updated']} · Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a> · <a href="{W('/guides/', '/en/guides/')}">{W('Lahat ng gabay', 'All guides')}</a></p>
</article></main>
<script>document.querySelectorAll('.lsw a').forEach(function(a){{a.addEventListener('click',function(){{try{{localStorage.setItem('presyo.lang',a.getAttribute('data-l'))}}catch(e){{}}}})}})</script>
{dfam_for(path)}
</body>
</html>
"""


def guides_index_lang(lang):
    tl = lang == 'tl'
    path = '/guides/' if tl else '/en/guides/'
    W = (lambda a, b: a if tl else b)
    title = W('Mga gabay sa presyo: gas, ₱20 na bigas, padala at papeles', 'Price guides: gas, ₱20 rice, padala and documents')
    desc = W('Libreng gabay sa Tagalog at English: presyo ng gas, ₱20 na bigas, pinakamurang padala at opisyal na bayad sa papeles.',
             'Free guides in English and Tagalog: gas prices, ₱20 rice, the cheapest padala and official document fees.')
    return f"""<!DOCTYPE html>
<!-- Made by Dunong (https://dunong.org). Free to use and share. Keep the visible "Made by Dunong" credit and do not sell it. -->
<html lang="{'fil' if tl else 'en'}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} · Dunong Presyo</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="fil" href="{SITE}/guides/"><link rel="alternate" hreflang="en" href="{SITE}/en/guides/">
{LANG_REDIRECT}
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml"><meta name="theme-color" content="#cfe2f7">
<meta property="og:title" content="{esc(title)}"><meta property="og:image" content="{SITE}/assets/og.png"><meta property="og:url" content="{SITE}{path}">
{HEAD_FONTS}
<style>main{{padding-top:20px;padding-bottom:56px}}.hero .nav{{display:flex;justify-content:space-between;gap:12px;font-size:15px;margin-bottom:20px}}.hero .nav a{{color:inherit;font-weight:600;text-decoration:none}}.ggrid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:14px}}.ggrid a{{display:block;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;text-decoration:none;color:inherit}}.ggrid a b{{display:block;font-size:18px;line-height:1.25;margin:0 0 4px}}.ggrid a span{{color:var(--soft);font-size:15px}}h3.gh{{font-size:21px;margin:30px 0 12px}}.lsw a{{text-decoration:none;display:inline-flex;align-items:center}}</style>
{BEACON}
</head>
<body>
{DBAR}
<header class="hero"><div class="hero-in"><div class="lsw" role="group" aria-label="Wika / Language"><a class="lgb" href="/guides/" hreflang="fil" lang="fil" data-l="tl" aria-pressed="{'true' if tl else 'false'}">Tagalog</a><a class="lgb" href="/en/guides/" hreflang="en" lang="en" data-l="en" aria-pressed="{'false' if tl else 'true'}">English</a></div><div class="nav"><a href="/">‹ Dunong Presyo</a></div><small>Dunong Presyo</small><h1>{W('Mga gabay', 'Guides')}</h1><p>{esc(W('Para alam mo ang tamang presyo at ang karapatan mo. Libre, sa simpleng salita, may opisyal na pinagkunan.', 'So you know the right price and your rights. Free, in plain words, with official sources.'))}</p></div></header>
<main class="wrap">{grouped_cards(lang)}<p class="muted" style="margin-top:28px">{W('Para sa utang at interest, gamitin ang <a href="https://asenso.dunong.org/hiram/">Hiram</a> at ang mga <a href="https://asenso.dunong.org/guides/">gabay sa Dunong Asenso</a>.', 'For loans and interest, use <a href="https://asenso.dunong.org/hiram/">Hiram</a> and the <a href="https://asenso.dunong.org/guides/en/">guides on Dunong Asenso</a>.')}</p></main>
<footer class="foot"><div class="in"><a href="/">Dunong Presyo</a><a href="/bigas/">{W('₱20 na Bigas', '₱20 Rice')}</a><a href="/padala/">Padala Check</a><a href="/papeles/">{W('Presyo ng Papeles', 'Document Fees')}</a><a href="/krudo/">Krudo</a><a href="/commute/">Commute Mo</a><span>Made by <a href="https://dunong.org" target="_blank" rel="noopener">Dunong</a></span></div></footer>
<script>document.querySelectorAll('.lsw a').forEach(function(a){{a.addEventListener('click',function(){{try{{localStorage.setItem('presyo.lang',a.getAttribute('data-l'))}}catch(e){{}}}})}})</script>
{dfam_for(path)}
</body>
</html>
"""


def app_page(app):
    tg = []
    for g in TGUIDES:
        if g['topic'] == app['topic']:
            for l in ('tl', 'en'):
                tg.append((l, tg_url(g, l), g['icon'] + ' ' + g[l]['title'], g[l]['desc']))
    ctx = dict(SITE=SITE, DBAR=DBAR, BEACON=BEACON, HEAD_FONTS=HEAD_FONTS, dfam_for=dfam_for)
    return APPMOD.render(app, ctx, tg)


def redirect_page(url):
    """A page that forwards an old address to its new home (GitHub Pages has no server-side redirects)."""
    u = esc(url)
    return f"""<!DOCTYPE html>
<html lang="fil"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<title>Lumipat na · Moved</title><link rel="canonical" href="{u}"><meta http-equiv="refresh" content="0;url={u}">
<script>location.replace({json.dumps(url)}+location.hash)</script></head>
<body><p>Lumipat na ang page na ito sa Dunong Asenso: <a href="{u}">{u}</a></p><p lang="en">This page moved to Dunong Asenso: <a href="{u}">{u}</a></p></body></html>
"""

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
    urls = [('/', today), ('/krudo/', today), ('/guides/', today), ('/pangako/', '2026-12-23')]
    keep = {g['slug'] for g in GUIDES}
    gdir = os.path.join(ROOT, 'guides')
    for g in GUIDES:
        write('/guides/%s/index.html' % g['slug'], guide_page(g))
        urls.append(('/guides/%s/' % g['slug'], today if '<!--TREND-->' in g['body'] else g['updated']))
        if g.get('en'):
            write(gas_url(g, 'en') + 'index.html', guide_page(g, 'en'))
            urls.append((gas_url(g, 'en'), g['updated']))
    if os.path.isdir(gdir):
        for d in os.listdir(gdir):
            if os.path.isdir(os.path.join(gdir, d)) and d not in keep and d not in {g['tl']['slug'] for g in TGUIDES}:
                print('note: guides/%s is not in tools/guides.py any more' % d)
    write('/guides/index.html', guides_index_lang('tl'))
    write('/en/guides/index.html', guides_index_lang('en'))
    urls.append(('/en/guides/', today))
    tkeep = set()
    for g in TGUIDES:
        for l in ('tl', 'en'):
            u = tg_url(g, l)
            write(u + 'index.html', tguide_page(g, l))
            urls.append((u, g['updated']))
            if l == 'tl': tkeep.add(g['tl']['slug'])
    for old, new in REDIRECTS.items():
        write(old + 'index.html', redirect_page(new))
    for app in APPMOD.APPS + APPMOD.EXTRA_PAGES:
        page = app_page(app)
        write('/%s/index.html' % app['slug'], page)
        urls.append(('/%s/' % app['slug'], today))
        if app.get('en'):  # English twin, linked both ways with hreflang
            write('/en/%s/index.html' % app['slug'], APPMOD.to_english(page, app, SITE))
            urls.append(('/en/%s/' % app['slug'], today))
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
        print('built %d gas guides, %d topic guides x2, %d tools, indexes, 404 (hidden from search: noindex, no sitemap)' % (len(GUIDES), len(TGUIDES), len(APPMOD.APPS)))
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
    import dunong_search  # 🔍 Hanap button in the Dunong bar (skips live apps); search lives at dunong.org/hanap/
    print('search button: %d pages updated' % dunong_search.apply_all(ROOT, 'presyo'))
