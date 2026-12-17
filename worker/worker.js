/* Krudo (Dunong Presyo) — station price reports. Cloudflare Worker + D1 (+ R2 for optional photos and backups).
   Made by Dunong (https://dunong.org). Free to use and share; keep the visible "Made by Dunong" credit.

   Anyone can report a station's price with no account. A report counts fully once it is backed:
   a second phone reports the same price, someone taps "Tama ito", a photo of the price board, a trusted
   reporter code, or the moderator. Prices far from last week's DOE range wait as "Hinihintay ang kumpirmasyon".

   Bindings:  DB (D1 "presyo"), IMG (R2 "presyo-photos", optional), BACKUP (R2 "presyo-backup", optional)
   Secrets:   MOD_KEY (moderator page), BACKUP_KEY (backups), TURNSTILE_SECRET (optional), SALT (optional; scrambles addresses)
   Variables: SITE (default https://presyo.dunong.org), HOLD_MARGIN (pesos outside the DOE range before a hold; default 3)
   Cron:      0 19 * * *  (3 AM Manila) → backup, deletes photos older than 30 days, clears old limit counters.

   Routes
     GET  /api/health
     GET  /api/adjust                        the last 8 weekly adjustments and the coming Tuesday's date
     GET  /api/board?city=paranaque          stations with each fuel's latest report (cached 60 s)
     POST /api/reports                       {station, prices: [{fuel, price}...], nick?, code?, token?}  → {id, status, confirmed, results: [{fuel, id, status, confirmed?}], skipped}
                                             (the older {station, fuel, price} still works)
     POST /api/reports/:id/confirm           {token?}         "Tama ito": same price, from another phone
     POST /api/reports/:id/flag              {reason, token?} "Mali ang presyo"; 3 phones hide it until the moderator looks
     PUT  /api/reports/:id/photo             JPEG bytes, from the same phone within 30 minutes of the report; covers every fuel of that report
     POST /api/stations/suggest              {city, name, brand, street, note, token?}
     GET  /img/:key                          a report photo
     GET  /api/promos                        fuel brands' promos that haven't ended (Manila date), cached 5 minutes
   Every write sends the phone's random id in the X-Device header (kept on the phone; the Worker stores only a scrambled form).
   Moderator (Authorization: Bearer MOD_KEY)
     GET  /api/mod                           held and flagged reports, new stations, reporter codes, bans, totals
     POST /api/mod/report/:id                {action: approve|hide|delete|ban|unflag, all?}  all: every fuel sent in the same report
     POST /api/mod/station/:id               {action: approve|hide|delete|edit, name?, brand?, street?, lat?, lng?}
     POST /api/mod/stations/import           {city, stations: [{id, name, brand, street, lat, lng}]}
     POST /api/mod/codes                     {name, city}     → {code}
     POST /api/mod/codes/:code               {active: 0|1}
     POST /api/mod/unban/:dev
     GET  /api/mod/promos                    every promo, ended and hidden ones too
     POST /api/mod/promos                    {id?, brand, kind, title, what, who, area, start, end, until, src, srcname, checked}  add or edit
     POST /api/mod/promo/:id                 {action: hide|show|delete}
     POST /api/mod/promos/import             {promos: [...]}  from data/promos.json; never brings back an edited or deleted one
     POST /api/mod/adjust                    {week: 'YYYY-MM-DD' (the Tuesday), gasoline, diesel, kerosene, note?, eff?}  the week's announced change
     POST /api/mod/adjust/:week              {action: 'delete'}
   Weekly adjustment: oil companies announce each Monday how much prices move on Tuesday (usually 6 AM).
   Once the moderator enters it, the board shows older reports moved by that amount, marked as an estimate (est),
   until a driver reports or confirms the price again. Nothing in the reports table changes, so a wrong entry is undone by fixing it.
   Backups (Authorization: Bearer BACKUP_KEY): GET /api/backup, POST /api/backup/run
*/

const DEFAULT_SITE = 'https://presyo.dunong.org';
const ORIGINS = ['https://presyo.dunong.org', 'http://localhost:8788', 'http://127.0.0.1:8788'];
const FUELS = ['RON 100', 'RON 97', 'RON 95', 'RON 91', 'Diesel', 'Diesel Plus', 'Kerosene'];
const DOE_BRANDS = ['Petron', 'Shell', 'Caltex', 'Phoenix', 'Unioil', 'Seaoil', 'PTT', 'Total', 'Flying V'];
const CITIES = ['makati', 'paranaque', 'caloocan', 'quezon-city', 'taguig', 'manila', 'pasig', 'marikina', 'valenzuela', 'navotas', 'pasay', 'muntinlupa', 'mandaluyong', 'san-juan', 'las-pinas', 'malabon', 'pateros'];
/* Mobile carriers put many phones behind one address, so the address limit is loose; the phone limit and Turnstile do the real work. */
const H = 3600e3, DAY = 24 * H;
const MIN_PRICE = 30, MAX_PRICE = 200;
const SAME_PRICE_WINDOW = 2 * H, PER_STATION_FUEL = 3 * H, BOARD_DAYS = 14;
const PER_DEVICE_DAY = 15, PER_IP_DAY = 200, SUGGEST_PER_IP_DAY = 10, FLAGS_TO_HIDE = 3;
const MAX_IMG = 700000, PHOTO_WINDOW = 30 * 60e3, PHOTO_KEEP = 30 * DAY, BOARD_TTL = 60;

