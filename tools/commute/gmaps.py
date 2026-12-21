# Looks up Google Maps transit directions for every trip the trip checker plans, so Commute Mo can be compared with Google.
# Reads the --json output of tools/commute/check.py (it has each trip's start and end point) and asks Google Maps for
# transit directions leaving at DEPART (Manila wall time, default Tue Dec 22, 2026 10 AM), in headless
# Chrome. Keeps Google's options as shown in the list: duration, rides (mode + line name), the first fare shown.
# Saves as it goes and skips trips already in the output, so a cut-off run can be started again.
# For checking our data only (Dec 2026); nothing from Google is copied into the app's data by this script.
#
# Usage: python3 tools/commute/check.py http://127.0.0.1:8777 report.md --json cm.json
#        python3 -I tools/commute/gmaps.py cm.json google.json        (W=5 workers by default; ~15 min for 646 trips)
#        python3 -I tools/commute/gcompare.py cm.json google.json compare.md
import asyncio, sys, calendar, datetime, json, os, random
from playwright.async_api import async_playwright
DEPART = os.environ.get('DEPART', '2026-12-22T10:00')
EP = calendar.timegm(datetime.datetime.fromisoformat(DEPART).timetuple())  # Google takes local wall time as epoch
src, out = sys.argv[1], sys.argv[2]
W = int(os.environ.get('W', '5'))
trips = [(r['from'], r['to'], r.get('A'), r.get('B')) for r in json.load(open(src))['results']]
done = json.load(open(out)) if os.path.exists(out) else {}
todo = [t for t in trips if f'{t[0]} > {t[1]}' not in done and t[2]]
print(len(todo), 'to do', flush=True)
JS = r'''() => {
 const main = document.querySelector('[role=main]'); if (!main) return {err: 'nomain'};
 const txt = main.innerText;
 const opts = [...main.querySelectorAll('div[data-trip-index].UgZKXd, div.UgZKXd[data-trip-index]')].map(e => {
  const legs = [];
  e.querySelectorAll('.CMnFh > span').forEach(s => {
   const img = s.querySelector('img'); if (!img) return;
   const names = [...s.querySelectorAll('.cukLmd')].map(x => x.textContent.trim()).filter(Boolean);
   legs.push({mode: img.alt, line: names.join(' / ')});
  });
  const t = e.innerText;
  const fare = (t.match(/₱\s?[\d,.]+/) || [null])[0];
  const from = (e.querySelector('.tUEI8e') || {}).innerText || '';
  return {dur: (e.querySelector('.Fk3sm') || {}).innerText || '', times: (e.querySelector('h1') || {}).innerText || '', legs, fare, from: from.trim(), text: t.slice(0, 400)};
 });
 return {opts, none: /can.t find a way|No routes found|Sorry, we could not calculate|not supported/i.test(txt) && !opts.length, blocked: /unusual traffic/i.test(document.body.innerText)};
}'''
async def main():
    q = asyncio.Queue(); [q.put_nowait(t) for t in todo]
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        async def worker(k):
            ctx = await br.new_context(locale='en-US', viewport={'width': 1300, 'height': 900})
            await ctx.route(lambda u: any(h in u for h in ('mt0.google','mt1.google','googleusercontent','googlesyndication','play.google','ogads','/maps/vt')), lambda r: r.abort())
            pg = await ctx.new_page()
            while not q.empty():
                a, b, A, B = q.get_nowait()
                url = f'https://www.google.com/maps/dir/{A[0]:.5f},{A[1]:.5f}/{B[0]:.5f},{B[1]:.5f}/data=!4m6!4m5!2m3!6e0!7e2!8j{EP}!3e3?hl=en'
                r = None
                for attempt in range(2):
                    try:
                        await pg.goto(url, timeout=60000)
                        try: await pg.wait_for_function("document.querySelector('div.UgZKXd[data-trip-index]') || /can.t find a way|No routes found|could not calculate|unusual traffic/i.test((document.querySelector('[role=main]')||document.body).innerText)", timeout=12000)
                        except Exception: pass
                        await pg.wait_for_timeout(800)
                        r = await pg.evaluate(JS)
                        if r.get('opts') or r.get('none') or r.get('blocked'): break
                    except Exception as e: r = {'err': str(e)[:200]}
                if r and r.get('blocked'): print('BLOCKED', flush=True); os._exit(3)
                r['url'] = url
                done[f'{a} > {b}'] = r
                if len(done) % 20 == 0:
                    json.dump(done, open(out, 'w'), ensure_ascii=False); print(len(done), flush=True)
                await asyncio.sleep(random.uniform(0.5, 1.5))
        await asyncio.gather(*[worker(k) for k in range(W)])
        await br.close()
    json.dump(done, open(out, 'w'), ensure_ascii=False); print('done', len(done))
asyncio.run(main())
