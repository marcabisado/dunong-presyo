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

## Building

Run `python3 tools/build.py` after editing a guide or the shared header and footer snippets in `tools/snippets/`. Also run it after changing any file in `assets/`: it adds `?v=<hash>` to every script and style link, because Cloudflare tells browsers to keep `/assets/` files for 4 hours and an unstamped change can show up with old scripts. It fills in the home page, Krudo and the promise page, and keeps every page hidden from search while `HIDE_FROM_SEARCH` is on.
