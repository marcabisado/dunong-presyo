# Repairs OpenStreetMap routes whose pieces were joined in the wrong order, in osm-routes.json and the packs.
# A few route relations list a piece of road twice or out of place, so the route arrived and then jumped back to a town it had
# passed (PITX to Ormoc: ... Kananga, Ormoc, Catbalogan), and the planner offered the jump as a direct ride at a straight-line fare.
# A jump is a hop of more than JUMP km. Three repairs:
#   tail     everything after the jump was already passed before it: cut it off
#   head     everything up to the jump is passed again later: cut it off
#   turned   the piece before the jump runs backwards (turning it around closes the gap), or the piece after it does: turn it
# Loops are left alone, and so are the packs' other sources (GPS traces and city plans, which are in riding order). The end stop's name (PITX, on a stray point in Pampanga) moves to the real end.
# Usage: python3 -I tools/commute/fixorder.py     (after osm.py or packs.py; then xseg.py, longgaps.py and realkm.py). A second run changes nothing.
import json, math, os, re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data', 'commute')
JUMP = 3.0; SAME = 1.5; PART = 0.25; JOIN = 1.5


def km(a, b):
    return math.hypot((b[0] - a[0]) * 111.195, (b[1] - a[1]) * 111.195 * math.cos(math.radians((a[0] + b[0]) / 2)))


def passed(p, L):
    """Is p within SAME km of the line through the points L? (Points are up to 2 km apart; jumps are not part of the line.)"""
    c = math.cos(math.radians(p[0])) * 111.195; k = 111.195
    for a, b in zip(L, L[1:]):
        if km(a, b) > JUMP: continue
        ax, ay, vx, vy = (a[1] - p[1]) * c, (a[0] - p[0]) * k, (b[1] - a[1]) * c, (b[0] - a[0]) * k; l = vx * vx + vy * vy
        t = max(0, min(1, -(ax * vx + ay * vy) / l)) if l else 0
        if math.hypot(ax + vx * t, ay + vy * t) < SAME: return True
    return any(km(p, q) < SAME for q in L)


def repair(pts):
    """The order to use (indexes into pts), and what was done."""
    ix = list(range(len(pts))); did = []
    for _ in range(4):
        P = [pts[i] for i in ix]; n = len(P); J = [k for k in range(n - 1) if km(P[k], P[k + 1]) > JUMP]; new = None
        for k in J:   # tail: the earliest jump whose rest was all passed before
            t = P[k + 1:]
            if len(t) <= PART * n and k > 1 and all(passed(p, P[:k - 1]) for p in t): new = ix[:k + 1]; did.append(f'tail {len(t)}'); break
        if not new:
            for k in reversed(J):   # head: the latest jump whose beginning is all passed later
                h = P[:k + 1]
                if len(h) <= PART * n and k + 3 < n and all(passed(p, P[k + 2:]) for p in h): new = ix[k + 1:]; did.append(f'head {len(h)}'); break
        if not new:
            for k in J:
                if 1 < k and km(P[k], P[k + 1]) > 10 and km(P[0], P[k + 1]) < JOIN: new = ix[:k + 1][::-1] + ix[k + 1:]; did.append(f'turned first {k + 1}'); break
                if k + 2 < n - 1 and km(P[k], P[k + 1]) > 10 and km(P[k], P[-1]) < JOIN: new = ix[:k + 1] + ix[k + 1:][::-1]; did.append(f'turned last {n - k - 1}'); break
        if not new: break
        ix = new
    return ix, did


def main():
    files = ['osm-routes.json'] + ['packs/%s.json' % k['key'] for k in json.load(open(os.path.join(DATA, 'packs', 'index.json')))['packs']]
    for f in files:
        fn = os.path.join(DATA, f); raw = open(fn, encoding='utf-8').read(); d = json.loads(raw); S = d['stops']; ch = 0
        for r in d['routes']:
            if r[2] == 'ferry' or len(r) > 8 and r[8] != 'osm' or re.search(r'\bloop\b', r[0], re.I) or km(S[r[6][0]], S[r[6][-1]]) < JOIN and len(r[6]) > 8 and not re.search('–|→| to ', r[0]): continue
            ids = r[6]; ix, did = repair([S[i] for i in ids])
            if not did: continue
            new = [ids[i] for i in ix]; ch += 1
            print(f'{r[0]} [{r[2]}] {len(ids)} -> {len(new)} points: ' + ', '.join(did))
            for old, end in ((ids[0], new[0]), (ids[-1], new[-1])):   # the end stop's name goes with the end
                if old != end and len(S[old]) > 3 and len(S[end]) < 4 and old not in new: S[end][2] = S[old][2]; S[end].append(1); S[old][2:] = ['']
            r[6] = new
        if ch: open(fn, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))
        print(f, ch, 'routes repaired')


if __name__ == '__main__': main()