const SCHEMA = [
  `CREATE TABLE IF NOT EXISTS stations (id TEXT PRIMARY KEY, city TEXT NOT NULL, name TEXT NOT NULL, brand TEXT, street TEXT, lat REAL, lng REAL,
     status TEXT DEFAULT 'active', source TEXT, note TEXT, created INTEGER, updated INTEGER)`,
  `CREATE INDEX IF NOT EXISTS stations_city ON stations (city, status)`,
  `CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, station TEXT NOT NULL, city TEXT NOT NULL, fuel TEXT NOT NULL, price REAL NOT NULL,
     nick TEXT, code TEXT, dev TEXT, ipd TEXT, status TEXT DEFAULT 'ok', why TEXT, confirms INTEGER DEFAULT 0, flags INTEGER DEFAULT 0,
     photo TEXT, created INTEGER, last_confirm INTEGER)`,
  `CREATE INDEX IF NOT EXISTS reports_board ON reports (city, created)`,
  `CREATE INDEX IF NOT EXISTS reports_sf ON reports (station, fuel, created)`,
  `CREATE INDEX IF NOT EXISTS reports_dev ON reports (dev, created)`,
  `CREATE INDEX IF NOT EXISTS reports_status ON reports (status)`,
  `CREATE TABLE IF NOT EXISTS confirms (report INTEGER NOT NULL, dev TEXT NOT NULL, ipd TEXT, created INTEGER, PRIMARY KEY (report, dev))`,
  `CREATE INDEX IF NOT EXISTS confirms_dev ON confirms (dev, created)`,
  `CREATE TABLE IF NOT EXISTS flags (report INTEGER NOT NULL, dev TEXT NOT NULL, reason TEXT, created INTEGER, PRIMARY KEY (report, dev))`,
  `CREATE TABLE IF NOT EXISTS codes (code TEXT PRIMARY KEY, name TEXT, city TEXT, active INTEGER DEFAULT 1, n INTEGER DEFAULT 0, created INTEGER, last_used INTEGER)`,
  `CREATE TABLE IF NOT EXISTS bans (dev TEXT PRIMARY KEY, why TEXT, created INTEGER)`,
  `CREATE TABLE IF NOT EXISTS promos (id TEXT PRIMARY KEY, brand TEXT NOT NULL, kind TEXT NOT NULL, title TEXT NOT NULL, what TEXT, who TEXT, area TEXT,
     start TEXT, end TEXT, until TEXT, src TEXT, srcname TEXT, checked TEXT, status TEXT DEFAULT 'active', created INTEGER, updated INTEGER)`,
  `CREATE TABLE IF NOT EXISTS rate (key TEXT NOT NULL, day TEXT NOT NULL, kind TEXT NOT NULL, n INTEGER, PRIMARY KEY (key, day, kind))`,
  `CREATE TABLE IF NOT EXISTS adjust (week TEXT PRIMARY KEY, eff INTEGER NOT NULL, gasoline REAL, diesel REAL, kerosene REAL, note TEXT, created INTEGER, updated INTEGER)`,
];
let schemaReady = false;
async function ensureSchema(db) {
  if (schemaReady) return;
  await db.batch(SCHEMA.map(q => db.prepare(q)));
  schemaReady = true;
}

/* ---------------- helpers ---------------- */
function cors(req) {
  const o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': ORIGINS.includes(o) ? o : ORIGINS[0], 'Access-Control-Allow-Methods': 'GET,POST,PUT,OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type,Authorization,X-Device', 'Access-Control-Max-Age': '86400', 'Vary': 'Origin' };
}
const json = (req, data, status = 200, extra = {}) => new Response(JSON.stringify(data), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...cors(req), ...extra } });
const fail = (req, error, status = 400) => json(req, { error }, status);
async function sha(s) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2, '0')).join(''); }
function rand(n = 18) { const a = new Uint8Array(n); crypto.getRandomValues(a); return btoa(String.fromCharCode(...a)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
const str = (v, max = 200) => (v == null ? '' : String(v)).replace(/[\u0000-\u001F\u007F]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
const ipOf = req => req.headers.get('CF-Connecting-IP') || '0';
const today = () => new Date().toISOString().slice(0, 10);
const site = env => (env.SITE || DEFAULT_SITE).replace(/\/$/, '');
async function readJSON(req) { try { return await req.json(); } catch (e) { return null; } }
const salt = env => env.SALT || env.MOD_KEY || 'presyo';

/* The phone's random id and the internet address are never stored as they are.
   dev: hash of the phone's id (stable, so limits and bans work); ipd: hash of the address with today's date (changes daily). */
async function who(req, env) {
  const raw = str(req.headers.get('X-Device'), 64).replace(/[^a-f0-9]/gi, '');
  const ipd = (await sha('ip:' + salt(env) + ':' + today() + ':' + ipOf(req))).slice(0, 24);
  const dev = raw.length >= 16 ? (await sha('dev:' + salt(env) + ':' + raw)).slice(0, 24) : 'ip-' + ipd;
  return { dev, ipd };
}

async function rateHit(db, key, kind, limit) {
  const r = await db.prepare('INSERT INTO rate (key, day, kind, n) VALUES (?, ?, ?, 1) ON CONFLICT (key, day, kind) DO UPDATE SET n = n + 1 RETURNING n').bind(key, today(), kind).first();
  return (r && r.n) > limit;
}
/* Turnstile: returns { ok, codes }. The codes (e.g. timeout-or-duplicate for an old or reused token) go back to the page,
   which gets a fresh token and sends once more, and into the Worker log for the moderator. */
async function turnstile(env, req, token) {
  if (!env.TURNSTILE_SECRET) return { ok: true };
  if (!token) return { ok: false, codes: ['missing-input-response'] };
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ secret: env.TURNSTILE_SECRET, response: token, remoteip: ipOf(req) }) });
    const j = await r.json();
    if (!j.success) console.log('turnstile failed', JSON.stringify({ codes: j['error-codes'], host: j.hostname || '' }));
    return { ok: !!j.success, codes: j['error-codes'] || [] };
  } catch (e) { console.log('turnstile error', String(e)); return { ok: false, codes: ['internal-error'] }; }
}
const botFail = (req, t) => json(req, { error: 'Hindi pumasa ang bot check. Subukan ulit.', bot: (t.codes || []).join(',') || 'unknown', retry: true }, 403);
function authed(req, secret) {
  if (!secret) return false;
  const h = req.headers.get('Authorization') || '';
  const t = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (t.length !== secret.length) return false;
  let d = 0; for (let i = 0; i < t.length; i++) d |= t.charCodeAt(i) ^ secret.charCodeAt(i);
  return d === 0;
}

/* Last week's DOE range from the site's own data file (cached for an hour). */
let doeCache = null, doeAt = 0;
async function doe(env) {
  if (doeCache && Date.now() - doeAt < H) return doeCache;
  try {
    const r = await fetch(site(env) + '/data/doe/latest.json', { cf: { cacheTtl: 3600 } });
    if (r.ok) { doeCache = await r.json(); doeAt = Date.now(); }
  } catch (e) {}
  return doeCache;
}
function doeRange(d, city, brand, fuel) {
  if (!d) return null;
  const row = d.cities && d.cities[city] && d.cities[city].rows && d.cities[city].rows[fuel];
  const b = DOE_BRANDS.includes(brand) ? brand : 'Independent';
  if (row && row.brands && row.brands[b]) return { range: row.brands[b], what: b + ' sa ' + d.cities[city].name };
  if (row && row.range) return { range: row.range, what: 'lahat ng brand sa ' + d.cities[city].name };
  const n = d.ncr && d.ncr[fuel];
  if (n && n.range) return { range: n.range, what: 'buong Metro Manila' };
  return null;
}

