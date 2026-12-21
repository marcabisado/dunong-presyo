# Compares Commute Mo's trips with Google Maps transit directions and writes a Markdown report.
# Inputs: the --json output of tools/commute/check.py and the output of tools/commute/gmaps.py.
# For each trip it compares Commute Mo's first (fastest) option with Google's options:
#   same       the same trains and the same number of rides as Google's first option (tricycles not counted: Google has none)
#   close      the same trains, one ride more or fewer
#   different  other rides (often still a fair way to go; see the flags)
#   google none / cm none / both none   only one side, or neither, has a transit route
# Flags: "more rides" (2+ rides more than Google's fewest), "slower" (over 1.4x Google's fastest + 10 min),
# "much faster" (under 0.55x Google's fastest: Google lacks a jeep we have, or our times are too hopeful),
# "misses train" (Google's first option takes a train we skip and is no slower), "ferry" (Pasig River Ferry; we have none).
# Usage: python3 -I tools/commute/gcompare.py cm.json google.json compare.md [compare.json]
import json, math, re, sys, collections

RAILG = {'LRT Line 1': 'l1', 'LRT Line 2': 'l2', 'MRT Line 3': 'm3'}
RAILC = {'l1': 'LRT-1', 'l2': 'LRT-2', 'm3': 'MRT-3'}

def mins(s):
    h = re.search(r'(\d+)\s*hr', s or ''); m = re.search(r'(\d+)\s*min', s or '')
    return (int(h.group(1)) * 60 if h else 0) + (int(m.group(1)) if m else 0) if (h or m) else None

def gsum(o):
    legs = [l for l in o['legs'] if l['mode'] != 'Walk']
    rail = [next((v for k, v in RAILG.items() if k in l['line']), 'rail:' + l['line']) for l in legs if l['mode'] in ('Tram', 'Subway', 'Train')]
    icon = lambda l: 'train' if l['mode'] in ('Tram', 'Subway', 'Train') else l['mode'].lower()
    return {'min': mins(o['dur']), 'rides': len(legs), 'rail': rail, 'ferry': any(l['mode'] == 'Ferry' for l in legs),
            'desc': ' › '.join(f"{icon(l)} {l['line']}".strip() for l in legs) or 'walk only', 'fare': o.get('fare')}

def csum(o):
    legs = [l for l in o['legs'] if l['mode'] != 'walk']
    name = lambda l: RAILC.get(l['mode']) or ((l.get('ref') + ' ' if l.get('ref') else '') + (l.get('name') or '')).strip()
    return {'min': o['min'], 'rides': len([l for l in legs if l['mode'] != 'tri']), 'rail': [l['mode'] for l in legs if l['mode'] in RAILC],
            'fare': o['fare'], 'desc': ' › '.join(f"{l['mode']} {name(l)} {l['km']:.0f} km".replace('  ', ' ') for l in legs) or 'walk only'}

def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    return 12742 * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))

def compare(cm, g):
    rows = []
    for r in cm['results']:
        k = f"{r['from']} > {r['to']}"; G = g.get(k, {})
        go = [gsum(o) for o in G.get('opts', []) if o.get('dur')]
        co = [csum(o) for o in r.get('opts', [])]
        row = {'trip': k, 'g': go[:3], 'c': co[:2], 'km': round(hav(r['A'], r['B']), 1) if r.get('A') else None, 'flags': []}
        if not go and not co: row['cat'] = 'both none'
        elif not go: row['cat'] = 'google none'
        elif not co: row['cat'] = 'cm none'
        else:
            g0, c0 = go[0], co[0]
            gbest = min(x['min'] for x in go if x['min']); grides = min(x['rides'] for x in go)
            same_rail = c0['rail'] in [x['rail'] for x in go] or set(c0['rail']) == set(g0['rail'])
            d = abs(c0['rides'] - g0['rides'])
            row['cat'] = 'same' if same_rail and d == 0 else 'close' if same_rail and d <= 1 else 'different'
            if c0['rides'] - grides >= 2: row['flags'].append('more rides')
            if c0['min'] > gbest * 1.4 + 10: row['flags'].append('slower')
            if c0['min'] < gbest * 0.55 - 5: row['flags'].append('much faster')
            if g0['ferry']: row['flags'].append('ferry')
            if set(g0['rail']) - set(c0['rail']) and g0['min'] <= c0['min'] + 5: row['flags'].append('misses train')
            row['ratio'] = round(c0['min'] / gbest, 2)
        rows.append(row)
    return rows

def report(rows):
    cats = collections.Counter(r['cat'] for r in rows); flags = collections.Counter(f for r in rows for f in r['flags'])
    both = [r['ratio'] for r in rows if 'ratio' in r]
    L = ['# Commute Mo vs Google Maps transit', '', f'{len(rows)} trips. Commute Mo\'s fastest option against Google\'s options.', '',
         '| Result | Trips |', '|---|---|'] + [f'| {c} | {n} |' for c, n in cats.most_common()] + ['',
         '| Flag | Trips |', '|---|---|'] + [f'| {c} | {n} |' for c, n in flags.most_common()]
    if both: L += ['', f'Median Commute Mo time ÷ Google\'s fastest: {sorted(both)[len(both) // 2]:.2f} (Google adds timetable waits; we use average waits).']
    def sec(title, sel):
        rs = [r for r in rows if sel(r)]
        if not rs: return
        L.extend(['', f'## {title} ({len(rs)})', ''])
        for r in rs:
            L.append(f"- **{r['trip']}**" + (f" ({', '.join(r['flags'])})" if r['flags'] else '') + (f", {r['km']} km apart" if r['km'] else ''))
            for o in r['g'][:2]: L.append(f"  - Google: {o['min']} min, {o['desc']}" + (f", {o['fare']}" if o['fare'] else ''))
            for o in r['c'][:1]: L.append(f"  - Commute Mo: {o['min']} min, {o['desc']}, ₱{o['fare']:g}")
    sec('Only Google has a route', lambda r: r['cat'] == 'cm none')
    sec('Flagged', lambda r: r['flags'] and r['cat'] not in ('cm none',))
    sec('Different rides, not flagged', lambda r: r['cat'] == 'different' and not r['flags'])
    sec('Neither has a route', lambda r: r['cat'] == 'both none')
    sec('Google has no route', lambda r: r['cat'] == 'google none')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    cm, g = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
    rows = compare(cm, g)
    open(sys.argv[3], 'w').write(report(rows))
    if len(sys.argv) > 4: json.dump(rows, open(sys.argv[4], 'w'), ensure_ascii=False)
    print(report(rows).split('\n## ')[0])
