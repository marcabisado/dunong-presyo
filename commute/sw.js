/* Commute Mo offline helper (service worker). Made by Dunong (https://dunong.org).
   Lives at /commute/sw.js, so it looks after /commute/ and every page under it (the planner, /commute/ruta/, /commute/pamasahe/).
   - The planner page and every /assets/ file it uses are saved when the worker installs, together with the route,
     place and fare data in /data/commute/, so trips can be planned with no signal.
   - Pages: the network first (so updates show at once), the saved copy when offline.
   - /assets/ files carry ?v=<hash>, so a saved one never goes stale: saved copy first.
   - /data/commute/: the saved copy at once, refreshed in the background (data packs loaded later are saved the same way).
   - Map tiles (OpenFreeMap vector tiles, its style, fonts and icons; tile.openstreetmap.org when there is no WebGL): only
     what the phone has already shown is kept (no bulk download, per both tile policies), at most MAX_TILES files, each reused for up to a week.
   Requests to the report server (presyo-api.dunong.org) and anything else are left alone.
   Bump VERSION only to throw away every saved copy. */
const VERSION = 'v1';
const SHELL = 'cm-shell-' + VERSION, DATA = 'cm-data-' + VERSION, TILES = 'cm-tiles-' + VERSION;
const PAGE = '/commute/';
const CORE_DATA = ['/data/commute/osm-routes.json', '/data/commute/jeepney-routes.json', '/data/commute/places.json', '/data/commute/extra-routes.json', '/data/commute/search/index.json',
  '/data/commute/towns.json', '/data/commute/packs/index.json', '/data/commute/bus-stops.json'];   // the place search files (19 MB in all) are saved as they are used
const MAX_TILES = 2500, TILE_DAYS = 7;
const KEEP_HOSTS = ['fonts.googleapis.com', 'fonts.gstatic.com', 'dunong.org'];   // fonts and the Dunong logos in the top bar

// every /assets/ file and manifest a page links to
function assetsOf(html) {
  const out = new Set(['/commute/manifest.webmanifest']);
  for (const m of html.matchAll(/(?:src|href)=["'](\/assets\/[^"'#]+)["']/g)) out.add(m[1]);
  return [...out];
}

async function saveShell() {
  const cache = await caches.open(SHELL);
  const res = await fetch(PAGE, { cache: 'no-cache' });
  if (!res.ok) throw new Error('page ' + res.status);
  const html = await res.clone().text();
  await cache.put(PAGE, res);
  const want = assetsOf(html);
  await Promise.all(want.map(u => cache.match(u).then(hit => hit || cache.add(u))));
  // drop old versions of assets this page no longer uses (other saved pages keep only what is still in the list)
  for (const req of await cache.keys()) {
    const p = new URL(req.url).pathname + new URL(req.url).search;
    if (p.startsWith('/assets/') && !want.includes(p)) await cache.delete(req);
  }
}

async function saveData() {
  const cache = await caches.open(DATA);
  await Promise.all(CORE_DATA.map(u => cache.match(u).then(hit => hit || cache.add(u))));
  // the regional route packs are small (under 0.5 MB together), so all of them are saved too
  try {
    const idx = await (await cache.match('/data/commute/packs/index.json')).json();
    await Promise.all((idx.packs || []).map(k => '/data/commute/packs/' + k.key + '.json').map(u => cache.match(u).then(hit => hit || cache.add(u).catch(() => {}))));
  } catch (err) {}
}

self.addEventListener('install', e => {
  e.waitUntil(Promise.all([saveShell(), saveData()]).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k.startsWith('cm-') && ![SHELL, DATA, TILES].includes(k)) await caches.delete(k);
    await self.clients.claim();
    tell({ type: 'cm-ready' });
  })());
});

async function tell(msg) {
  for (const c of await self.clients.matchAll({ type: 'window' })) c.postMessage(msg);
}

