/* Krudo (Dunong Presyo) — station price reports. Cloudflare Worker + D1 (+ R2 for optional photos and backups).
   Made by Dunong (https://dunong.org). Free to use and share; keep the visible "Made by Dunong" credit.

   Anyone can report a station's price with no account. A report counts fully once it is backed:
   a second phone reports the same price, someone taps "Tama ito", a photo of the price board, a trusted
   reporter code, or the moderator. Prices far from last week's DOE range wait as "Hinihintay ang kumpirmasyon".

   Bindings:  DB (D1 "presyo"), IMG (R2 "presyo-photos", optional), BACKUP (R2 "presyo-backup", optional)
   Secrets:   MOD_KEY (moderator page), BACKUP_KEY (backups), TURNSTILE_SECRET (optional), SALT (optional; scrambles addresses),
              TOMTOM_KEY (optional; Commute Mo live traffic)
   Variables: GOOGLE_CLIENT_ID (optional; Google OAuth web client id for Commute Mo sign-in, '' keeps it off), SITE (default https://presyo.dunong.org), HOLD_MARGIN (pesos outside the DOE range before a hold; default 3), TRAFFIC_DAILY (TomTom tile requests a day; default 6000)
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
     POST /api/trip                          Commute Mo: {a, b, f, t, m, p, r, l, g} a trip to share → {id, url}
     GET  /t/:id                             the shared trip's link: Facebook preview tags, then on to Commute Mo
     GET  /t/:id.png                         the shared trip's preview picture (1200×630)
     GET  /api/advisories                    Commute Mo: LRT-1, LRT-2 and MRT-3 status and notices from the operators' own pages (cached 10 minutes)
     GET  /api/traffic/12/:x/:y              Commute Mo: TomTom live traffic flow tile (vector tile, cached 10 minutes; 204 when none)
     POST /api/route-report                  Commute Mo: {kind, msg, route?, frm?, dest?, trip?, link?, contact?, lang?, el, hp, token?}
                                             a wrong or missing route, fare or stop → {ok, id}
     GET  /api/auth/config                   Commute Mo sign-in: {google: the Google OAuth client id, or '' when sign-in is off}
     POST /api/auth/google                   {credential: Google ID token} → {session}  (optional sign-in to sync saved places)
     GET  /api/me/saved                      (Authorization: Bearer session) → {places, recent, updated}
     POST /api/me/saved                      {places, recent}  merged with what is stored, newer change wins → {places, recent, updated}
     POST /api/auth/logout                   ends this session
     POST /api/me/delete                     deletes the account's saved list and every session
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
     GET  /api/mod/route-reports?all=1       Commute Mo route reports (new ones only, or all with all=1)
     POST /api/mod/route-report/:id          {action: done|new|delete|ban, note?}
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
  `CREATE TABLE IF NOT EXISTS trips (id TEXT PRIMARY KEY, data TEXT NOT NULL, created INTEGER)`,
  `CREATE TABLE IF NOT EXISTS saved (acct TEXT PRIMARY KEY, data TEXT NOT NULL, updated INTEGER)`,
  `CREATE TABLE IF NOT EXISTS sessions (key TEXT PRIMARY KEY, acct TEXT NOT NULL, created INTEGER, seen INTEGER)`,
  `CREATE INDEX IF NOT EXISTS sessions_acct ON sessions (acct)`,
  `CREATE TABLE IF NOT EXISTS adjust (week TEXT PRIMARY KEY, eff INTEGER NOT NULL, gasoline REAL, diesel REAL, kerosene REAL, note TEXT, created INTEGER, updated INTEGER)`,
  `CREATE TABLE IF NOT EXISTS route_reports (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, msg TEXT NOT NULL, route TEXT, frm TEXT, dest TEXT,
     trip TEXT, link TEXT, contact TEXT, lang TEXT, dev TEXT, ipd TEXT, status TEXT DEFAULT 'new', note TEXT, created INTEGER, updated INTEGER)`,
  `CREATE INDEX IF NOT EXISTS route_reports_status ON route_reports (status, created)`,
  /* Commute Mo ride counts: how many times each route was ridden, by day. Nothing about who or where: no phone id,
     no address fingerprint, no start, destination or time of day. */
  `CREATE TABLE IF NOT EXISTS ride_counts (day TEXT NOT NULL, route TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, route))`,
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
const TABLES = ['stations', 'reports', 'confirms', 'flags', 'codes', 'bans', 'adjust', 'promos', 'saved', 'route_reports'];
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
  /* a route report's contact detail is only for follow-up questions: it is dropped after 90 days */
  await env.DB.prepare('UPDATE route_reports SET contact = NULL WHERE contact IS NOT NULL AND created < ?').bind(Date.now() - 90 * DAY).run();
  await env.DB.prepare('DELETE FROM sessions WHERE seen < ?').bind(Date.now() - SYNC_SESSION).run();
  return old.results.length;
}

/* ---------------- Commute Mo: shared trips ----------------
   A shared trip gets a short link, presyo-api.dunong.org/t/<id>. Facebook (and other apps) read that page's
   preview: a picture of the trip (/t/<id>.png: start, destination, time, fare, rides and the route drawn on a small map).
   A person who taps it is sent on to presyo.dunong.org/commute/?from=…&to=…, which plans the same trip.
   The picture is drawn here with no libraries: letters come from /assets/commute-og-font.bin on the site
   (made by tools/commute/og_font.py), and the PNG is packed with the runtime's own deflate. */
const TRIP_HEX = { walk: '#8a8f99', jeep: '#c0392b', tri: '#d26a00', bus: '#1d5aa6', uv: '#0f7f7f', p2p: '#5b4bb7', prov: '#8a5a14', l1: '#2a8a45', l2: '#7b3fa0', m3: '#b88a00' };
const TRIP_PER_IP_DAY = 300, TRIP_POINTS = 800;
const escH = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function tripClean(b) {
  if (!b || typeof b !== 'object') return null;
  const a = str(b.a, 60), to = str(b.b, 60), f = str(b.f, 120), t = str(b.t, 120), r = str(b.r, 90);
  const m = Math.round(Number(b.m)), p = Math.round(Number(b.p) * 100) / 100, l = b.l === 'en' ? 'en' : 'tl';
  if (!a || !to || !f || !t || !(m > 0 && m <= 1440) || !(p >= 0 && p <= 5000)) return null;
  const g = [];
  let n = 0;
  for (const s of Array.isArray(b.g) ? b.g.slice(0, 12) : []) {
    if (!Array.isArray(s) || !TRIP_HEX[s[0]] || !Array.isArray(s[1])) return null;
    const pts = [];
    for (const q of s[1]) {
      const la = Math.round(Number(q && q[0]) * 1e5) / 1e5, ln = Math.round(Number(q && q[1]) * 1e5) / 1e5;
      if (!(la > 4 && la < 22 && ln > 115 && ln < 128)) return null;   /* the Philippines */
      pts.push([la, ln]);
      if (++n > TRIP_POINTS) return null;
    }
    if (pts.length >= 2) g.push([s[0], pts]);
  }
  return { a, b: to, f, t, m, p, r, l, g };
}

async function tripMake(req, env, url) {
  const w = await who(req, env);
  if (await rateHit(env.DB, w.ipd, 'trip-ip', TRIP_PER_IP_DAY)) return fail(req, 'Too many links today. Try again tomorrow.', 429);
  const d = tripClean(await readJSON(req));
  if (!d) return fail(req, 'Bad trip');
  const data = JSON.stringify(d), id = (await sha('trip:' + data)).slice(0, 10);
  await env.DB.prepare('INSERT OR IGNORE INTO trips (id, data, created) VALUES (?, ?, ?)').bind(id, data, Date.now()).run();
  return json(req, { id, url: url.origin + '/t/' + id });
}

