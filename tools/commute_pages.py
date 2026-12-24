"""Commute Mo guide pages: one page per popular trip, a list of those trips, and a fare guide.
Numbers come from data/commute/trips.json, which tools/commute/trips.py makes by running the real planner.
Every page is Tagalog with English in data-en, and gets an English twin at /en/... (see apps.to_english)."""
import json, os, re
from urllib.parse import urlencode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODE = {'jeep': ('jeep', 'jeepney'), 'bus': ('bus', 'bus'), 'uv': ('UV Express', 'UV Express'), 'p2p': ('P2P bus', 'P2P bus'),
        'prov': ('provincial bus', 'provincial bus'), 'tri': ('tricycle', 'tricycle'), 'walk': ('lakad', 'walk'),
        'l1': ('LRT-1', 'LRT-1'), 'l2': ('LRT-2', 'LRT-2'), 'm3': ('MRT-3', 'MRT-3')}
CHIP = {'l1': 'LRT-1', 'l2': 'LRT-2', 'm3': 'MRT-3', 'jeep': 'Jeep', 'bus': 'Bus', 'uv': 'UV Express', 'p2p': 'P2P', 'prov': 'Provincial bus', 'tri': 'Tricycle'}


def short(name):
    return re.split(r' \(|, ', name)[0]


def peso(x):
    return '₱' + (('%d' % x) if float(x).is_integer() else ('%.2f' % x))


def mins(m):
    m = max(5, int(round(m / 5.0)) * 5)
    if m < 60:
        return ('%d min' % m, '%d min' % m)
    h, r = divmod(m, 60)
    return ('%d oras%s' % (h, ' %d min' % r if r else ''), '%d hr%s' % (h, ' %d min' % r if r else ''))