// pages: network first, saved copy when offline
async function page(req) {
  const cache = await caches.open(SHELL);
  try {
    const res = await fetch(req);
    if (res.ok && res.type === 'basic') {
      const url = new URL(req.url);
      const key = url.pathname;   // ?from=&to= opens the same page
      cache.put(key, res.clone());
      if (key === PAGE) res.clone().text().then(html => Promise.all(assetsOf(html).map(u => cache.match(u).then(hit => hit || cache.add(u).catch(() => {}))))).catch(() => {});
    }
    return res;
  } catch (err) {
    const url = new URL(req.url);
    return (await cache.match(url.pathname)) || (await cache.match(PAGE)) || Response.error();
  }
}

// versioned assets: saved copy first
async function asset(req) {
  const cache = await caches.open(SHELL);
  const hit = await cache.match(req);
  if (hit && !new URL(req.url).search) {   // no ?v= (manifest, icons, Leaflet pictures): use it, and refresh it for next time
    fetch(req).then(res => res.ok && cache.put(req, res)).catch(() => {});
    return hit;
  }
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    // offline and this exact version was never saved: any saved version of the same file is better than nothing
    const path = new URL(req.url).pathname;
    for (const k of await cache.keys()) if (new URL(k.url).pathname === path) return cache.match(k);
    return Response.error();
  }
}

// route data: saved copy at once, refreshed in the background
async function data(e) {
  const req = e.request, cache = await caches.open(DATA);
  const key = new URL(req.url).pathname;
  const hit = await cache.match(key);
  const fresh = fetch(req).then(res => {
    if (res.ok) return cache.put(key, res.clone()).then(() => res);
    return res;
  });
  if (hit) {
    e.waitUntil(fresh.catch(() => {}));
    return hit;
  }
  return fresh.catch(() => Response.error());
}

// map tiles: only the ones already seen, reused for a week, kept when offline
async function tile(req) {
  const cache = await caches.open(TILES);
  const hit = await cache.match(req.url);
  const age = hit ? Date.now() - Number(hit.headers.get('x-cm-saved') || 0) : Infinity;
  if (hit && age < TILE_DAYS * 864e5) return hit;
  try {
    // ask in CORS mode, so the saved copy is a normal response (Leaflet asks in no-cors mode, whose copies take far more room)
    const res = await fetch(req.url, { mode: 'cors', credentials: 'omit' });
    if (res.ok) {
      const body = await res.blob();
      const h = new Headers(res.headers); h.set('x-cm-saved', String(Date.now()));
      const keep = new Response(body, { status: 200, headers: h });
      await cache.put(req.url, keep.clone());
      trimTiles(cache);
      return keep;
    }
    return hit || res;
  } catch (err) {
    return hit || Response.error();
  }
}

let trimming = false;
async function trimTiles(cache) {
  if (trimming) return; trimming = true;
  try {
    const keys = await cache.keys();
    for (let i = 0; i < keys.length - MAX_TILES; i++) await cache.delete(keys[i]);   // oldest first
  } finally { trimming = false; }
}

// Google Fonts and Dunong logos: saved copy first (the page looks right offline)
async function keep(req) {
  const cache = await caches.open(SHELL);
  const hit = await cache.match(req);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res.ok || res.type === 'opaque') cache.put(req, res.clone());
    return res;
  } catch (err) { return Response.error(); }
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === self.location.origin) {
    if (req.mode === 'navigate') { if (url.pathname.startsWith('/commute/')) e.respondWith(page(req)); return; }
    if (url.pathname.startsWith('/assets/') || url.pathname === '/commute/manifest.webmanifest') return e.respondWith(asset(req));
    if (url.pathname.startsWith('/data/commute/')) return e.respondWith(data(e));
    return;
  }
  if (url.hostname === 'tile.openstreetmap.org' || url.hostname === 'tiles.openfreemap.org') return e.respondWith(tile(req));
  if (KEEP_HOSTS.includes(url.hostname) && (url.hostname !== 'dunong.org' || url.pathname.startsWith('/assets/'))) return e.respondWith(keep(req));
});

// the page can ask for every core data file to be saved again (the "update offline data" link)
self.addEventListener('message', e => {
  if (e.data && e.data.type === 'cm-refresh') {
    e.waitUntil((async () => {
      const cache = await caches.open(DATA);
      await Promise.all(CORE_DATA.map(u => fetch(u, { cache: 'no-cache' }).then(r => r.ok && cache.put(u, r)).catch(() => {})));
      tell({ type: 'cm-ready' });
    })());
  }
});