const tripMin = (m, en) => { m = Math.round(m / 5) * 5 || 5; return m < 60 ? m + ' min' : Math.floor(m / 60) + (en ? ' hr' : ' oras') + (m % 60 ? ' ' + m % 60 + ' min' : ''); };
const tripPeso = p => '₱' + (Number.isInteger(p) ? p : p.toFixed(2));
const tripName = s => s.replace(/^📍\s*/, '');
function tripLink(env, d) {
  const q = new URLSearchParams({ from: d.f, to: d.t });
  return site(env) + (d.l === 'en' ? '/en/commute/' : '/commute/') + '?' + q;
}

async function tripGet(env, id) {
  const row = await env.DB.prepare('SELECT data FROM trips WHERE id = ?').bind(id).first();
  return row ? JSON.parse(row.data) : null;
}

function tripPage(env, url, id, d) {
  const en = d.l === 'en', go = tripLink(env, d), self = url.origin + '/t/' + id;
  const title = en ? `${tripName(d.a)} to ${tripName(d.b)}: ${tripMin(d.m, en)}, ${tripPeso(d.p)}` : `${tripName(d.a)} papuntang ${tripName(d.b)}: ${tripMin(d.m, en)}, ${tripPeso(d.p)}`;
  const desc = (d.r ? d.r + '. ' : '') + (en ? 'Tap to see the route on the map and other ways to go, on Commute Mo.' : 'Pindutin para makita ang ruta sa mapa at iba pang paraan ng pagpunta, sa Commute Mo.');
  const img = self + '.png';
  const html = `<!DOCTYPE html><html lang="${en ? 'en' : 'tl'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${escH(title)} | Commute Mo</title><meta name="description" content="${escH(desc)}"><meta name="robots" content="noindex">
<link rel="canonical" href="${escH(go)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Commute Mo · Dunong Presyo"><meta property="og:url" content="${escH(self)}">
<meta property="og:title" content="${escH(title)}"><meta property="og:description" content="${escH(desc)}">
<meta property="og:image" content="${escH(img)}"><meta property="og:image:type" content="image/png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="${escH(title)}"><meta name="twitter:card" content="summary_large_image">
<style>body{font:17px/1.5 system-ui,sans-serif;margin:0;padding:40px 20px;text-align:center;background:#d0e2f7;color:#13243a}a{color:#1d5aa6;font-weight:700}</style>
<script>location.replace(${JSON.stringify(go).replace(/</g, '\\u003c')})</script></head>
<body><p>${escH(title)}</p><p><a href="${escH(go)}">${en ? 'Open the route in Commute Mo' : 'Buksan ang ruta sa Commute Mo'}</a></p></body></html>`;
  return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=3600' } });
}

/* --- drawing --- */
let TRIP_FONT = null;
async function tripFont(env) {
  if (TRIP_FONT) return TRIP_FONT;
  const r = await fetch(site(env) + '/assets/commute-og-font.bin', { cf: { cacheTtl: 86400, cacheEverything: true } });
  if (!r.ok) throw new Error('font ' + r.status);
  const buf = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  if (String.fromCharCode(...buf.subarray(0, 4)) !== 'CMF1') throw new Error('font file');
  const n = new DataView(buf.buffer, buf.byteOffset).getUint32(4);
  const f = JSON.parse(new TextDecoder().decode(buf.subarray(8, 8 + n)));
  f.px = buf.subarray(8 + n);
  return (TRIP_FONT = f);
}
const rgb = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
function cvNew(w, h, bg) { const px = new Uint8Array(w * h * 3); px.set(rgb(bg)); for (let n = 3; n < px.length; n *= 2) px.copyWithin(n, 0, Math.min(n, px.length - n)); return { w, h, px }; }
function cvDot(cv, x, y, c, a) {
  if (a <= 0 || x < 0 || y < 0 || x >= cv.w || y >= cv.h) return;
  if (a > 1) a = 1;
  const i = (y * cv.w + x) * 3, p = cv.px;
  p[i] += (c[0] - p[i]) * a; p[i + 1] += (c[1] - p[i + 1]) * a; p[i + 2] += (c[2] - p[i + 2]) * a;
}
function cvRect(cv, x0, y0, x1, y1, col, rad = 0) {
  const c = rgb(col);
  for (let y = Math.max(0, y0 | 0); y < Math.min(cv.h, Math.ceil(y1)); y++) for (let x = Math.max(0, x0 | 0); x < Math.min(cv.w, Math.ceil(x1)); x++) {
    let a = 1;
    const cx = x + .5 < x0 + rad ? x0 + rad : x + .5 > x1 - rad ? x1 - rad : null, cy = y + .5 < y0 + rad ? y0 + rad : y + .5 > y1 - rad ? y1 - rad : null;
    if (cx != null && cy != null) a = rad + .5 - Math.hypot(x + .5 - cx, y + .5 - cy);
    cvDot(cv, x, y, c, a);
  }
}
function cvSeg(cv, ax, ay, bx, by, wd, col) {
  const c = rgb(col), r = wd / 2, dx = bx - ax, dy = by - ay, L2 = dx * dx + dy * dy || 1e-9;
  for (let y = Math.max(0, Math.floor(Math.min(ay, by) - r - 1)); y <= Math.min(cv.h - 1, Math.ceil(Math.max(ay, by) + r + 1)); y++)
    for (let x = Math.max(0, Math.floor(Math.min(ax, bx) - r - 1)); x <= Math.min(cv.w - 1, Math.ceil(Math.max(ax, bx) + r + 1)); x++) {
      const px = x + .5, py = y + .5;
      let t = ((px - ax) * dx + (py - ay) * dy) / L2; t = t < 0 ? 0 : t > 1 ? 1 : t;
      cvDot(cv, x, y, c, r + .5 - Math.hypot(px - ax - t * dx, py - ay - t * dy));
    }
}
const cvDisc = (cv, x, y, r, col) => cvSeg(cv, x, y, x, y, 2 * r, col);
/* letters missing from the font lose their accents (ā → a), else become "?" */
function glyph(font, ch) { return font.g[ch] || font.g[ch.normalize('NFD').replace(/[\u0300-\u036f]/g, '')] || font.g['?']; }
function textW(F, key, s, sc) { const f = F.fonts[key]; let w = 0; for (const ch of s) w += glyph(f, ch)[6]; return w * sc; }
function cvText(cv, F, key, s, x, y, col, sc = 1) {
  const f = F.fonts[key], c = rgb(col), W = F.w, A = F.px;
  for (const ch of s) {
    const [gx, gy, gw, gh, dx, dy, adv] = glyph(f, ch);
    if (gw && gh) {
      const ox = x + dx * sc, oy = y + dy * sc, tw = Math.ceil(gw * sc) + 1, th = Math.ceil(gh * sc) + 1, X0 = Math.floor(ox), Y0 = Math.floor(oy);
      for (let ty = 0; ty < th; ty++) for (let tx = 0; tx < tw; tx++) {
        /* bilinear sample of the glyph at this pixel's centre */
        const sx = (X0 + tx + .5 - ox) / sc - .5, sy = (Y0 + ty + .5 - oy) / sc - .5;
        const ix = Math.floor(sx), iy = Math.floor(sy), fx = sx - ix, fy = sy - iy, o = (gy + iy) * W + gx + ix;
        const xa = ix >= 0 && ix < gw, xb = ix + 1 >= 0 && ix + 1 < gw, ya = iy >= 0 && iy < gh, yb = iy + 1 >= 0 && iy + 1 < gh;
        const v = ((ya && xa ? A[o] : 0) * (1 - fx) + (ya && xb ? A[o + 1] : 0) * fx) * (1 - fy) + ((yb && xa ? A[o + W] : 0) * (1 - fx) + (yb && xb ? A[o + W + 1] : 0) * fx) * fy;
        if (v > 0) cvDot(cv, X0 + tx, Y0 + ty, c, v / 255);
      }
    }
    x += adv * sc;
  }
  return x;
}
/* fit one line into maxW: shrink down to `min` of the size, then cut with "…" */
function fitText(F, key, s, sc, maxW, min = .62) {
  const w = textW(F, key, s, sc);
  if (w <= maxW) return [s, sc];
  if (w * min <= maxW) return [s, sc * maxW / w];
  sc *= min;
  let t = [...s];
  while (t.length > 1 && textW(F, key, t.join('') + '…', sc) > maxW) t.pop();
  return [t.join('').trimEnd() + '…', sc];
}

