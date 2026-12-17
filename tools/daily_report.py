"""Krudo daily summary: new price reports from the last 24 hours, plus what waits on the moderator.

Posts the summary as a comment on one GitHub issue ("Krudo daily report") that is assigned to the owner,
so GitHub emails it to them. Nothing is posted on a day with nothing new.

  python3 tools/daily_report.py                  # in GitHub Actions (needs MOD_KEY, GITHUB_TOKEN, GITHUB_REPOSITORY)
  python3 tools/daily_report.py --api URL --dry-run   # print the summary only
  python3 tools/daily_report.py --test           # post even if nothing is new, to check the email

Only data that is already public on the map (station, fuel, price, time) goes into the issue, because the repo is public.
Held, flagged and new-station items are counted, not listed: the moderator page has the details.
On Monday and Tuesday evenings it also reminds the owner to enter the week's announced price change (the weekly adjustment)
on the moderator page, if it isn't there yet, and posts even if nothing else is new.
"""
import json, os, sys, time, urllib.request, datetime

API = 'https://presyo-api.dunong.org'
SITE = 'https://presyo.dunong.org'
OWNER = 'marcabisado'
TITLE = 'Krudo daily report'
args = sys.argv[1:]
if '--api' in args: API = args[args.index('--api') + 1]
DRY = '--dry-run' in args
TEST = '--test' in args   # post even on a quiet day, to check that the email arrives
MANILA = datetime.timezone(datetime.timedelta(hours=8))


def get(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'krudo-daily', **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def gh(method, path, body=None):
    req = urllib.request.Request('https://api.github.com/repos/%s%s' % (os.environ['GITHUB_REPOSITORY'], path),
                                 data=json.dumps(body).encode() if body is not None else None, method=method,
                                 headers={'Authorization': 'Bearer ' + os.environ['GITHUB_TOKEN'], 'Accept': 'application/vnd.github+json',
                                          'User-Agent': 'krudo-daily', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def city_name(c):
    return {'paranaque': 'Parañaque', 'las-pinas': 'Las Piñas'}.get(c, c.replace('-', ' ').title())


def hhmm(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, MANILA).strftime('%b %d, %I:%M %p').replace(' 0', ' ')


now = time.time() * 1000
since = now - 24 * 3600 * 1000
mod = get(API + '/api/mod', {'Authorization': 'Bearer ' + os.environ['MOD_KEY']})
held = len(mod.get('held') or [])
flagged = len([r for r in (mod.get('flagged') or []) if r.get('status') != 'deleted'])
pending = len(mod.get('pending') or [])

new = []
for c in mod.get('cities') or []:
    b = get(API + '/api/board?city=' + c['city'])
    for s in b['stations']:
        for fuel, p in (s.get('p') or {}).items():
            if p.get('first', 0) > since:
                new.append((p['first'], s['name'] + (', ' + s['street'] if s.get('street') else ''), city_name(c['city']), fuel, p.get('reported', p['price']), p.get('held')))
new.sort(reverse=True)

today = datetime.datetime.fromtimestamp(now / 1000, MANILA).strftime('%B %d, %Y').replace(' 0', ' ')
lines = ['**%s** (last 24 hours)' % today, '']
if new:
    lines.append('%d new price report%s:' % (len(new), '' if len(new) == 1 else 's'))
    for at, name, city, fuel, price, h in new[:40]:
        lines.append('- %s (%s): %s ₱%.2f, %s%s' % (name, city, fuel, price, hhmm(at), ', waiting for a check' if h else ''))
    if len(new) > 40: lines.append('- and %d more on the map' % (len(new) - 40))
else:
    lines.append('No new price reports.')
waits = []
if held: waits.append('%d report%s held for checking' % (held, '' if held == 1 else 's'))
if flagged: waits.append('%d flagged report%s' % (flagged, '' if flagged == 1 else 's'))
if pending: waits.append('%d new station%s to approve' % (pending, '' if pending == 1 else 's'))
if waits: lines += ['', 'Waiting for you on the moderator page: ' + ', '.join(waits) + '. ' + SITE + '/mod/']
# weekly adjustment reminder: Monday (announcement day) and Tuesday (change day), Manila time
remind = False
if datetime.datetime.fromtimestamp(now / 1000, MANILA).weekday() in (0, 1) or '--remind' in args:
    try:
        adj = get(API + '/api/adjust')
        remind = not any(a.get('week') == adj.get('next') for a in adj.get('adjust') or [])
    except Exception as e:
        print('could not read the weekly adjustment:', e)
    if remind:
        lines += ['', "Reminder: this week's price change (effective Tuesday %s) isn't on Krudo yet. When the oil companies' announcement is out, "
                  'enter the gasoline, diesel and kerosene change under "Lingguhang adjustment" on the moderator page, and older reports will show as estimates: %s/mod/' % (adj.get('next'), SITE)]
lines += ['', 'Map: ' + SITE + '/krudo/', '', '@' + OWNER]
text = '\n'.join(lines)
print(text)

if TEST:
    text = 'Test: this is how the daily Krudo summary arrives.\n\n' + text
elif not new and not waits and not remind:
    print('\nNothing new; no email today.')
    sys.exit(0)
if DRY:
    sys.exit(0)

issues = gh('GET', '/issues?state=open&per_page=100')
issue = next((i for i in issues if i['title'] == TITLE and 'pull_request' not in i), None)
if not issue:
    issue = gh('POST', '/issues', {'title': TITLE, 'assignees': [OWNER],
                                   'body': 'A summary of new Krudo price reports is added here each evening (8 PM Manila time), only on days with something new. GitHub emails each one to the assignee.'})
    print('made issue #%d' % issue['number'])
c = gh('POST', '/issues/%d/comments' % issue['number'], {'body': text})
print('posted', c['html_url'])