/* ---------------- weekly adjustment ---------------- */
const GROUP = { 'RON 100': 'gasoline', 'RON 97': 'gasoline', 'RON 95': 'gasoline', 'RON 91': 'gasoline', 'Diesel': 'diesel', 'Diesel Plus': 'diesel', 'Kerosene': 'kerosene' };
const MAX_ADJ = 25, ADJ_KEEP = 8;
/* Tuesday 6 AM Manila of the given date = 22:00 UTC the day before */
const weekEff = week => Date.parse(week + 'T06:00:00+08:00');
/* DOE monitors early in its week (Mon to Thu), after that week's Tuesday change, so only changes after that Tuesday move its range */
const doeBase = week => { const t = weekEff(week), dow = new Date(t + 8 * 3600e3).getUTCDay(); return t + ((2 - dow + 7) % 7) * 864e5; };
async function adjustments(env) {
  return (await env.DB.prepare('SELECT week, eff, gasoline, diesel, kerosene, note FROM adjust ORDER BY week DESC LIMIT ?').bind(ADJ_KEEP).all()).results;
}
/* total announced change for this fuel between time `from` (a report's last check) and now */
function adjSince(adj, fuel, from, now) {
  const g = GROUP[fuel]; let t = 0;
  for (const a of adj) if (a.eff > from && a.eff <= now && a[g] != null) t += a[g];
  return Math.round(t * 100) / 100;
}
/* last week's DOE range moved by the changes announced after that DOE week's Tuesday */
function doeRangeNow(d, adj, city, brand, fuel) {
  const r = doeRange(d, city, brand, fuel);
  if (!r || !d || !d.week || !adj.length) return r;
  const t = adjSince(adj, fuel, doeBase(d.week), Date.now());
  if (!t) return r;
  return { range: [Math.round((r.range[0] + t) * 100) / 100, Math.round((r.range[1] + t) * 100) / 100], what: r.what + ', kasama ang lingguhang adjustment ' + (t > 0 ? '+' : '') + t.toFixed(2) };
}

async function purgeBoard(req, city) {
  try { await caches.default.delete(new Request(new URL('/api/board?city=' + city, req.url).toString())); } catch (e) {}
}