const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(b) { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
async function pngOf(cv) {
  const { w, h, px } = cv, row = w * 3 + 1, raw = new Uint8Array(row * h);
  for (let y = 0; y < h; y++) raw.set(px.subarray(y * w * 3, (y + 1) * w * 3), y * row + 1);
  const z = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream('deflate'))).arrayBuffer());
  const chunk = (type, data) => {
    const b = new Uint8Array(12 + data.length), dv = new DataView(b.buffer);
    dv.setUint32(0, data.length); for (let i = 0; i < 4; i++) b[4 + i] = type.charCodeAt(i);
    b.set(data, 8); dv.setUint32(8 + data.length, crc32(b.subarray(4, 8 + data.length)));
    return b;
  };
  const ihdr = new Uint8Array(13), dv = new DataView(ihdr.buffer);
  dv.setUint32(0, w); dv.setUint32(4, h); ihdr[8] = 8; ihdr[9] = 2;
  const parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', z), chunk('IEND', new Uint8Array(0))];
  const out = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
  let o = 0; for (const p of parts) { out.set(p, o); o += p.length; }
  return out;
}

const TRIP_BASE = {};
const TC = { ink: '#13243a', blue: '#1d5aa6', green: '#1f7a3a', red: '#b3261e' }, TMAP = [640, 48, 1152, 582];
/* what every picture shares (background, title, the map's frame), drawn once per language and copied after that */
function tripBase(F, en) {
  const k = en ? 'en' : 'tl';
  if (TRIP_BASE[k]) return TRIP_BASE[k];
  const cv = cvNew(1200, 630, '#d0e2f7'), [MX0, MY0, MX1, MY1] = TMAP;
  cvText(cv, F, 'B', 'Commute Mo', 64, 96, TC.blue, .6);
  cvSeg(cv, 82, 196, 82, 300, 5, '#8a9bb3');
  cvDisc(cv, 82, 176, 16, '#ffffff'); cvDisc(cv, 82, 176, 12, TC.green);
  cvText(cv, F, 'R', en ? 'to' : 'papuntang', 112, 262, '#4a5a70', .95);
  cvDisc(cv, 82, 322, 16, '#ffffff'); cvDisc(cv, 82, 322, 12, TC.red);
  cvText(cv, F, 'B', en ? 'Tap to see the route  ›' : 'Pindutin para sa ruta  ›', 64, 586, TC.blue, .44);
  cvRect(cv, MX0, MY0, MX1, MY1, '#f6f9fd', 28);
  for (let gx = MX0 + 64; gx < MX1 - 20; gx += 64) cvRect(cv, gx, MY0 + 14, gx + 1, MY1 - 14, '#e3eaf3');
  for (let gy = MY0 + 64; gy < MY1 - 20; gy += 64) cvRect(cv, MX0 + 14, gy, MX1 - 14, gy + 1, '#e3eaf3');
  const osm = '© OpenStreetMap contributors';
  cvText(cv, F, 'R', osm, MX1 - 22 - textW(F, 'R', osm, .5), MY1 - 16, '#7a879a', .5);
  return (TRIP_BASE[k] = cv.px);
}

function tripDraw(F, d) {
  const en = d.l === 'en', { ink, green, red } = TC;
  const cv = { w: 1200, h: 630, px: new Uint8Array(tripBase(F, en)) };
  /* left: the trip in words */
  const LX = 112, LW = 560 - LX;
  /* a place name: one line, made smaller if it must; a long one goes on two lines */
  const name = (s, y) => {
    s = tripName(s);
    if (textW(F, 'B', s, .62) <= LW) { const [t, sc] = fitText(F, 'B', s, .86, LW, .72); return cvText(cv, F, 'B', t, LX, y, ink, sc); }
    const wds = s.split(' ');
    let best = 1, bw = Infinity;
    for (let i = 1; i < wds.length; i++) { const w = Math.max(textW(F, 'B', wds.slice(0, i).join(' '), 1), textW(F, 'B', wds.slice(i).join(' '), 1)); if (w < bw) { bw = w; best = i; } }
    const l1 = wds.length > 1 ? wds.slice(0, best).join(' ') : s, l2 = wds.length > 1 ? wds.slice(best).join(' ') : '';
    const sc = Math.max(.46, Math.min(.56, LW / bw)), [t1, s1] = fitText(F, 'B', l1, sc, LW, 1), [t2, s2] = fitText(F, 'B', l2, sc, LW, 1);
    cvText(cv, F, 'B', t1, LX, y - 21, ink, s1);
    if (t2) cvText(cv, F, 'B', t2, LX, y + 22, ink, s2);
  };
  name(d.a, 198);
  name(d.b, 344);
  let x = 64;
  for (const s of [tripMin(d.m, en), tripPeso(d.p)]) {
    const w = textW(F, 'B', s, .72);
    cvRect(cv, x, 392, x + w + 44, 470, '#ffffff', 18);
    cvText(cv, F, 'B', s, x + 22, 450, s[0] === '₱' ? green : ink, .72);
    x += w + 64;
  }
  if (d.r) { const [t, sc] = fitText(F, 'R', d.r, 1, 600 - 64); cvText(cv, F, 'R', t, 64, 524, ink, sc); }
  /* right: the route on a plain map */
  const [MX0, MY0, MX1, MY1] = TMAP, pts = d.g.flatMap(s => s[1]);
  if (pts.length >= 2) {
    let la0 = Infinity, la1 = -Infinity, ln0 = Infinity, ln1 = -Infinity;
    for (const [la, ln] of pts) { la0 = Math.min(la0, la); la1 = Math.max(la1, la); ln0 = Math.min(ln0, ln); ln1 = Math.max(ln1, ln); }
    const k = Math.cos((la0 + la1) / 2 * Math.PI / 180), pad = 56;
    const spanX = Math.max((ln1 - ln0) * k, .004), spanY = Math.max(la1 - la0, .004);
    const s = Math.min((MX1 - MX0 - 2 * pad) / spanX, (MY1 - MY0 - 2 * pad) / spanY);
    const cx = (MX0 + MX1) / 2, cy = (MY0 + MY1) / 2, mlx = (ln0 + ln1) / 2, mla = (la0 + la1) / 2;
    const P = ([la, ln]) => [cx + (ln - mlx) * k * s, cy - (la - mla) * s];
    /* screen points, dropping ones closer than 3 px to the last */
    const segs = d.g.map(([md, ps]) => { const o = [P(ps[0])]; for (let i = 1; i < ps.length; i++) { const q = P(ps[i]), l = o[o.length - 1]; if (i === ps.length - 1 || Math.abs(q[0] - l[0]) + Math.abs(q[1] - l[1]) >= 3) o.push(q); } return [md, o]; });
    for (const [md, o] of segs) if (md !== 'walk') for (let i = 1; i < o.length; i++) cvSeg(cv, o[i - 1][0], o[i - 1][1], o[i][0], o[i][1], 16, '#ffffff');
    for (const [md, o] of segs) for (let i = 1; i < o.length; i++) {
      const a = o[i - 1], b = o[i];
      if (md === 'walk') { const n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 13)); for (let j = 0; j <= n; j++) cvDisc(cv, a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n, 3.5, TRIP_HEX.walk); }
      else cvSeg(cv, a[0], a[1], b[0], b[1], 10, TRIP_HEX[md]);
    }
    const A = segs[0][1][0], Bq = segs[segs.length - 1][1], B = Bq[Bq.length - 1];
    for (const [p, col] of [[A, green], [B, red]]) { cvDisc(cv, p[0], p[1], 19, '#ffffff'); cvDisc(cv, p[0], p[1], 14, col); }
    cvText(cv, F, 'B', 'A', A[0] - 7.5, A[1] + 7, '#ffffff', .3);
    cvText(cv, F, 'B', 'B', B[0] - 7.5, B[1] + 7, '#ffffff', .3);
  }
  return cv;
}

