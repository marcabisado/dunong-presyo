# Dunong Presyo

Dunong Presyo is its own strand of the Dunong brand, at presyo.dunong.org: free tools for checking prices. The home page (`index.html`) lists its apps, the guides and the promise page.

## Krudo

Krudo is the first Dunong Presyo app: gas prices in Metro Manila, at presyo.dunong.org/krudo/ (`krudo/index.html`, with `assets/app.js`).

- **DOE weekly price ranges** for every NCR city, read from the Department of Energy's weekly monitoring file by `tools/doe_fetch.py` (GitHub Action `doe.yml`, Monday to Thursday). It rebuilds the guides and the weekly trend chart after each new week.
- **Driver price reports** per station, starting with Parañaque. Station list from OpenStreetMap (`tools/osm_stations.py`, Action `stations.yml`). Reports go to the Cloudflare Worker in `worker/`; setup steps are in `worker/README.md`.
- **Station map** (`assets/map.js`, Leaflet in `assets/leaflet/`): a pin for every station with its latest price for the chosen fuel (green for the three cheapest, blue for fresh reports, brown for old or unconfirmed ones, gray where there is no report yet; tapping a pin shows every fuel's price, the DOE range, "I-report" and directions). The street map uses OpenStreetMap's tiles under their tile policy. When the report server can't be reached, the map still shows the stations from `data/stations/<city>.json` with DOE ranges. The **Satellite** button appears only after an ArcGIS Location Platform API key is put in `esriKey` in `assets/config.js` (Esri World Imagery through the static basemap tiles service; check the tile path and the credit line when the key is added, and add Esri to the map sentence on `/pangako/`).
- **Eight guides** in Taglish under `/guides/`, written in `tools/guides.py` and built by `tools/build.py`.
- Krudo's "Promos ng gas" section lists brand promos that are running or about to start, with the kind, dates, conditions and a link to the brand's, bank's or DOE's own page. A promo leaves the list the day after its end date. Promos are added and edited on the moderator page; `data/promos.json` holds the starting list, which the deploy job loads (it never overwrites moderator edits) and Krudo shows if the server can't be reached. No job fetches promos by itself, because DOE's summaries are PDFs and each brand's promo page is different.
- `/pangako/` explains what is collected and how prices are checked. `/mod/` is Krudo's moderator page. Reporter links look like `presyo.dunong.org/krudo/?r=CODE`; an old `presyo.dunong.org/?r=CODE` link forwards to Krudo.

## ₱20 na Bigas, Padala Check, Presyo ng Papeles

Three tools that need no user reports, each a page built from `tools/apps.py` with its script in `assets/`:

- `/bigas/` (`assets/bigas.js`): who can buy the DA's ₱20 rice, how to register for the QR, and the monthly saving.
- `/padala/` (`assets/padala.js`): domestic padala fees from each company's official rate table (Cebuana, Palawan, LBC, Western Union, GCash), with a tip when splitting a send is cheaper. **Re-check the tables** in `PadalaData` when a company changes its rates, and update `checked`.
- `/papeles/` (`assets/papeles.js`): official fees for common government documents, and which are free for first-time jobseekers under RA 11261.

Their guides are in `tools/guides_topics.py`, three per tool, each with a Tagalog page under `/guides/` and an English page under `/en/guides/` (linked with hreflang; the page follows the visitor's saved language). Every guide lists its sources, official ones first. Facts are as of December 17, 2026.

Utang Check was merged into Dunong Asenso's Hiram (asenso.dunong.org/hiram/) on December 17, 2026. Its old addresses (`/utang/` and its three guides in both languages) are forwarding pages written by the build from `REDIRECTS` in `tools/guides_topics.py`.

## Building

Run `python3 tools/build.py` after editing a guide or the shared header and footer snippets in `tools/snippets/`. Also run it after changing any file in `assets/`: it adds `?v=<hash>` to every script and style link, because Cloudflare tells browsers to keep `/assets/` files for 4 hours and an unstamped change can show up with old scripts. It fills in the home page, Krudo and the promise page, and keeps every page hidden from search while `HIDE_FROM_SEARCH` is on.

## Commute Mo (`/commute/`)

Enter a start and a destination and Commute Mo shows the fastest, cheapest and fewest-rides way to get there by jeepney, city bus, UV Express, P2P, provincial bus, EDSA Carousel, LRT-1, LRT-2 and MRT-3, with the fare for every ride and the travel time in light, moderate and heavy traffic. It runs entirely in the browser (`assets/commute.js`, page built from `tools/apps.py`). A Leaflet map (OpenStreetMap tiles) lets people tap to pin the start (A) and destination (B), drag the pins, and see the chosen trip drawn by mode. Results show the fastest trip open and up to five alternative routes collapsed below it (tagged Cheapest or Fewest rides), with the time and fare of every ride and walk. Jeeps are labeled traditional or modern where OpenStreetMap says so; train fares use a beep card, with the single journey price shown on LRT legs.

- Coverage: Metro Manila plus Bulacan, Pampanga, Cavite and Laguna (town and city centers from OpenStreetMap place nodes are searchable).
- Guide pages (for search): `/commute/ruta/` lists 28 popular trips, each with its own page at `/commute/ruta/<slug>/` (fastest steps, other options, fare, time by traffic, link that opens the trip in the planner via `?from=&to=`), and `/commute/pamasahe/` is a 2026 fare guide. They are built by `tools/commute_pages.py` from `data/commute/trips.json`, which `tools/commute/trips.py` makes by running the real planner in headless Chrome; rerun it after changing routes or fares. Commute Mo and these pages also get English twins under `/en/` (`apps.to_english`), linked with hreflang.
- Places: `data/commute/places.json` holds about 12,700 named malls, hospitals, schools, churches, markets, terminals, town and barangay halls, subdivisions and barangays from OpenStreetMap, each labeled with its city from admin boundaries. Rebuild with `tools/commute/places.py`.
- More places for search: `data/commute/search/` holds about 300,000 more named places (shops and convenience stores, eateries, buildings, streets, banks, clinics, schools, churches, offices and transit stops) from Overture Maps release 2026-12-16.0: Overture Places (Meta, Foursquare and others, CDLA-Permissive-2.0) plus OpenStreetMap streets, named buildings, land use and transit (ODbL). Files are split by region (`ncr`, `r3` Central Luzon, `r4a` Calabarzon) and the first letter or two of the name, so the app downloads only the files for what is typed. Names already in `places.json` and same-name entries within 250 m (1.5 km for streets) are dropped; same names in one city get the nearest street. Rebuild with `python3 -I tools/commute/overture.py /tmp/ov` (reads only the needed parts from Overture's S3 bucket) then `python3 -I tools/commute/search.py /tmp/ov data/commute/places.json data/commute/search` (needs pyarrow, scipy, shapely).
- Routes: `data/commute/osm-routes.json` (OpenStreetMap, ODbL, exported Dec 20, 2026 via Overpass; the four provinces were exported per province with `area["name"=...]["admin_level"="4"]`) and `data/commute/jeepney-routes.json` (DOTC 2015 GTFS as kept by Sakay.ph, used as a marked fallback). Rebuild with `tools/commute/osm.py` and `tools/commute/mk.py`.
- Fares: LTFRB PUV rates effective Sept 28, 2026; provincial aircon bus (LTFRB, March 2026); LRT-1 LRMC matrix (April 2025); LRT-2 and MRT-3 50% off for all since March 23, 2026. Tricycle fares, the UV Express 4 km minimum, untagged P2P fares and the traffic speeds are estimates and are marked in the app.
- Not a DOTr or LTFRB app; do not brand it as one.