/* ---------------- public ---------------- */
async function board(req, env, url, ctx) {
  const city = str(url.searchParams.get('city'), 30);
  if (!CITIES.includes(city)) return fail(req, 'Hindi kilala ang lungsod.');
  const cacheKey = new Request(new URL('/api/board?city=' + city, req.url).toString());
  const hit = await caches.default.match(cacheKey);
  if (hit) { const r = new Response(hit.body, hit); Object.entries(cors(req)).forEach(([k, v]) => r.headers.set(k, v)); return r; }
  const st = await env.DB.prepare("SELECT id, name, brand, street, lat, lng FROM stations WHERE city = ? AND status = 'active' ORDER BY name").bind(city).all();
  const since = Date.now() - BOARD_DAYS * DAY;
  /* newest visible report per station and fuel */
  const rp = await env.DB.prepare(`SELECT r.id, r.station, r.fuel, r.price, r.nick, r.code, r.status, r.confirms, r.photo, r.created, r.last_confirm
     FROM reports r JOIN (SELECT station, fuel, MAX(created) AS mc FROM reports WHERE city = ? AND created > ? AND status IN ('ok','held') GROUP BY station, fuel) m
     ON r.station = m.station AND r.fuel = m.fuel AND r.created = m.mc WHERE r.city = ? AND r.status IN ('ok','held')`).bind(city, since, city).all();
  const adj = await adjustments(env), now = Date.now();
  const by = {};
  for (const r of rp.results) {
    const at = Math.max(r.created, r.last_confirm || 0);
    const x = { id: r.id, price: r.price, at, first: r.created, confirms: r.confirms,
      held: r.status === 'held', trusted: !!r.code, photo: r.photo || null, nick: r.nick || '' };
    /* the price the driver saw, moved by the changes announced since: an estimate until someone reports again */
    const t = adjSince(adj, r.fuel, at, now);
    if (t) { x.reported = r.price; x.adj = t; x.price = Math.round((r.price + t) * 100) / 100; x.est = true; }
    (by[r.station] = by[r.station] || {})[r.fuel] = x;
  }
  const data = { city, updated: now, photos: !!env.IMG, adjust: adj.filter(a => a.eff <= now).map(a => ({ week: a.week, eff: a.eff, gasoline: a.gasoline, diesel: a.diesel, kerosene: a.kerosene })),
    stations: st.results.map(s => ({ ...s, p: by[s.id] || {} })) };
  const res = json(req, data, 200, { 'Cache-Control': 'public, max-age=' + BOARD_TTL });
  ctx.waitUntil(caches.default.put(cacheKey, new Response(JSON.stringify(data), { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=' + BOARD_TTL } })));
  return res;
}

async function limits(env, w, kind) {
  const db = env.DB;
  if (await db.prepare('SELECT 1 FROM bans WHERE dev = ? OR dev = ?').bind(w.dev, w.ipd).first()) return 'Hindi na makapag-report mula sa phone na ito.';
  if (await rateHit(db, w.ipd, kind + '-ip', PER_IP_DAY)) return 'Marami nang report mula sa internet connection na ito ngayong araw. Bukas ulit.';
  if (await rateHit(db, w.dev, kind + '-dev', PER_DEVICE_DAY)) return 'Hanggang ' + PER_DEVICE_DAY + ' report lang bawat phone kada araw. Salamat sa tulong!';
  return '';
}
async function recentSame(env, w, station, fuel) {
  const since = Date.now() - PER_STATION_FUEL;
  const a = await env.DB.prepare('SELECT 1 FROM reports WHERE dev = ? AND station = ? AND fuel = ? AND created > ?').bind(w.dev, station, fuel, since).first();
  if (a) return true;
  return !!(await env.DB.prepare('SELECT 1 FROM confirms c JOIN reports r ON r.id = c.report WHERE c.dev = ? AND r.station = ? AND r.fuel = ? AND c.created > ?').bind(w.dev, station, fuel, since).first());
}

async function addConfirm(env, r, w) {
  const now = Date.now();
  const ins = await env.DB.prepare('INSERT OR IGNORE INTO confirms (report, dev, ipd, created) VALUES (?, ?, ?, ?)').bind(r.id, w.dev, w.ipd, now).run();
  if (!ins.meta.changes) return false;
  /* a held report is backed by a second phone, unless the moderator hid it */
  await env.DB.prepare("UPDATE reports SET confirms = confirms + 1, last_confirm = ?, status = CASE WHEN status = 'held' THEN 'ok' ELSE status END, why = CASE WHEN status = 'held' THEN 'kinumpirma' ELSE why END WHERE id = ?").bind(now, r.id).run();
  return true;
}

/* One report can carry the prices of several fuels at the station, as one list: {station, prices: [{fuel, price}, ...]}.
   The older form {station, fuel, price} still works. Each fuel is saved as its own row (so it is confirmed, flagged,
   held and moderated by itself); the rows of one report share the same phone, station and time. One bot check and
   one count against the phone's daily limit cover the whole report. */
const MAX_FUELS = FUELS.length;
function priceList(b) {
  const raw = Array.isArray(b.prices) ? b.prices : [{ fuel: b.fuel, price: b.price }];
  if (!raw.length) return { error: 'Ilagay kahit isang presyo.' };
  if (raw.length > MAX_FUELS) return { error: 'Sobra ang dami ng presyo sa isang report.' };
  const out = [], seen = {};
  for (const x of raw) {
    const fuel = str(x && x.fuel, 20), price = Math.round(Number(x && x.price) * 100) / 100;
    if (!FUELS.includes(fuel)) return { error: 'Piliin ang klase ng gas.' };
    if (seen[fuel]) return { error: 'Dalawang beses ang ' + fuel + ' sa report.' };
    if (!(price >= MIN_PRICE && price <= MAX_PRICE)) return { error: 'Ang presyo ay dapat nasa ₱' + MIN_PRICE + ' hanggang ₱' + MAX_PRICE + ' kada litro (' + fuel + ').' };
    seen[fuel] = 1; out.push({ fuel, price });
  }
  return { list: out };
}

async function report(req, env) {
  const b = await readJSON(req);
  if (!b) return fail(req, 'Walang laman ang report.');
  const station = str(b.station, 60);
  const pl = priceList(b);
  if (pl.error) return fail(req, pl.error);
  const st = await env.DB.prepare("SELECT id, city, brand, name FROM stations WHERE id = ? AND status = 'active'").bind(station).first();
  if (!st) return fail(req, 'Hindi makita ang station.');
  { const t = await turnstile(env, req, b.token); if (!t.ok) return botFail(req, t); }
  const w = await who(req, env);
  const lim = await limits(env, w, 'rep'); if (lim) return fail(req, lim, 429);
  /* a fuel this phone already reported or confirmed here in the last 3 hours is skipped; the rest still go in */
  const todo = [], skipped = [];
  for (const x of pl.list) (await recentSame(env, w, st.id, x.fuel) ? skipped : todo).push(x);
  if (!todo.length) return fail(req, 'Naka-report ka na sa station na ito para sa ' + skipped.map(x => x.fuel).join(', ') + ' sa nakaraang 3 oras. Salamat!', 429);
  const now = Date.now();
  let code = '';
  if (b.code) {
    const c = await env.DB.prepare('SELECT code FROM codes WHERE code = ? AND active = 1').bind(str(b.code, 40)).first();
    if (c) code = c.code;
  }
  const d = code ? null : doeRangeNow.bind(null, await doe(env), await adjustments(env));
  const margin = Number(env.HOLD_MARGIN || 3);
  const nick = str(b.nick, 30), results = [];
  let saved = 0;
  for (const x of todo) {
    /* the same price from another phone within 2 hours is a confirmation, not a new report */
    const same = await env.DB.prepare("SELECT id, dev FROM reports WHERE station = ? AND fuel = ? AND price = ? AND created > ? AND status IN ('ok','held') ORDER BY created DESC LIMIT 1").bind(st.id, x.fuel, x.price, now - SAME_PRICE_WINDOW).first();
    if (same && same.dev !== w.dev) {
      await addConfirm(env, same, w);
      results.push({ fuel: x.fuel, id: same.id, status: 'ok', confirmed: true });
      continue;
    }
    let status = 'ok', why = code ? 'reporter' : '';
    if (d) {
      const r = d(st.city, st.brand, x.fuel);
      if (r && (x.price < r.range[0] - margin || x.price > r.range[1] + margin)) { status = 'held'; why = 'Malayo sa DOE range (' + r.range[0] + '–' + r.range[1] + ', ' + r.what + ')'; }
    }
    const r = await env.DB.prepare('INSERT INTO reports (station, city, fuel, price, nick, code, dev, ipd, status, why, created) VALUES (?,?,?,?,?,?,?,?,?,?,?) RETURNING id')
      .bind(st.id, st.city, x.fuel, x.price, nick, code, w.dev, w.ipd, status, why, now).first();
    results.push({ fuel: x.fuel, id: r.id, status });
    saved++;
  }
  if (code && saved) await env.DB.prepare('UPDATE codes SET n = n + ?, last_used = ? WHERE code = ?').bind(saved, now, code).run();
  await purgeBoard(req, st.city);
  /* the first fields keep the older one-fuel answer: id (the first new report, for the photo), status and confirmed */
  const own = results.find(x => !x.confirmed);
  return json(req, { id: (own || results[0]).id, status: results.some(x => x.status === 'held') ? 'held' : 'ok', confirmed: !own, trusted: !!code,
    results, skipped: skipped.map(x => x.fuel) });
}

async function confirm(req, env, id) {
  const b = (await readJSON(req)) || {};
  const r = await env.DB.prepare("SELECT id, station, city, fuel, dev, status, created, last_confirm FROM reports WHERE id = ? AND status IN ('ok','held')").bind(id).first();
  if (!r) return fail(req, 'Hindi makita ang report.', 404);
  /* "Tama ito" means the same price the driver saw; after a weekly change the shown price is only an estimate, so ask for a fresh report */
  if (adjSince(await adjustments(env), r.fuel, Math.max(r.created, r.last_confirm || 0), Date.now())) return fail(req, 'Tantiya lang ang presyong ito dahil nagbago ang presyo ngayong linggo. Pakireport na lang ang presyong nakita mo.', 409);
  { const t = await turnstile(env, req, b.token); if (!t.ok) return botFail(req, t); }
  const w = await who(req, env);
  if (r.dev === w.dev) return fail(req, 'Ikaw ang nag-report nito, kaya ibang phone ang kailangang kumumpirma.');
  const lim = await limits(env, w, 'rep'); if (lim) return fail(req, lim, 429);
  if (await recentSame(env, w, r.station, r.fuel)) return fail(req, 'Nakapag-report o kumpirma ka na rito sa nakaraang 3 oras. Salamat!', 429);
  await addConfirm(env, r, w);
  await purgeBoard(req, r.city);
  return json(req, { ok: true });
}

async function flag(req, env, id) {
  const b = (await readJSON(req)) || {};
  const r = await env.DB.prepare("SELECT id, city, dev FROM reports WHERE id = ? AND status IN ('ok','held')").bind(id).first();
  if (!r) return fail(req, 'Hindi makita ang report.', 404);
  { const t = await turnstile(env, req, b.token); if (!t.ok) return botFail(req, t); }
  const w = await who(req, env);
  if (await rateHit(env.DB, w.ipd, 'flag-ip', PER_IP_DAY)) return fail(req, 'Marami nang flag mula sa connection na ito ngayong araw.', 429);
  const ins = await env.DB.prepare('INSERT OR IGNORE INTO flags (report, dev, reason, created) VALUES (?, ?, ?, ?)').bind(id, w.dev, str(b.reason, 200), Date.now()).run();
  if (ins.meta.changes) {
    await env.DB.prepare("UPDATE reports SET flags = flags + 1, status = CASE WHEN flags + 1 >= ? THEN 'hidden' ELSE status END, why = CASE WHEN flags + 1 >= ? THEN 'flagged' ELSE why END WHERE id = ?").bind(FLAGS_TO_HIDE, FLAGS_TO_HIDE, id).run();
    await purgeBoard(req, r.city);
  }
  return json(req, { ok: true });
}

async function photo(req, env, id) {
  if (!env.IMG) return fail(req, 'Hindi pa bukas ang pag-upload ng larawan.', 503);
  const w = await who(req, env);
  const r = await env.DB.prepare('SELECT id, city, dev, station, created, photo, status FROM reports WHERE id = ?').bind(id).first();
  if (!r || r.dev !== w.dev) return fail(req, 'Ang nag-report lang ang puwedeng maglagay ng larawan.', 403);
  if (Date.now() - r.created > PHOTO_WINDOW) return fail(req, 'Lumampas na ang 30 minuto para sa larawan.');
  if (r.photo) return fail(req, 'May larawan na ang report na ito.');
  const buf = await req.arrayBuffer();
  if (!buf.byteLength || buf.byteLength > MAX_IMG) return fail(req, 'Masyadong malaki ang larawan.');
  const u = new Uint8Array(buf);
  if (!(u[0] === 0xFF && u[1] === 0xD8)) return fail(req, 'JPEG lang ang tinatanggap.');
  const key = 'r/' + id + '-' + rand(9) + '.jpg';
  await env.IMG.put(key, buf, { httpMetadata: { contentType: 'image/jpeg', cacheControl: 'public, max-age=86400' } });
  /* a photo of the price board backs a held report; the moderator still sees it. One photo covers every fuel sent in the same report. */
  await env.DB.prepare("UPDATE reports SET photo = ?, status = CASE WHEN status = 'held' THEN 'ok' ELSE status END, why = CASE WHEN status = 'held' THEN 'may larawan' ELSE why END WHERE dev = ? AND station = ? AND created = ? AND photo IS NULL AND status != 'deleted'").bind(key, r.dev, r.station, r.created).run();
  await purgeBoard(req, r.city);
  return json(req, { ok: true, photo: key });
}

async function suggest(req, env) {
  const b = await readJSON(req);
  if (!b) return fail(req, 'Walang laman.');
  const city = str(b.city, 30), name = str(b.name, 80), street = str(b.street, 120), brand = str(b.brand, 30), note = str(b.note, 300);
  if (!CITIES.includes(city)) return fail(req, 'Hindi kilala ang lungsod.');
  if (name.length < 3 || street.length < 3) return fail(req, 'Ilagay ang pangalan at kalye ng station.');
  { const t = await turnstile(env, req, b.token); if (!t.ok) return botFail(req, t); }
  const w = await who(req, env);
  if (await rateHit(env.DB, w.ipd, 'suggest', SUGGEST_PER_IP_DAY)) return fail(req, 'Marami nang mungkahi mula sa connection na ito ngayong araw.', 429);
  const now = Date.now();
  await env.DB.prepare("INSERT INTO stations (id, city, name, brand, street, status, source, note, created, updated) VALUES (?,?,?,?,?,'pending','user',?,?,?)")
    .bind('u-' + rand(8), city, name, brand || 'Independent', street, note, now, now).run();
  return json(req, { ok: true });
}

/* ---------------- moderator ---------------- */
async function modList(req, env) {
  const db = env.DB, d = await doe(env), adj = await adjustments(env);
  const held = (await db.prepare(`SELECT r.*, s.name AS sname, s.brand, s.street FROM reports r JOIN stations s ON s.id = r.station WHERE r.status = 'held' ORDER BY r.created DESC LIMIT 200`).all()).results;
  const flagged = (await db.prepare(`SELECT r.*, s.name AS sname, s.brand, s.street, (SELECT GROUP_CONCAT(reason, ' | ') FROM flags f WHERE f.report = r.id) AS reasons
     FROM reports r JOIN stations s ON s.id = r.station WHERE r.flags > 0 AND r.status != 'deleted' ORDER BY r.status = 'hidden' DESC, r.created DESC LIMIT 200`).all()).results;
  const pending = (await db.prepare("SELECT * FROM stations WHERE status = 'pending' ORDER BY created DESC LIMIT 200").all()).results;
  const codes = (await db.prepare('SELECT * FROM codes ORDER BY created DESC').all()).results;
  const bans = (await db.prepare('SELECT * FROM bans ORDER BY created DESC LIMIT 200').all()).results;
  const photos = (await db.prepare(`SELECT r.id, r.price, r.fuel, r.photo, r.created, s.name AS sname FROM reports r JOIN stations s ON s.id = r.station WHERE r.photo IS NOT NULL AND r.created > ? ORDER BY r.created DESC LIMIT 60`).bind(Date.now() - 7 * DAY).all()).results;
  const week = Date.now() - 7 * DAY;
  const cities = (await db.prepare(`SELECT s.city, COUNT(DISTINCT s.id) AS stations,
     (SELECT COUNT(DISTINCT r.station) FROM reports r WHERE r.city = s.city AND r.created > ? AND r.status = 'ok') AS fresh,
     (SELECT COUNT(*) FROM reports r WHERE r.city = s.city AND r.created > ?) AS reports
     FROM stations s WHERE s.status = 'active' GROUP BY s.city`).bind(week, week).all()).results;
  for (const r of held) r.doe = doeRangeNow(d, adj, r.city, r.brand, r.fuel);
  return json(req, { held, flagged, pending, codes, bans, photos, cities, doeWeek: d && d.label, adjust: adj, nextWeek: nextTuesday() });
}

async function modReport(req, env, id) {
  const b = (await readJSON(req)) || {};
  const r = await env.DB.prepare('SELECT * FROM reports WHERE id = ?').bind(id).first();
  if (!r) return fail(req, 'Wala na ang report.', 404);
  const a = b.action;
  if (!['approve', 'hide', 'unflag', 'delete', 'ban'].includes(a)) return fail(req, 'Hindi kilalang action.');
  /* all: every fuel sent in the same report (same phone, station and time) */
  const rows = b.all ? (await env.DB.prepare("SELECT * FROM reports WHERE dev = ? AND station = ? AND created = ? AND status != 'deleted'").bind(r.dev, r.station, r.created).all()).results : [r];
  if (!rows.length) rows.push(r);
  const gone = new Set();
  for (const x of rows) {
    if (a === 'approve') await env.DB.prepare("UPDATE reports SET status = 'ok', why = 'moderator' WHERE id = ?").bind(x.id).run();
    else if (a === 'hide') await env.DB.prepare("UPDATE reports SET status = 'hidden', why = 'moderator' WHERE id = ?").bind(x.id).run();
    else if (a === 'unflag') { await env.DB.prepare('DELETE FROM flags WHERE report = ?').bind(x.id).run(); await env.DB.prepare("UPDATE reports SET flags = 0, status = CASE WHEN status = 'hidden' THEN 'ok' ELSE status END WHERE id = ?").bind(x.id).run(); }
    else {
      await env.DB.prepare("UPDATE reports SET status = 'deleted', photo = NULL WHERE id = ?").bind(x.id).run();
      if (x.photo) gone.add(x.photo);
    }
  }
  /* a photo shared by other fuels of the report stays until none of them uses it */
  for (const key of gone) if (env.IMG && !(await env.DB.prepare('SELECT 1 FROM reports WHERE photo = ?').bind(key).first())) await env.IMG.delete(key);
  if (a === 'ban' && r.dev) {
    await env.DB.prepare('INSERT OR REPLACE INTO bans (dev, why, created) VALUES (?, ?, ?)').bind(r.dev, str(b.why || 'report ' + id, 200), Date.now()).run();
    /* that phone's other recent reports go too */
    await env.DB.prepare("UPDATE reports SET status = 'hidden', why = 'banned' WHERE dev = ? AND created > ? AND status IN ('ok','held')").bind(r.dev, Date.now() - 30 * DAY).run();
  }
  await purgeBoard(req, r.city);
  return json(req, { ok: true, n: rows.length });
}

function num(v) { const n = Number(v); return isFinite(n) && v !== '' && v != null ? n : null; }

async function modStation(req, env, id) {
  const b = (await readJSON(req)) || {};
  const s = await env.DB.prepare('SELECT * FROM stations WHERE id = ?').bind(id).first();
  if (!s) return fail(req, 'Wala ang station.', 404);
  const now = Date.now(), a = b.action;
  if (a === 'approve') await env.DB.prepare("UPDATE stations SET status = 'active', updated = ? WHERE id = ?").bind(now, id).run();
  else if (a === 'hide') await env.DB.prepare("UPDATE stations SET status = 'hidden', updated = ? WHERE id = ?").bind(now, id).run();
  else if (a === 'delete') await env.DB.prepare('DELETE FROM stations WHERE id = ?').bind(id).run();
  else if (a === 'edit') {
    await env.DB.prepare('UPDATE stations SET name = ?, brand = ?, street = ?, lat = ?, lng = ?, updated = ? WHERE id = ?')
      .bind(str(b.name, 80) || s.name, str(b.brand, 30) || s.brand, str(b.street, 120), num(b.lat) ?? s.lat, num(b.lng) ?? s.lng, now, id).run();
  } else return fail(req, 'Hindi kilalang action.');
  await purgeBoard(req, s.city);
  return json(req, { ok: true });
}

async function modImport(req, env) {
  const b = (await readJSON(req)) || {};
  const city = str(b.city, 30);
  if (!CITIES.includes(city) || !Array.isArray(b.stations)) return fail(req, 'Kailangan ang city at stations.');
  const now = Date.now();
  let added = 0;
  for (const s of b.stations.slice(0, 600)) {
    const id = str(s.id, 60);
    if (!/^[a-z0-9-]{3,60}$/.test(id) || !str(s.name)) continue;
    const r = await env.DB.prepare("INSERT OR IGNORE INTO stations (id, city, name, brand, street, lat, lng, status, source, created, updated) VALUES (?,?,?,?,?,?,?,'active',?,?,?)")
      .bind(id, city, str(s.name, 80), str(s.brand, 30) || 'Independent', str(s.street, 120), num(s.lat), num(s.lng), str(s.source, 10) || 'osm', now, now).run();
    added += r.meta.changes;
  }
  await purgeBoard(req, city);
  return json(req, { ok: true, added });
}

/* the coming Tuesday (or today, if today is Tuesday), Manila date */
function nextTuesday() {
  const m = new Date(Date.now() + 8 * H);
  m.setUTCDate(m.getUTCDate() + ((2 - m.getUTCDay() + 7) % 7));
  return m.toISOString().slice(0, 10);
}
async function purgeAll(req) { for (const c of CITIES) await purgeBoard(req, c); }
async function modAdjust(req, env, week) {
  const b = (await readJSON(req)) || {}, now = Date.now();
  if (week) {
    if (b.action !== 'delete') return fail(req, 'Hindi kilalang action.');
    await env.DB.prepare('DELETE FROM adjust WHERE week = ?').bind(week).run();
    await purgeAll(req);
    return json(req, { ok: true });
  }
  week = str(b.week, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(week) || isNaN(weekEff(week))) return fail(req, 'Ilagay ang petsa ng Martes (YYYY-MM-DD).');
  const v = {};
  for (const g of ['gasoline', 'diesel', 'kerosene']) {
    const raw = b[g];
    if (raw === '' || raw == null) { v[g] = null; continue; }
    const n = Math.round(Number(raw) * 100) / 100;
    if (!isFinite(n) || Math.abs(n) > MAX_ADJ) return fail(req, 'Ang adjustment ay dapat nasa -' + MAX_ADJ + ' hanggang +' + MAX_ADJ + ' piso kada litro.');
    v[g] = n;
  }
  if (v.gasoline == null && v.diesel == null && v.kerosene == null) return fail(req, 'Ilagay kahit isang adjustment (0 kung walang galaw).');
  /* usually 6 AM that Tuesday; a different start time may be given in eff (ms), within 2 days of it */
  let eff = weekEff(week);
  if (b.eff != null && b.eff !== '') { const e = Number(b.eff); if (!isFinite(e) || Math.abs(e - eff) > 2 * DAY) return fail(req, 'Mali ang oras ng adjustment.'); eff = e; }
  if (eff > now + 8 * DAY) return fail(req, 'Masyadong malayo pa ang petsang iyan.');
  await env.DB.prepare(`INSERT INTO adjust (week, eff, gasoline, diesel, kerosene, note, created, updated) VALUES (?,?,?,?,?,?,?,?)
     ON CONFLICT (week) DO UPDATE SET eff = excluded.eff, gasoline = excluded.gasoline, diesel = excluded.diesel, kerosene = excluded.kerosene, note = excluded.note, updated = excluded.updated`)
    .bind(week, eff, v.gasoline, v.diesel, v.kerosene, str(b.note, 300), now, now).run();
  await purgeAll(req);
  return json(req, { ok: true, week, eff, ...v });
}

async function modCode(req, env, code) {
  const b = (await readJSON(req)) || {};
  if (code) {
    await env.DB.prepare('UPDATE codes SET active = ? WHERE code = ?').bind(b.active ? 1 : 0, code).run();
    return json(req, { ok: true });
  }
  const name = str(b.name, 60), city = str(b.city, 30) || 'paranaque';
  if (!name) return fail(req, 'Ilagay ang pangalan ng reporter.');
  const c = rand(9);
  await env.DB.prepare('INSERT INTO codes (code, name, city, active, created) VALUES (?, ?, ?, 1, ?)').bind(c, name, city, Date.now()).run();
  return json(req, { ok: true, code: c, link: site(env) + '/krudo/?r=' + c });
}

/* ---------------- promos ---------------- */
/* Brands' published promos (discounts, raffles, free PMS, points...). Only the moderator adds or edits them, each with
   the official page it came from. A promo drops off the public list the day after its end date, Manila time. */
const PROMO_KINDS = ['discount', 'card', 'raffle', 'service', 'freebie', 'points', 'other'];
const PROMO_TTL = 300;
function manilaToday() { return new Date(Date.now() + 8 * H).toISOString().slice(0, 10); }
function isDate(v) { return typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v) && !isNaN(Date.parse(v + 'T00:00:00Z')); }
function cleanPromo(b) {
  const o = {
    id: str(b.id, 60).toLowerCase(), brand: str(b.brand, 30), kind: str(b.kind, 12), title: str(b.title, 120), what: str(b.what, 500),
    who: str(b.who, 700), area: str(b.area, 200), start: b.start || null, end: b.end || null, until: str(b.until, 80),
    src: str(b.src, 400), srcname: str(b.srcname, 120), checked: b.checked || null,
  };
  if (!o.brand || !o.title) return { error: 'Ilagay ang brand at pangalan ng promo.' };
  if (!PROMO_KINDS.includes(o.kind)) return { error: 'Hindi kilala ang uri ng promo.' };
  for (const k of ['start', 'end', 'checked']) if (o[k] !== null && !isDate(o[k])) return { error: 'Mali ang petsa (' + k + '). Gamitin ang YYYY-MM-DD.' };
  if (o.start && o.end && o.end < o.start) return { error: 'Mas maaga ang end kaysa start.' };
  if (!/^https:\/\/[^\s"'<>]+$/.test(o.src)) return { error: 'Kailangan ang link ng opisyal na source (https://...).' };
  if (o.id && !/^[a-z0-9-]{3,60}$/.test(o.id)) return { error: 'Mali ang id.' };
  if (!o.end && !o.until) o.until = 'Tuloy-tuloy';
  return { o };
}
async function purgePromos(req) {
  try { await caches.default.delete(new Request(new URL('/api/promos', req.url).toString())); } catch (e) {}
}
async function promos(req, env, ctx) {
  const cacheKey = new Request(new URL('/api/promos', req.url).toString());
  const today = manilaToday();
  const hit = await caches.default.match(cacheKey);
  if (hit) { const j = await hit.json(); if (j.today === today) return json(req, j, 200, { 'Cache-Control': 'public, max-age=' + PROMO_TTL }); }
  const rows = (await env.DB.prepare(`SELECT id, brand, kind, title, what, who, area, start, end, until, src, srcname, checked FROM promos
     WHERE status = 'active' AND (end IS NULL OR end >= ?) ORDER BY (end IS NULL), end, brand, title`).bind(today).all()).results;
  const data = { today, updated: Date.now(), promos: rows };
  ctx.waitUntil(caches.default.put(cacheKey, new Response(JSON.stringify(data), { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=' + PROMO_TTL } })));
  return json(req, data, 200, { 'Cache-Control': 'public, max-age=' + PROMO_TTL });
}
async function modPromos(req, env) {
  const rows = (await env.DB.prepare("SELECT * FROM promos WHERE status != 'deleted' ORDER BY (end IS NULL), end DESC, brand, title").all()).results;
  return json(req, { today: manilaToday(), promos: rows });
}
async function modPromoSave(req, env) {
  const c = cleanPromo((await readJSON(req)) || {});
  if (c.error) return fail(req, c.error);
  const o = c.o, now = Date.now();
  if (!o.checked) o.checked = manilaToday();
  if (o.id) {
    const was = await env.DB.prepare('SELECT id FROM promos WHERE id = ?').bind(o.id).first();
    if (!was) return fail(req, 'Wala ang promo.', 404);
    await env.DB.prepare('UPDATE promos SET brand=?, kind=?, title=?, what=?, who=?, area=?, start=?, end=?, until=?, src=?, srcname=?, checked=?, updated=? WHERE id=?')
      .bind(o.brand, o.kind, o.title, o.what, o.who, o.area, o.start, o.end, o.until, o.src, o.srcname, o.checked, now, o.id).run();
  } else {
    o.id = (o.brand + '-' + o.title).toLowerCase().normalize('NFD').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 44) + '-' + rand(4).toLowerCase().replace(/[^a-z0-9]/g, 'x');
    await env.DB.prepare("INSERT INTO promos (id, brand, kind, title, what, who, area, start, end, until, src, srcname, checked, status, created, updated) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?)")
      .bind(o.id, o.brand, o.kind, o.title, o.what, o.who, o.area, o.start, o.end, o.until, o.src, o.srcname, o.checked, now, now).run();
  }
  await purgePromos(req);
  return json(req, { ok: true, id: o.id });
}
async function modPromoAction(req, env, id) {
  const b = (await readJSON(req)) || {};
  const st = { hide: 'hidden', show: 'active', delete: 'deleted' }[b.action];
  if (!st) return fail(req, 'Hindi kilalang action.');
  const r = await env.DB.prepare('UPDATE promos SET status = ?, updated = ? WHERE id = ?').bind(st, Date.now(), id).run();
  if (!r.meta.changes) return fail(req, 'Wala ang promo.', 404);
  await purgePromos(req);
  return json(req, { ok: true });
}
async function modPromoImport(req, env) {
  const b = (await readJSON(req)) || {};
  if (!Array.isArray(b.promos)) return fail(req, 'Kailangan ang promos.');
  const now = Date.now();
  let added = 0; const bad = [];
  for (const x of b.promos.slice(0, 300)) {
    const c = cleanPromo(x);
    if (c.error || !c.o.id) { bad.push((x && x.id) + ': ' + (c.error || 'walang id')); continue; }
    const o = c.o;
    const r = await env.DB.prepare("INSERT OR IGNORE INTO promos (id, brand, kind, title, what, who, area, start, end, until, src, srcname, checked, status, created, updated) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,'active',?,?)")
      .bind(o.id, o.brand, o.kind, o.title, o.what, o.who, o.area, o.start, o.end, o.until, o.src, o.srcname, o.checked || manilaToday(), now, now).run();
    added += r.meta.changes;
  }
  await purgePromos(req);
  return json(req, { ok: true, added, bad });
}

/* ---------------- backups and cleanup ---------------- */
const TABLES = ['stations', 'reports', 'confirms', 'flags', 'codes', 'bans', 'adjust', 'promos'];
async function backup(env) {
  if (!env.BACKUP) return { ok: false, error: 'no BACKUP bucket' };
  const stamp = new Date().toISOString().replace(/[-:]/g, '').slice(0, 13);  /* YYYYMMDDTHHMM */
  const prefix = 'backups/' + stamp.slice(0, 8) + '/' + stamp.slice(9) + '/';
  const counts = {};
  for (const t of TABLES) {
    const rows = (await env.DB.prepare('SELECT * FROM ' + t).all()).results;
    counts[t] = rows.length;
    await env.BACKUP.put(prefix + t + '.jsonl', rows.map(r => JSON.stringify(r)).join('\n'));
  }
  /* keep the last 35 runs */
  const list = await env.BACKUP.list({ prefix: 'backups/' });
  const runs = [...new Set(list.objects.map(o => o.key.split('/').slice(0, 3).join('/')))].sort();
  for (const run of runs.slice(0, Math.max(0, runs.length - 35))) for (const o of list.objects.filter(o => o.key.startsWith(run + '/'))) await env.BACKUP.delete(o.key);
  return { ok: true, prefix, counts };
}
async function cleanup(env) {
  const old = await env.DB.prepare('SELECT id, photo FROM reports WHERE photo IS NOT NULL AND created < ?').bind(Date.now() - PHOTO_KEEP).all();
  /* the rows of one report can share a photo; deleting the same key twice is harmless */
  for (const r of old.results) { if (env.IMG) await env.IMG.delete(r.photo); await env.DB.prepare('UPDATE reports SET photo = NULL WHERE id = ?').bind(r.id).run(); }
  const d3 = new Date(Date.now() - 3 * DAY).toISOString().slice(0, 10);
  await env.DB.prepare('DELETE FROM rate WHERE day < ?').bind(d3).run();
  return old.results.length;
}

/* ---------------- router ---------------- */
export default {
  async fetch(req, env, ctx) {
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
    const url = new URL(req.url), p = url.pathname, m = req.method;
    try {
      if (p === '/api/health') return json(req, { ok: true, bot: !!env.TURNSTILE_SECRET });
      if (p === '/api/adjust' && m === 'GET') { await ensureSchema(env.DB); return json(req, { adjust: await adjustments(env), next: nextTuesday() }); }
      if (p.startsWith('/img/') && m === 'GET') {
        if (!env.IMG) return new Response('Not found', { status: 404 });
        const o = await env.IMG.get(decodeURIComponent(p.slice(5)));
        if (!o) return new Response('Not found', { status: 404 });
        return new Response(o.body, { headers: { 'Content-Type': 'image/jpeg', 'Cache-Control': 'public, max-age=86400', ...cors(req) } });
      }
      await ensureSchema(env.DB);
      if (p === '/api/board' && m === 'GET') return board(req, env, url, ctx);
      if (p === '/api/reports' && m === 'POST') return report(req, env);
      let r;
      if ((r = /^\/api\/reports\/(\d+)\/(confirm|flag|photo)$/.exec(p))) {
        const id = Number(r[1]);
        if (r[2] === 'confirm' && m === 'POST') return confirm(req, env, id);
        if (r[2] === 'flag' && m === 'POST') return flag(req, env, id);
        if (r[2] === 'photo' && m === 'PUT') return photo(req, env, id);
      }
      if (p === '/api/stations/suggest' && m === 'POST') return suggest(req, env);
      if (p === '/api/promos' && m === 'GET') return promos(req, env, ctx);
      if (p.startsWith('/api/mod')) {
        if (!authed(req, env.MOD_KEY)) return fail(req, 'Mali ang moderator key.', 401);
        if (p === '/api/mod' && m === 'GET') return modList(req, env);
        if ((r = /^\/api\/mod\/report\/(\d+)$/.exec(p)) && m === 'POST') return modReport(req, env, Number(r[1]));
        if (p === '/api/mod/stations/import' && m === 'POST') return modImport(req, env);
        if ((r = /^\/api\/mod\/station\/([a-z0-9_-]+)$/i.exec(p)) && m === 'POST') return modStation(req, env, r[1]);
        if (p === '/api/mod/codes' && m === 'POST') return modCode(req, env, '');
        if (p === '/api/mod/adjust' && m === 'POST') return modAdjust(req, env, '');
        if ((r = /^\/api\/mod\/adjust\/(\d{4}-\d{2}-\d{2})$/.exec(p)) && m === 'POST') return modAdjust(req, env, r[1]);
        if ((r = /^\/api\/mod\/codes\/([A-Za-z0-9_-]+)$/.exec(p)) && m === 'POST') return modCode(req, env, r[1]);
        if (p === '/api/mod/promos' && m === 'GET') return modPromos(req, env);
        if (p === '/api/mod/promos' && m === 'POST') return modPromoSave(req, env);
        if (p === '/api/mod/promos/import' && m === 'POST') return modPromoImport(req, env);
        if ((r = /^\/api\/mod\/promo\/([a-z0-9-]{3,60})$/.exec(p)) && m === 'POST') return modPromoAction(req, env, r[1]);
        if ((r = /^\/api\/mod\/unban\/([a-z0-9-]+)$/.exec(p)) && m === 'POST') { await env.DB.prepare('DELETE FROM bans WHERE dev = ?').bind(r[1]).run(); return json(req, { ok: true }); }
      }
      if (p.startsWith('/api/backup')) {
        if (!authed(req, env.BACKUP_KEY)) return fail(req, 'Unauthorized', 401);
        if (p === '/api/backup/run' && m === 'POST') return json(req, await backup(env));
        if (p === '/api/backup' && m === 'GET') { const l = env.BACKUP ? await env.BACKUP.list({ prefix: 'backups/' }) : { objects: [] }; return json(req, { files: l.objects.map(o => ({ key: o.key, size: o.size })) }); }
      }
      return fail(req, 'Not found', 404);
    } catch (e) {
      console.error(e && e.stack || e);
      return fail(req, 'May error sa server. Subukan ulit mamaya.', 500);
    }
  },
  async scheduled(event, env, ctx) {
    await ensureSchema(env.DB);
    ctx.waitUntil((async () => { await cleanup(env); await backup(env); })());
  },
};