/* Drawn once: kept in R2 (when it is on) and in the edge cache. If drawing fails, the plain Commute Mo picture is shown. */
async function tripImage(req, env, ctx, id) {
  const u = new URL(req.url), cache = caches.default, key = new Request(u.origin + u.pathname);   /* one picture per trip, whatever is added after ? */
  const hit = await cache.match(key);
  if (hit) return hit;
  const head = { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=31536000, immutable' };
  const keep = res => { ctx.waitUntil(cache.put(key, res.clone())); return res; };
  const o = env.IMG && await env.IMG.get('trips/' + id + '.png');
  if (o) return keep(new Response(o.body, { headers: head }));
  const d = await tripGet(env, id);
  if (!d) return new Response('Not found', { status: 404 });
  let png;
  try { png = await pngOf(tripDraw(await tripFont(env), d)); }
  catch (e) { console.error('trip picture', e && e.stack || e); return Response.redirect(site(env) + '/assets/commute-og.png', 302); }
  if (env.IMG) ctx.waitUntil(env.IMG.put('trips/' + id + '.png', png, { httpMetadata: { contentType: 'image/png' } }));
  return keep(new Response(png, { headers: head }));
}

/* ---------------- Commute Mo: route reports ----------------
   "May mali o kulang na ruta": a rider tells us a route has changed or stopped, a fare or stop is wrong, or a route is missing.
   No account. Spam checks: Turnstile; a hidden field only bots fill (hp), answered "ok" but not saved; a form sent less than
   3 seconds after it opened (el) is refused; at most 2 links in the text; 8 reports a day per phone and 40 per internet
   address; banned phones (the same bans as Krudo) are refused; the same text from the same phone within a day is saved once.
   The moderator page lists them; nothing is shown to other riders. */
const RR_KINDS = ['wrong-route', 'missing-route', 'wrong-fare', 'wrong-stop', 'wrong-time', 'other'];
const RR_PER_DEVICE_DAY = 8, RR_PER_IP_DAY = 40, RR_MIN_MS = 3000;
const strLong = (v, max) => (v == null ? '' : String(v)).replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000B-\u001F\u007F]/g, ' ').replace(/[ \t]+/g, ' ').replace(/\n{3,}/g, '\n\n').trim().slice(0, max);
async function routeReport(req, env) {
  const b = await readJSON(req);
  if (!b || typeof b !== 'object') return fail(req, 'Walang laman.');
  const kind = RR_KINDS.includes(b.kind) ? b.kind : '';
  const msg = strLong(b.msg, 1000), route = str(b.route, 160), frm = str(b.frm, 120), dest = str(b.dest, 120);
  const trip = strLong(b.trip, 2000), contact = str(b.contact, 100), lang = b.lang === 'en' ? 'en' : 'tl';
  let link = str(b.link, 400);
  try { const u = new URL(link); if (u.origin !== site(env) && !ORIGINS.includes(u.origin)) link = ''; } catch (e) { link = ''; }
  if (!kind) return fail(req, 'Pumili kung ano ang mali.');
  if (msg.length < 10) return fail(req, 'Isulat kung ano ang mali o kulang (kahit isang pangungusap).');
  if ((msg.match(/https?:\/\/|www\./gi) || []).length > 2) return fail(req, 'Masyadong maraming link sa report.');
  if (!(Number(b.el) >= RR_MIN_MS)) return fail(req, 'Masyadong mabilis. Subukan ulit.');
  { const t = await turnstile(env, req, b.token); if (!t.ok) return botFail(req, t); }
  const w = await who(req, env), db = env.DB;
  if (b.hp) return json(req, { ok: true, id: 0 });   /* the hidden field: a bot. Looks fine to it, nothing saved. */
  if (await db.prepare('SELECT 1 FROM bans WHERE dev = ? OR dev = ?').bind(w.dev, w.ipd).first()) return fail(req, 'Hindi na makapag-report mula sa phone na ito.', 403);
  const now = Date.now();
  const same = await db.prepare('SELECT id FROM route_reports WHERE dev = ? AND msg = ? AND created > ?').bind(w.dev, msg, now - DAY).first();
  if (same) return json(req, { ok: true, id: same.id, dup: true });
  if (await rateHit(db, w.ipd, 'rr-ip', RR_PER_IP_DAY)) return fail(req, 'Marami nang report mula sa internet connection na ito ngayong araw. Bukas ulit.', 429);
  if (await rateHit(db, w.dev, 'rr-dev', RR_PER_DEVICE_DAY)) return fail(req, 'Hanggang ' + RR_PER_DEVICE_DAY + ' report lang bawat phone kada araw. Salamat sa tulong!', 429);
  const r = await db.prepare('INSERT INTO route_reports (kind, msg, route, frm, dest, trip, link, contact, lang, dev, ipd, created, updated) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?) RETURNING id')
    .bind(kind, msg, route || null, frm || null, dest || null, trip || null, link || null, contact || null, lang, w.dev, w.ipd, now, now).first();
  return json(req, { ok: true, id: r.id });
}
/* ---------------- Commute Mo: anonymous ride counts ----------------
   A phone whose owner switched on "Ibahagi ang bilang ng sakay" sends, for each trip started or logged, only the list
   of rides in it ("bus|48|Pacita Complex–Plaza Lawton"). The Worker adds one to that route's count for the day and keeps
   nothing else: who() is never called here, so no phone id and no address fingerprint is made or stored, and there is no
   per-phone limit. To keep junk out without them, a request holds at most RC_MAX_RIDES rides, a route name is short and
   plain text, and a day takes at most RC_MAX_ROUTES different routes (all our data has about 2,700). '*' counts trips. */