def build(T, esc, rules_html, checked, checked_en):
    data = json.load(open(os.path.join(ROOT, 'data/commute/trips.json'), encoding='utf-8'))
    trips = data['trips']
    pages = []

    def place(n):
        if n.startswith('near '):
            return ('malapit sa ' + n[5:], n)
        return (n, n)

    def kind(l):
        if l['line'] == 'CR':
            return ('EDSA Carousel', 'EDSA Carousel')
        if l['mode'] == 'jeep':
            return {'mod': ('modern jeep', 'modern jeepney'), 'trad': ('tradisyonal na jeep', 'traditional jeepney')}.get(l['jt'], ('jeep', 'jeepney'))
        if l['mode'] == 'bus' and l['fare'] == 0:
            return ('libreng city bus', 'free city bus')
        return MODE[l['mode']]

    def ride(l, k):
        # "jeep 3113 papuntang EDSA Shaw": only the end the ride is heading to, as the app labels it. A route's own name lists
        # both ends, so it is used only when the planner can't tell the direction.
        ref = ' ' + l['ref'] if l['ref'] else ''
        if l.get('head'):
            return ('%s%s papuntang %s' % (k[0], ref, l['head']), '%s%s to %s' % (k[1], ref, l['head']))
        return tuple('%s%s (%s)' % (x, ref, l['name']) for x in k)

    def step(l):
        a, b = place(l['from']), place(l['to'])
        t = mins(l['min'])
        if l['mode'] == 'walk':
            m = max(50, int(round(l['km'] * 1000 / 50.0)) * 50)
            return T('Maglakad papunta sa <b>%s</b> (mga %d m, %s)' % (esc(b[0]), m, t[0]), 'Walk to <b>%s</b> (about %d m, %s)' % (esc(b[1]), m, t[1]))
        if l['mode'] == 'tri':
            return T('Mag-tricycle papunta sa <b>%s</b> (mga %.1f km, %s, %s, tantiya)' % (esc(b[0]), l['km'], t[0], peso(l['fare'])),
                     'Take a tricycle to <b>%s</b> (about %.1f km, %s, %s, estimated)' % (esc(b[1]), l['km'], t[1], peso(l['fare'])))
        k = kind(l)
        if l['mode'] in ('l1', 'l2', 'm3') or l['line'] == 'CR':
            n = l['n'] or 1
            return T('Sumakay ng <b>%s</b> mula %s hanggang <b>%s</b> (%d istasyon, %s, %s)' % (k[0], esc(a[0]), esc(b[0]), n, t[0], peso(l['fare'])),
                     'Take the <b>%s</b> from %s to <b>%s</b> (%d stop%s, %s, %s)' % (k[1], esc(a[1]), esc(b[1]), n, '' if n == 1 else 's', t[1], peso(l['fare'])))
        nm = ride(l, k)
        fare = peso(l['fare']) if l['fare'] else T('libre', 'free')
        old = T(' Nasa 2015 na listahan lang ito; tingnan ang signboard.', ' Only in the 2015 route list; check the signboard.') if l['src'] == '2015' else ''
        return T('Sumakay ng <b>%s</b> sa %s, bumaba sa <b>%s</b> (%.1f km, %s, %s).' % (esc(nm[0]), esc(a[0]), esc(b[0]), l['km'], t[0], fare),
                 'Take the <b>%s</b> at %s and get off at <b>%s</b> (%.1f km, %s, %s).' % (esc(nm[1]), esc(a[1]), esc(b[1]), l['km'], t[1], fare)) + old

    def chips(tr):
        rides = [l for l in tr['legs'] if l['mode'] != 'walk']
        return ' › '.join(('Carousel' if l['line'] == 'CR' else CHIP[l['mode']]) for l in rides) or T('lakad', 'walk')

    def traffic(tr):
        tot = {k: sum(l['tr'][k] for l in tr['legs']) for k in ('light', 'mod', 'heavy')}
        lab = [('light', 'Light na trapiko', 'Light traffic'), ('mod', 'Katamtamang trapiko', 'Moderate traffic'), ('heavy', 'Mabigat na trapiko', 'Heavy traffic')]
        return '<table class="kv"><tbody>' + ''.join('<tr><th>%s</th><td>%s</td></tr>' % (T(a, b), T(*mins(tot[k]))) for k, a, b in lab) + '</tbody></table>', tot

    def open_link(t):
        return '/commute/?' + urlencode({'from': t['from'], 'to': t['to']})

    def related(cur):
        items = [t for t in trips if t['slug'] != cur][:12]
        return '<ul class="cm-links">' + ''.join('<li><a href="/commute/ruta/%s/">%s</a></li>' % (t['slug'], T('%s papuntang %s' % (esc(short(t['from'])), esc(short(t['to']))), '%s to %s' % (esc(short(t['from'])), esc(short(t['to']))))) for t in items) + '</ul>'

    def crumbs(items):
        return '<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': 'https://presyo.dunong.org' + u} for i, (n, u) in enumerate(items)]}, ensure_ascii=False) + '</script>'

    srcs = [('OpenStreetMap contributors (ODbL), routes in the Philippines', 'https://www.openstreetmap.org/copyright'),
            ('SunStar, LTFRB sets new PUV rates effective Sept 28, 2026', 'https://www.sunstar.com.ph/manila/ltfrb-sets-new-puv-rates-effective-sept-28'),
            ('Manila Bulletin, MRT-3 and LRT-2 50% fare discount starting March 23, 2026', 'https://mb.com.ph/2026/03/19/mrt-3-lrt-2-to-implement-50-fare-discount-starting-march-23')]
    note = '<p class="tiny">' + T('Tantiya mula sa Commute Mo (Disyembre 2026), gamit ang opisyal na pamasahe ng LTFRB at ng mga tren, at average na bilis na tantiya namin. Hindi ito app ng DOTr o LTFRB; ang pamasaheng nakapaskil sa sasakyan ang masusunod.',
                                  'Estimates from Commute Mo (December 2026), using official LTFRB and train fares and average speeds we estimated. This is not a DOTr or LTFRB app; the fare posted in the vehicle prevails.', 'span') + '</p>'

    for t in trips:
        a, b = short(t['from']), short(t['to'])
        f = t['trips'][0]
        cheap = min(t['trips'], key=lambda x: x['fare'])
        # the trip shown in full is the planner's pick; it is called the fastest only when the app calls it that (tagFast in assets/commute.js)
        quick = 'fast' in f['tags']
        tm = mins(f['min'])
        ttable, tot = traffic(f)
        def via(o):
            r = [ride(l, (CHIP[l['mode']],) * 2) for l in o['legs'] if l['name']]
            return T(*(esc(' › '.join(x[i] for x in r)) for i in (0, 1))) if r else ''
        others = ''.join('<li><b>%s · %s</b> · %s%s%s</li>' % (T(*mins(o['min'])), peso(o['fare']) if o['fare'] else T('libre', 'free'), esc(chips(o)),
                         ((' · ' + T('pinakamabilis', 'fastest')) if 'fast' in o['tags'] else '') + ((' · ' + T('pinakamura', 'cheapest')) if 'cheap' in o['tags'] else ''), ('<br><small>%s</small>' % via(o)) if via(o) else '') for o in t['trips'][1:])
        main = (
            '<section class="card tool"><h2 class="sh">' + (T('Pinakamabilis na paraan', 'Fastest way') if quick else T('Mungkahing paraan', 'Suggested way')) + '</h2>'
            '<p class="out"><span class="big"><b>' + T(*tm) + ' · ' + (peso(f['fare']) if f['fare'] else T('libre', 'free')) + '</b></span><br>' + esc(chips(f)) + '</p>'
            '<ol class="bsteps">' + ''.join('<li>%s</li>' % step(l) for l in f['legs']) + '<li>' + T('Nasa <b>%s</b> ka na.' % esc(t['to']), 'You have arrived at <b>%s</b>.' % esc(t['to'])) + '</li></ol>'
            '<h3>' + T('Oras ng biyahe ayon sa trapiko', 'Travel time by traffic') + '</h3>' + ttable +
            '<p class="row"><a class="btn" href="' + esc(open_link(t)) + '">' + T('Buksan sa Commute Mo', 'Open in Commute Mo') + '</a></p></section>'
            + (('<section class="card tool"><h2 class="sh">' + T('Iba pang paraan', 'Other ways to go') + '</h2><ul class="cm-links">' + others + '</ul>'
                '<p class="tiny">' + T('Buksan sa Commute Mo para makita ang bawat sakay ng mga ito sa mapa.', 'Open in Commute Mo to see every ride of these on the map.', 'span') + '</p></section>') if others else '')
            + '<section class="card tool"><h2 class="sh">' + T('Pamasahe', 'Fare') + '</h2><p>'
            + T(('Regular: <b>%s</b> sa ' + ('pinakamabilis' if quick else 'mungkahing paraan') + ', <b>%s</b> sa pinakamura. Estudyante, senior o PWD: mula <b>%s</b>. Beep card ang pamasahe sa tren.') % (peso(f['fare']), peso(cheap['fare']), peso(t['discFare'] if t['discFare'] is not None else cheap['fare'])),
                ('Regular: <b>%s</b> for the ' + ('fastest' if quick else 'suggested way') + ', <b>%s</b> for the cheapest. Students, seniors and PWDs: from <b>%s</b>. Train fares are for a beep card.') % (peso(f['fare']), peso(cheap['fare']), peso(t['discFare'] if t['discFare'] is not None else cheap['fare'])))
            + '</p><p><a href="/commute/pamasahe/">' + T('Tingnan ang lahat ng pamasahe ›', 'See all fares ›') + '</a></p></section>'
            + note + '<h2 class="sh">' + T('Iba pang ruta', 'More trips') + '</h2>' + related(t['slug'])
            + '<p><a href="/commute/ruta/">' + T('Lahat ng sikat na ruta ›', 'All popular trips ›') + '</a> · <a href="/commute/">Commute Mo ›</a></p>')
        lead_tl = (('Pinakamabilis' if quick else 'Mungkahi') + ': %s at %s sa %s. Pinakamura: %s. Sa mabigat na trapiko, mga %s.') % (tm[0], peso(f['fare']), chips(f), peso(cheap['fare']), mins(tot['heavy'])[0])
        lead_en = (('Fastest' if quick else 'Suggested') + ': %s and %s by %s. Cheapest: %s. In heavy traffic, about %s.') % (tm[1], peso(f['fare']), chips(f), peso(cheap['fare']), mins(tot['heavy'])[1])
        pages.append(dict(
            slug='commute/ruta/' + t['slug'], icon='🚌', topic='commute', en=True,
            title=('%s papuntang %s: commute, pamasahe at oras ng biyahe' % (a, b), '%s to %s commute: route, fare and travel time' % (a, b)),
            desc=('Paano mag-commute mula %s papuntang %s. %s' % (a, b, lead_tl), 'How to commute from %s to %s. %s' % (a, b, lead_en)),
            h1=('%s papuntang %s' % (a, b), '%s to %s' % (a, b)),
            lead=(lead_tl, lead_en), main=main, sources=srcs, css=CSS,
            ld=crumbs([('Dunong Presyo', '/'), ('Commute Mo', '/commute/'), ('Mga ruta', '/commute/ruta/'), ('%s papuntang %s' % (a, b), '/commute/ruta/%s/' % t['slug'])])))

    # list of trips
    mm = [t for t in trips if not any(k in t['to'] + t['from'] for k in ('Bulacan', 'Pampanga', 'Cavite', 'Laguna'))]
    pv = [t for t in trips if t not in mm]
    def lst(ts):
        return '<ul class="cm-links">' + ''.join('<li><a href="/commute/ruta/%s/">%s</a> · %s · %s</li>' % (
            t['slug'], T('%s papuntang %s' % (esc(short(t['from'])), esc(short(t['to']))), '%s to %s' % (esc(short(t['from'])), esc(short(t['to'])))),
            T(*mins(t['trips'][0]['min'])), peso(min(x['fare'] for x in t['trips']))) for t in ts) + '</ul>'
    pages.append(dict(
        slug='commute/ruta', icon='🚌', topic='commute', en=True,
        title=('Mga sikat na ruta: paano mag-commute at magkano ang pamasahe', 'Popular commutes: how to get there and what the fare is'),
        desc=('Ruta, pamasahe at oras ng biyahe para sa mga sikat na commute sa Metro Manila, Bulacan, Pampanga, Cavite at Laguna.',
              'Routes, fares and travel times for popular commutes in Metro Manila, Bulacan, Pampanga, Cavite and Laguna.'),
        h1=('Mga sikat na ruta', 'Popular commutes'),
        lead=('Oras ng biyahe at pinakamurang pamasahe para sa mga karaniwang biyahe. Para sa ibang lugar, gamitin ang Commute Mo.',
              'Travel time and cheapest fare for common trips. For anywhere else, use Commute Mo.'),
        main='<h2 class="sh">Metro Manila</h2>' + lst(mm) + '<h2 class="sh">' + T('Papunta at mula sa probinsya', 'To and from the provinces') + '</h2>' + lst(pv)
             + '<p class="row"><a class="btn" href="/commute/">' + T('Buksan ang Commute Mo', 'Open Commute Mo') + '</a></p>' + note,
        sources=srcs, css=CSS,
        ld=crumbs([('Dunong Presyo', '/'), ('Commute Mo', '/commute/'), ('Mga ruta', '/commute/ruta/')])))

    # fare guide
    F = data['fares']
    def ftable(rows, unit='km', est=False):
        return ('<div class="cm-scroll"><table class="kv"><thead><tr><th>%s</th><th>Regular</th><th>%s</th></tr></thead><tbody>' % (
            T('Layo', 'Distance'), T('Estudyante, senior, PWD', 'Student, senior, PWD'))
            + ''.join('<tr><td>%s %s</td><td>%s</td><td>%s</td></tr>' % (k, unit, peso(r), peso(d)) for k, r, d in rows) + '</tbody></table></div>'
            + ('<p class="tiny">' + T('Tantiya lang; bawat lungsod ang nagtatakda.', 'Estimate only; each city sets its own.', 'span') + '</p>' if est else ''))
    sec = lambda tl, en, body: '<section class="card tool"><h2 class="sh">' + T(tl, en) + '</h2>' + body + '</section>'
    main = (
        sec('Mga patakaran sa pamasahe', 'Fare rules', '<div class="cm-scroll"><table class="kv cm-rules"><thead><tr><th>' + T('Sakay', 'Ride') + '</th><th>' + T('Pamasahe', 'Fare rule') + '</th><th>Status</th></tr></thead><tbody>' + rules_html + '</tbody></table></div>')
        + sec('Tradisyonal na jeep', 'Traditional jeepney', ftable(F['jeep_trad']))
        + sec('Modern jeep', 'Modern jeepney', ftable(F['jeep_mod']))
        + sec('City bus (aircon) at EDSA Carousel', 'City bus (aircon) and EDSA Carousel', ftable(F['bus']))
        + sec('UV Express', 'UV Express', ftable(F['uv']))
        + sec('Provincial bus (aircon)', 'Provincial bus (aircon)', ftable(F['prov']))
        + sec('Tricycle', 'Tricycle', ftable(F['tri'], est=True))
        + sec('LRT at MRT', 'LRT and MRT', '<table class="kv"><tbody>'
              + '<tr><th>LRT-1</th><td>' + T('₱20 hanggang ₱52 sa beep (Fernando Poe Jr. hanggang Dr. Santos); single journey ₱20 hanggang ₱55. 50% off para sa estudyante, senior at PWD.', '₱20 to ₱52 on beep (Fernando Poe Jr. to Dr. Santos); single journey ₱20 to ₱55. 50% off for students, seniors and PWDs.') + '</td></tr>'
              + '<tr><th>LRT-2</th><td>' + T('₱7 hanggang ₱16.50 sa beep, ₱8 hanggang ₱18 single journey (50% off para sa lahat mula March 23, 2026).', '₱7 to ₱16.50 on beep, ₱8 to ₱18 single journey (50% off for everyone since March 23, 2026).') + '</td></tr>'
              + '<tr><th>MRT-3</th><td>' + T('₱6 hanggang ₱14 (50% off para sa lahat mula March 23, 2026).', '₱6 to ₱14 (50% off for everyone since March 23, 2026).') + '</td></tr>'
              + '</tbody></table>')
        + '<p class="row"><a class="btn" href="/commute/">' + T('Kuwentahin ang pamasahe sa Commute Mo', 'Work out your fare in Commute Mo') + '</a></p>'
        + note + '<h2 class="sh">' + T('Mga sikat na ruta', 'Popular commutes') + '</h2>' + related(''))
    pages.append(dict(
        slug='commute/pamasahe', icon='🚌', topic='commute', en=True,
        title=('Pamasahe 2026: jeep, bus, UV Express, LRT at MRT', 'Fares 2026: jeepney, bus, UV Express, LRT and MRT'),
        desc=('Magkano ang pamasahe sa jeep, modern jeep, bus, UV Express, provincial bus, LRT at MRT ngayong 2026, ayon sa layo, at ang discount ng estudyante, senior at PWD.',
              'How much jeepney, modern jeep, bus, UV Express, provincial bus, LRT and MRT fares are in 2026 by distance, and the student, senior and PWD discount.'),
        h1=('Pamasahe 2026', 'Fares 2026'),
        lead=('Ang opisyal na pamasahe mula Setyembre 28, 2026 (LTFRB), at ang pamasahe sa LRT at MRT, ayon sa layo ng biyahe.',
              'Official fares since September 28, 2026 (LTFRB), and LRT and MRT fares, by trip distance.'),
        main=main, sources=srcs + [('LRTA, tickets and fares', 'https://www.lrta.gov.ph/tickets-and-fares/'), ('Philstar, DOTr approves LRT-1 fare increase (Feb 2025)', 'https://www.philstar.com/nation/2025/02/19/2422547/dotr-approves-lrt-1-fare-increase')],
        css=CSS, ld=crumbs([('Dunong Presyo', '/'), ('Commute Mo', '/commute/'), ('Pamasahe', '/commute/pamasahe/')])))

    links = ('<section class="card tool"><h2 class="sh">' + T('Mga sikat na ruta at pamasahe', 'Popular trips and fares') + '</h2>' + related('')
             + '<p><a href="/commute/ruta/">' + T('Lahat ng sikat na ruta ›', 'All popular trips ›') + '</a> · <a href="/commute/pamasahe/">' + T('Pamasahe 2026 ›', 'Fares 2026 ›') + '</a></p></section>')
    return pages, links


CSS = """ul.cm-links{margin:8px 0;padding-left:1.2em}ul.cm-links li{margin:6px 0}.cm-scroll{overflow-x:auto}table.kv thead th{width:auto}
.bsteps li{margin:8px 0}.out .big{font-size:24px}
"""