const RC_MAX_RIDES = 8, RC_MAX_ROUTES = 6000, RC_MODES = ['jeep', 'bus', 'uv', 'p2p', 'prov', 'l1', 'l2', 'm3', 'pnr', 'ferry', 'cr'];
async function rideCount(req, env) {
  const b = await readJSON(req);
  if (!b || !Array.isArray(b.rides)) return fail(req, 'Walang laman.');
  const o = req.headers.get('Origin');
  if (o && o !== site(env) && !ORIGINS.includes(o)) return fail(req, 'Hindi puwede mula rito.', 403);
  const keys = [...new Set(b.rides.slice(0, RC_MAX_RIDES).map(r => {
    const p = String(r == null ? '' : r).split('|');
    if (p.length !== 3 || !RC_MODES.includes(p[0])) return '';
    const ref = p[1].replace(/[^\p{L}\p{N} .\-]/gu, '').trim().slice(0, 12), name = p[2].replace(/[^\p{L}\p{N} .,:'()&/–\-]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 70);
    return name ? p[0] + '|' + ref + '|' + name : '';
  }).filter(Boolean))];
  if (!keys.length) return json(req, { ok: true, n: 0 });
  await ensureSchema(env.DB);
  const day = today(), db = env.DB;
  const have = await db.prepare('SELECT COUNT(*) AS n FROM ride_counts WHERE day = ?').bind(day).first();
  const full = (have && have.n) >= RC_MAX_ROUTES;
  const q = full ? 'UPDATE ride_counts SET n = n + 1 WHERE day = ? AND route = ?' : 'INSERT INTO ride_counts (day, route, n) VALUES (?, ?, 1) ON CONFLICT (day, route) DO UPDATE SET n = n + 1';
  await db.batch(['*', ...keys].map(k => db.prepare(q).bind(day, k)));
  return json(req, { ok: true, n: keys.length });
}
async function modRideCounts(req, env, url) {
  await ensureSchema(env.DB);
  const days = Math.min(365, Math.max(1, Number(url.searchParams.get('days')) || 30));
  const from = new Date(Date.now() - days * DAY).toISOString().slice(0, 10);
  const rows = (await env.DB.prepare('SELECT route, SUM(n) AS n FROM ride_counts WHERE day >= ? GROUP BY route ORDER BY n DESC LIMIT 400').bind(from).all()).results;
  const byDay = (await env.DB.prepare("SELECT day, n FROM ride_counts WHERE route = '*' AND day >= ? ORDER BY day DESC").bind(from).all()).results;
  return json(req, { days, from, trips: (rows.find(r => r.route === '*') || { n: 0 }).n, routes: rows.filter(r => r.route !== '*'), byDay });
}
async function modRouteReports(req, env, url) {
  const all = url.searchParams.get('all') === '1';
  const rows = (await env.DB.prepare(`SELECT * FROM route_reports WHERE ${all ? "status != 'deleted'" : "status = 'new'"} ORDER BY created DESC LIMIT 300`).all()).results;
  const counts = (await env.DB.prepare("SELECT status, COUNT(*) AS n FROM route_reports GROUP BY status").all()).results;
  return json(req, { reports: rows, counts });
}
async function modRouteReport(req, env, id) {
  const b = (await readJSON(req)) || {}, a = b.action;
  const r = await env.DB.prepare('SELECT * FROM route_reports WHERE id = ?').bind(id).first();
  if (!r) return fail(req, 'Wala na ang report.', 404);
  if (!['done', 'new', 'delete', 'ban'].includes(a)) return fail(req, 'Hindi kilalang action.');
  const now = Date.now(), note = b.note == null ? r.note : str(b.note, 300);
  if (a === 'done' || a === 'new') await env.DB.prepare('UPDATE route_reports SET status = ?, note = ?, updated = ? WHERE id = ?').bind(a, note, now, id).run();
  else {
    /* deleted reports lose their text and contact at once */
    await env.DB.prepare("UPDATE route_reports SET status = 'deleted', msg = '', trip = NULL, contact = NULL, updated = ? WHERE id = ?").bind(now, id).run();
    if (a === 'ban' && r.dev) {
      await env.DB.prepare('INSERT OR REPLACE INTO bans (dev, why, created) VALUES (?, ?, ?)').bind(r.dev, 'route report ' + id, now).run();
      await env.DB.prepare("UPDATE route_reports SET status = 'deleted', msg = '', trip = NULL, contact = NULL, updated = ? WHERE dev = ? AND status = 'new'").bind(now, r.dev).run();
    }
  }
  return json(req, { ok: true });
}

/* ---------------- Commute Mo: saved places and recent trips, synced by Google sign-in ----------------
   Without signing in, saved places and recent trips stay on the phone (localStorage) and never reach this server.
   Signing in is optional: the page gets a Google ID token (Google Identity Services), sends it once to /api/auth/google,
   and gets back a random session key of ours (kept 180 days). Only a scrambled form of the Google account id is stored,
   plus the saved list itself. No email, name or picture is kept here; the page shows those from the token it got.
   The list is one JSON object, merged item by item (newer change wins, deletions are kept as markers for 90 days),
   so two phones can change it at the same time and nothing is lost. */
const SYNC_SESSION = 180 * DAY, SYNC_TOMB = 90 * DAY, SYNC_PLACES = 60, SYNC_RECENT = 30, SYNC_BYTES = 60000;
const GOOGLE_ISS = ['accounts.google.com', 'https://accounts.google.com'];
const b64u = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)), c => c.charCodeAt(0));
let googleKeys = null, googleKeysAt = 0;

async function googleJwks(env) {
  if (env.GOOGLE_TEST_JWKS) return JSON.parse(env.GOOGLE_TEST_JWKS).keys;   /* local tests only, never set on the live Worker */
  if (googleKeys && Date.now() - googleKeysAt < 6 * H) return googleKeys;
  const r = await fetch('https://www.googleapis.com/oauth2/v3/certs', { cf: { cacheTtl: 3600 } });
  if (!r.ok) throw new Error('google certs ' + r.status);
  googleKeys = (await r.json()).keys; googleKeysAt = Date.now();
  return googleKeys;
}
/* Checks a Google ID token: RS256 signature with Google's published keys, issuer, audience (our client id) and expiry. */
async function googleVerify(env, token) {
  const ids = String(env.GOOGLE_CLIENT_ID || '').split(',').map(s => s.trim()).filter(Boolean);
  if (!ids.length || typeof token !== 'string' || token.length > 4096) return null;
  const parts = token.split('.');
  if (parts.length !== 3) return null;
  let head, body;
  try { head = JSON.parse(new TextDecoder().decode(b64u(parts[0]))); body = JSON.parse(new TextDecoder().decode(b64u(parts[1]))); } catch (e) { return null; }
  if (head.alg !== 'RS256') return null;
  const jwk = (await googleJwks(env)).find(k => k.kid === head.kid);
  if (!jwk) return null;
  const key = await crypto.subtle.importKey('jwk', { kty: 'RSA', n: jwk.n, e: jwk.e, alg: 'RS256', ext: true }, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64u(parts[2]), new TextEncoder().encode(parts[0] + '.' + parts[1]));
  const now = Date.now() / 1000;
  if (!ok || !GOOGLE_ISS.includes(body.iss) || !ids.includes(body.aud) || !(body.exp > now - 60) || !body.sub) return null;
  return body;
}

function syncItems(list, max, kind) {
  const out = [];
  for (const x of Array.isArray(list) ? list.slice(0, max * 4) : []) {
    if (!x || typeof x !== 'object') continue;
    const id = str(x.id, 80), u = Math.round(Number(x.u));
    if (!id || !(u > 0 && u < Date.now() + DAY)) continue;
    if (x.del) { out.push({ id, u, del: 1 }); continue; }
    if (kind === 'place') {
      const k = ['home', 'work'].includes(x.k) ? x.k : 'other', name = str(x.name, 60), q = str(x.q, 160);
      if (!name || !q) continue;
      out.push({ id, u, k, name, q });
    } else {
      const f = str(x.f, 160), t = str(x.t, 160), fn = str(x.fn, 60) || f, tn = str(x.tn, 60) || t;
      if (!f || !t) continue;
      out.push({ id, u, f, t, fn, tn });
    }
  }
  return out;
}
/* Newer change wins per item; old deletion markers drop off; live items are capped, newest first. */
function syncMerge(a, b, max) {
  const m = new Map();
  for (const x of [...a, ...b]) { const o = m.get(x.id); if (!o || x.u > o.u) m.set(x.id, x); }
  const cut = Date.now() - SYNC_TOMB, all = [...m.values()].sort((x, y) => y.u - x.u);
  const live = all.filter(x => !x.del).slice(0, max), dead = all.filter(x => x.del && x.u > cut);
  return [...live, ...dead];
}
async function syncWho(req, env) {
  const tok = (req.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
  if (tok.length < 20 || tok.length > 100) return null;
  const row = await env.DB.prepare('SELECT acct, seen FROM sessions WHERE key = ?').bind(await sha('sess:' + tok)).first();
  if (!row || row.seen < Date.now() - SYNC_SESSION) return null;
  if (row.seen < Date.now() - DAY) await env.DB.prepare('UPDATE sessions SET seen = ? WHERE key = ?').bind(Date.now(), await sha('sess:' + tok)).run();
  return row.acct;
}
async function syncLogin(req, env) {
  const w = await who(req, env);
  if (await rateHit(env.DB, w.ipd, 'login-ip', 100)) return fail(req, 'Too many sign-ins today. Try again tomorrow.', 429);
  const b = await readJSON(req);
  const g = await googleVerify(env, b && b.credential);
  if (!g) return fail(req, 'Google sign-in could not be checked. Try again.', 401);
  const acct = (await sha('google:' + salt(env) + ':' + g.sub)).slice(0, 32), tok = rand(24), now = Date.now();
  await env.DB.batch([
    env.DB.prepare('INSERT OR IGNORE INTO saved (acct, data, updated) VALUES (?, ?, ?)').bind(acct, '{"places":[],"recent":[]}', now),
    env.DB.prepare('INSERT INTO sessions (key, acct, created, seen) VALUES (?, ?, ?, ?)').bind(await sha('sess:' + tok), acct, now, now),
  ]);
  return json(req, { session: tok });
}
async function syncGet(env, acct) {
  const row = await env.DB.prepare('SELECT data, updated FROM saved WHERE acct = ?').bind(acct).first();
  const d = row ? JSON.parse(row.data) : { places: [], recent: [] };
  return { places: d.places || [], recent: d.recent || [], updated: row ? row.updated : 0 };
}
async function syncPut(req, env, acct) {
  const b = await readJSON(req);
  if (!b || typeof b !== 'object') return fail(req, 'Bad list');
  const cur = await syncGet(env, acct);
  const places = syncMerge(cur.places, syncItems(b.places, SYNC_PLACES, 'place'), SYNC_PLACES);
  const recent = syncMerge(cur.recent, syncItems(b.recent, SYNC_RECENT, 'trip'), SYNC_RECENT);
  const data = JSON.stringify({ places, recent }), now = Date.now();
  if (data.length > SYNC_BYTES) return fail(req, 'List too long', 413);
  await env.DB.prepare('INSERT INTO saved (acct, data, updated) VALUES (?, ?, ?) ON CONFLICT (acct) DO UPDATE SET data = excluded.data, updated = excluded.updated').bind(acct, data, now).run();
  return json(req, { places, recent, updated: now });
}
async function syncRoute(req, env, p, m) {
  if (p === '/api/auth/config' && m === 'GET') return json(req, { google: String(env.GOOGLE_CLIENT_ID || '').split(',')[0].trim() });
  if (p === '/api/auth/google' && m === 'POST') return syncLogin(req, env);
  const acct = await syncWho(req, env);
  if (!acct) return fail(req, 'Signed out', 401);
  if (p === '/api/me/saved' && m === 'GET') return json(req, await syncGet(env, acct));
  if (p === '/api/me/saved' && m === 'POST') return syncPut(req, env, acct);
  if (p === '/api/auth/logout' && m === 'POST') { await env.DB.prepare('DELETE FROM sessions WHERE key = ?').bind(await sha('sess:' + (req.headers.get('Authorization') || '').replace(/^Bearer\s+/i, ''))).run(); return json(req, { ok: true }); }
  if (p === '/api/me/delete' && m === 'POST') {
    await env.DB.batch([env.DB.prepare('DELETE FROM saved WHERE acct = ?').bind(acct), env.DB.prepare('DELETE FROM sessions WHERE acct = ?').bind(acct)]);
    return json(req, { ok: true });
  }
  return fail(req, 'Not found', 404);
}

/* ---------------- Commute Mo: train status and advisories ----------------
   Read from the operators' own public pages, every 10 minutes at most (edge cache), and kept in D1 so a page that is
   down shows the last good copy with its time:
     LRT-2   www.lrta.gov.ph/feed/  (LRTA WordPress feed; "Operations Status Update" posts give trains running and crowd control)
     LRT-1   lrmc.ph/feed/          (LRMC, the private operator; schedule and service notices)
     MRT-3   dotrmrt3.gov.ph/news   (DOTr MRT-3 news list; parsed from the page, no feed)
   PNR has no readable page (Cloudflare check), and DOTr/MMDA post EDSA Carousel notices only on Facebook, so the app
   links to their official pages instead. A notice counts when it was posted in the last day or names a date from
   today to 7 days ahead; old news and press releases are left out. */
const ADV_TTL = 600, ADV_UA = 'CommuteMo/1.0 (+https://presyo.dunong.org/commute/)';
const ADV_SRC = {
  l2: { name: 'LRT-2', by: 'LRTA', url: 'https://www.lrta.gov.ph/feed/', home: 'https://www.lrta.gov.ph/category/news/' },
  l1: { name: 'LRT-1', by: 'LRMC', url: 'https://lrmc.ph/feed/', home: 'https://lrmc.ph/category/company-news/' },
  m3: { name: 'MRT-3', by: 'DOTr MRT-3', url: 'https://dotrmrt3.gov.ph/news', home: 'https://dotrmrt3.gov.ph/news' },
};
const ADV_MON = { jan: 0, january: 0, enero: 0, feb: 1, february: 1, pebrero: 1, mar: 2, march: 2, marso: 2, apr: 3, april: 3, abril: 3, may: 4, mayo: 4,
  jun: 5, june: 5, hunyo: 5, jul: 6, july: 6, hulyo: 6, aug: 7, august: 7, agosto: 7, sep: 8, sept: 8, september: 8, setyembre: 8,
  oct: 9, october: 9, oktubre: 9, nov: 10, november: 10, nobyembre: 10, dec: 11, december: 11, disyembre: 11 };
const ADV_ALERT = /suspend|suspension|limited (?:operation|service|run)|limitado|provisional|technical (?:issue|problem|glitch)|glitch|aberya|delay|naantala|walang biyahe|no (?:train )?operations?\b|tigil|\bfault|unload|stalled|power (?:outage|interruption)|disrupt/;
const ADV_OK = /resum|back to normal|normal (?:na )?(?:ang )?(?:operations?|operasyon|ops)|balik[- ]normal|fully operational|restored/;
const ADV_NOTICE = /shorten|adjust|extend|operating hours|schedule|iskedyul|crowd control|libreng sakay|free ride|maintenance|\bclos(?:e|ed|ure|ing)\b|reopen|holiday|first trip|last trip|unang biyahe|huling biyahe/;
const advText = s => String(s || '').normalize('NFKC').replace(/<br\s*\/?>/gi, '\n').replace(/<\/p>/gi, '\n').replace(/<[^>]+>/g, ' ')
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n)).replace(/&#x([0-9a-f]+);/gi, (_, n) => String.fromCodePoint(parseInt(n, 16)))
  .replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#039;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;/g, ' ')
  .replace(/[ \t]+/g, ' ').replace(/\s*\n\s*/g, '\n').trim();
const mnlDay = t => { const d = new Date(t + 8 * H); return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()); };   /* Manila midnight, as a UTC day number */
/* Dates a notice names ("December 24 and 31, 2026", "Dec. 7 to 23", "Hunyo 12"), as Manila day numbers; the year defaults to the post's. */
function advDates(text, posted) {
  const out = [], y0 = new Date(posted + 8 * H).getUTCFullYear();
  const re = /\b(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|enero|pebrero|marso|abril|mayo|hunyo|hulyo|agosto|setyembre|oktubre|nobyembre|disyembre)\.?\s+(\d{1,2})((?:\s*(?:,|-|–|to|and|at|&|hanggang)\s*\d{1,2}\b(?!:))*)(?:,?\s*(20\d\d))?/gi;
  let m;
  while ((m = re.exec(text))) {
    const mo = ADV_MON[m[1].toLowerCase().replace(/\.$/, '')];
    if (mo == null) continue;
    let y = m[4] ? +m[4] : y0;
    const days = [+m[2], ...(m[3].match(/\d{1,2}/g) || []).map(Number)].filter(d => d >= 1 && d <= 31);
    if (!m[4] && mo < new Date(posted + 8 * H).getUTCMonth() - 6) y++;   /* "January 2" posted in December */
    const range = /-|–|to|hanggang/.test(m[3]);
    if (range && days.length === 2) for (let d = days[0]; d <= days[1]; d++) out.push(Date.UTC(y, mo, d));
    else for (const d of days) out.push(Date.UTC(y, mo, d));
  }
  return out;
}
/* One post → a notice the app shows, or null when it is not about service (or is old). */
function advItem(line, title, url, posted, body, now) {
  const text = advText(title + '\n' + body), low = text.toLowerCase();
  const alert = ADV_ALERT.test(low), notice = alert || ADV_NOTICE.test(low) || ADV_OK.test(low);
  if (!notice || !posted) return null;
  const today = mnlDay(now), age = now - posted;
  const days = advDates(text, posted).filter(d => Math.abs(d - mnlDay(posted)) < 120 * DAY);
  const ahead = [...new Set(days.filter(d => d >= today && d <= today + 10 * DAY))].sort((a, b) => a - b);
  const until = /until|hanggang/.test(low) && days.length ? Math.max(...days) : null;
  const ongoing = /starting|simula|beginning|effective|until|hanggang/.test(low) && days.some(d => d <= today) && age < 14 * DAY && !(until != null && until < today);
  if (!(age < DAY || ahead.length || (ongoing && age < 14 * DAY))) return null;
  if (days.length && !ahead.length && !ongoing && age >= 12 * H) return null;   /* names only past days */
  const sum = text.split('\n').slice(title ? 1 : 0).join(' ').replace(/The post .*? appeared first on .*$/i, '').replace(/\s*continue reading.*$/i, '').replace(/…|\u2026/g, '…').trim();
  const ok = ADV_OK.test(low);
  return { line, kind: ok ? 'ok' : alert && age < DAY ? 'alert' : 'notice', title: advText(title).slice(0, 160), url, at: posted,
    today: ahead.includes(today) || ongoing, dates: ahead.slice(0, 8).map(d => new Date(d).toISOString().slice(0, 10)), text: sum.slice(0, 280) + (sum.length > 280 ? '…' : '') };
}
function advRss(xml) {
  return xml.split(/<item[\s>]/).slice(1, 25).map(it => {
    const g = tag => { const m = new RegExp('<' + tag + '[^>]*>([\\s\\S]*?)</' + tag + '>').exec(it); return m ? m[1].replace(/^\s*<!\[CDATA\[([\s\S]*?)\]\]>\s*$/, '$1') : ''; };
    return { title: g('title'), url: advText(g('link')), at: Date.parse(g('pubDate')) || 0, body: g('content:encoded') || g('description'),
      cats: [...it.matchAll(/<category>\s*(?:<!\[CDATA\[)?([\s\S]*?)(?:\]\]>)?\s*<\/category>/g)].map(m => m[1]) };
  });
}
/* LRT-2's latest "Operations Status Update": trains running, headway, crowd control. */
function advLrta(posts, now) {
  const p = posts.find(x => x.cats.some(c => /operations status/i.test(c)) || /train operations report|operations (?:status )?update/i.test(advText(x.title + x.body)));
  if (!p || now - p.at > 18 * H) return null;
  const t = advText(p.body).replace(/The post [\s\S]*$/, '').trim(), low = t.toLowerCase();
  const num = re => { const m = re.exec(t); return m ? +m[1] : null; };
  const words = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, eleven: 11, twelve: 12 };
  let trains = num(/current status:[^\n]*?\(\s*(\d+)\s*\)\s*trains?/i) ?? num(/(\d+)\s+trains? (?:running|deployed)/i) ?? num(/trains currently deployed:\s*(\d+)/i) ?? num(/(\d+)\s+operational trains/i);
  if (trains == null) { const m = /\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b[^\n]{0,8}trains? running/i.exec(t); if (m) trains = words[m[1].toLowerCase()]; }
  const hw = /headway[^:\n]*:\s*([\d–-]+\s*min\w*)/i.exec(t);
  const crowdNow = /crowd control[^\n.]*(?:is currently in effect|currently implemented|now in effect)/i.test(t) && !/no crowd control measure is currently/i.test(t);
  return { at: p.at, url: p.url, trains, headway: hw ? hw[1].replace(/minutes?|mins?/i, 'min').trim() : null, crowd: crowdNow,
    alert: ADV_ALERT.test(low), text: t.split('\n').filter(s => /status|current|crowd|headway|trains/i.test(s)).slice(0, 4).join(' ').slice(0, 280) };
}
function advMrt3(html) {
  const out = [], i = html.indexOf('article-list'), s = i < 0 ? html : html.slice(i, i + 60000);
  for (const m of s.matchAll(/<a class="article-list__item" href="([^"]+)"[\s\S]*?details__date">([^<]+)<[\s\S]*?details__title">([^<]+)</g)) {
    const at = Date.parse(m[2] + ' 00:00 GMT+0800');
    out.push({ title: m[3], url: new URL(m[1], 'https://dotrmrt3.gov.ph/').href, at: at ? at + 9 * H : 0, body: '', cats: [] });   /* date only: count it as 9 AM */
    if (out.length >= 12) break;
  }
  return out;
}
async function advFetch(k) {
  const ctl = new AbortController(), tm = setTimeout(() => ctl.abort(), 8000);
  try {
    const r = await fetch(ADV_SRC[k].url, { headers: { 'User-Agent': ADV_UA, 'Accept': k === 'm3' ? 'text/html' : 'application/rss+xml, text/xml' }, signal: ctl.signal, cf: { cacheTtl: 300 } });
    if (!r.ok) throw new Error(ADV_SRC[k].url + ' ' + r.status);
    const body = await r.text();
    const posts = k === 'm3' ? advMrt3(body) : advRss(body);
    if (!posts.length) throw new Error(ADV_SRC[k].url + ' has no posts we can read');
    return posts;
  } finally { clearTimeout(tm); }
}
function advLine(k, posts, now, fetched, stale) {
  const S = ADV_SRC[k], all = posts.map(p => advItem(k, p.title, p.url, p.at, p.body, now)).filter(Boolean);
  const back = Math.max(0, ...all.filter(x => x.kind === 'ok').map(x => x.at));   /* "back to normal" closes the alerts posted before it */
  const items = all.filter(x => !(x.kind === 'alert' && x.at <= back))
    .filter(x => !(k === 'l2' && /train operations report/i.test(x.title) && x.kind === 'notice'))   /* the daily report is shown as ops, not as a notice */
    .sort((a, b) => (b.kind === 'alert') - (a.kind === 'alert') || b.today - a.today || b.at - a.at).slice(0, 4);
  const ops = k === 'l2' ? advLrta(posts, now) : null;
  const status = fetched == null ? 'unknown' : items.some(x => x.kind === 'alert') || ops?.alert ? 'alert' : items.some(x => x.kind === 'notice') || ops?.crowd ? 'notice' : 'ok';
  return { name: S.name, by: S.by, src: S.home, status, items, ops, checked: fetched, stale: !!stale };
}
async function advisories(req, env, ctx) {
  const cacheKey = new Request(new URL('/api/advisories', req.url).toString());
  const hit = await caches.default.match(cacheKey);
  if (hit) { const r = new Response(hit.body, hit); Object.entries(cors(req)).forEach(([k, v]) => r.headers.set(k, v)); return r; }
  await env.DB.prepare('CREATE TABLE IF NOT EXISTS advisories (src TEXT PRIMARY KEY, posts TEXT NOT NULL, at INTEGER)').run();
  const now = Date.now(), lines = {};
  await Promise.all(Object.keys(ADV_SRC).map(async k => {
    let posts, at = now, stale = false;
    try {
      posts = await advFetch(k);
      ctx.waitUntil(env.DB.prepare('INSERT OR REPLACE INTO advisories (src, posts, at) VALUES (?, ?, ?)').bind(k, JSON.stringify(posts.map(p => ({ ...p, body: String(p.body).slice(0, 4000) }))), now).run());
    } catch (e) {
      console.error('advisories', k, e && e.message || e);
      const row = await env.DB.prepare('SELECT posts, at FROM advisories WHERE src = ?').bind(k).first();
      if (row) { posts = JSON.parse(row.posts); at = row.at; } else posts = [];
      stale = true;
    }
    lines[k] = advLine(k, posts, now, stale && !posts.length ? null : at, stale);
  }));
  lines.pnr = { name: 'PNR', by: 'PNR', src: 'https://pnr.gov.ph/', status: 'off', items: [], checked: null, stale: false };
  lines.cr = { name: 'EDSA Carousel', by: 'DOTr', src: 'https://dotr.gov.ph/', status: 'unknown', items: [], checked: null, stale: false };
  const data = { at: now, lines };
  ctx.waitUntil(caches.default.put(cacheKey, new Response(JSON.stringify(data), { headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'public, max-age=' + ADV_TTL } })));
  return json(req, data, 200, { 'Cache-Control': 'public, max-age=120' });
}

/* ---------------- Commute Mo: live traffic (TomTom traffic flow tiles) ----------------
   GET /api/traffic/12/x/y gives TomTom's traffic flow vector tile (Mapbox vector tile, speed relative to free flow).
   Each tile is fetched at most once per 10 minutes per Cloudflare location and shared with everyone who asks, so the
   cost follows the roads people plan on, not the number of people. The phone reads the tile (assets/commute-traffic.js).
   204 = no live traffic (no TOMTOM_KEY, daily allowance used up, outside the Philippines, or TomTom failed): the app
   keeps its own light / moderate / heavy estimate. TRAFFIC_DAILY (default 6000) caps TomTom requests per Manila day,
   inside TomTom's free 200,000 traffic tile requests a month (Dec 2026). */
const TRAFFIC_TTL = 600, TRAFFIC_Z = 12;
let trafficV4 = false;   /* this key has no Orbis access: go straight to the version 4 tiles */
const lon2x = (lng, z) => Math.floor((lng + 180) / 360 * 2 ** z);
const lat2y = (lat, z) => { const s = Math.sin(lat * Math.PI / 180); return Math.floor((0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * 2 ** z); };
const inPH = (x, y, z) => x >= lon2x(116.5, z) && x <= lon2x(127, z) && y >= lat2y(21.3, z) && y <= lat2y(4.4, z);
async function trafficTile(req, env, ctx, z, x, y) {
  const none = (why, age = 300) => new Response(null, { status: 204, headers: { 'Cache-Control': 'public, max-age=' + age, 'X-Traffic': why, ...cors(req) } });
  if (z !== TRAFFIC_Z || !inPH(x, y, z)) return none('area', 86400);
  if (!env.TOMTOM_KEY) return none('off');
  const cacheKey = new Request(new URL(`/api/traffic/${z}/${x}/${y}`, req.url).toString());
  const hit = await caches.default.match(cacheKey);
  if (hit) { const r = new Response(hit.body, hit); Object.entries(cors(req)).forEach(([k, v]) => r.headers.set(k, v)); return r; }
  // the daily allowance (Manila day)
  const day = new Date(Date.now() + 8 * 3600e3).toISOString().slice(0, 10), cap = Number(env.TRAFFIC_DAILY || 6000);
  const used = await env.DB.prepare("SELECT n FROM rate WHERE key = 'tomtom' AND day = ? AND kind = 'tile'").bind(day).first();
  if (used && used.n >= cap) return none('quota', 600);
  ctx.waitUntil(env.DB.prepare("INSERT INTO rate (key, day, kind, n) VALUES ('tomtom', ?, 'tile', 1) ON CONFLICT (key, day, kind) DO UPDATE SET n = n + 1").bind(day).run());
  const key = encodeURIComponent(env.TOMTOM_KEY);
  let res = null;
  try {
    // TomTom Orbis traffic flow tiles (relative_speed); keys without Orbis access fall back to the older version 4 tiles (traffic_level)
    if (!trafficV4) res = await fetch(`https://api.tomtom.com/maps/orbis/traffic/flow/vector/tile/${z}/${x}/${y}?apiVersion=2&key=${key}`, { headers: { Accept: 'application/vnd.mapbox-vector-tile' } });
    if (trafficV4 || res.status === 403 || res.status === 404 || res.status === 400) {
      if (!trafficV4) ctx.waitUntil(env.DB.prepare("INSERT INTO rate (key, day, kind, n) VALUES ('tomtom', ?, 'tile', 1) ON CONFLICT (key, day, kind) DO UPDATE SET n = n + 1").bind(day).run());
      const was = trafficV4;
      res = await fetch(`https://api.tomtom.com/traffic/map/4/tile/flow/relative/${z}/${x}/${y}.pbf?key=${key}`);
      if (res.ok && !was) trafficV4 = true;
    }
  } catch (e) { console.error('traffic', e && e.message || e); return none('error', 60); }
  if (!res.ok) { console.error('traffic', res.status, (await res.text()).slice(0, 200)); return none(res.status === 429 ? 'quota' : 'error', res.status === 429 ? 600 : 60); }
  const body = await res.arrayBuffer();
  const out = new Response(body, { headers: { 'Content-Type': 'application/x-protobuf', 'Cache-Control': 'public, max-age=' + TRAFFIC_TTL, 'X-Traffic-At': String(Date.now()) } });
  ctx.waitUntil(caches.default.put(cacheKey, out.clone()));
  const r = new Response(body, out); Object.entries(cors(req)).forEach(([k, v]) => r.headers.set(k, v)); r.headers.set('Cache-Control', 'public, max-age=300');
  return r;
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
      if (p === '/api/advisories' && m === 'GET') return advisories(req, env, ctx);
      if ((r = /^\/api\/traffic\/(\d{1,2})\/(\d{1,7})\/(\d{1,7})$/.exec(p)) && m === 'GET') return trafficTile(req, env, ctx, Number(r[1]), Number(r[2]), Number(r[3]));
      if (p === '/api/trip' && m === 'POST') return tripMake(req, env, url);
      if (p === '/api/route-report' && m === 'POST') return routeReport(req, env);
      if (p === '/api/ride-count' && m === 'POST') return rideCount(req, env);
      if (p.startsWith('/api/auth/') || p.startsWith('/api/me/')) return syncRoute(req, env, p, m);
      if ((r = /^\/t\/([a-f0-9]{10})(\.png)?$/.exec(p)) && m === 'GET') {
        if (r[2]) return tripImage(req, env, ctx, r[1]);
        const d = await tripGet(env, r[1]);
        return d ? tripPage(env, url, r[1], d) : Response.redirect(site(env) + '/commute/', 302);
      }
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
        if (p === '/api/mod/route-reports' && m === 'GET') return modRouteReports(req, env, url);
        if (p === '/api/mod/ride-counts' && m === 'GET') return modRideCounts(req, env, url);
        if ((r = /^\/api\/mod\/route-report\/(\d+)$/.exec(p)) && m === 'POST') return modRouteReport(req, env, Number(r[1]));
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
