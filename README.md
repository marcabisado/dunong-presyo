# Dunong Presyo

Dunong Presyo is its own strand of the Dunong brand, at presyo.dunong.org: free tools for checking prices. The home page (`index.html`) lists its apps, the guides and the promise page.

## Krudo

Krudo is the first Dunong Presyo app: gas prices in Metro Manila, at presyo.dunong.org/krudo/ (`krudo/index.html`, with `assets/app.js`).

- **DOE weekly price ranges** for every NCR city, read from the Department of Energy's weekly monitoring file by `tools/doe_fetch.py` (GitHub Action `doe.yml`, Monday to Thursday). It rebuilds the guides and the weekly trend chart after each new week.
- **Driver price reports** per station, starting with Parañaque. Station list from OpenStreetMap (`tools/osm_stations.py`, Action `stations.yml`). Reports go to the Cloudflare Worker in `worker/`; setup steps are in `worker/README.md`.
- **Eight guides** in Taglish under `/guides/`, written in `tools/guides.py` and built by `tools/build.py`.
- `/pangako/` explains what is collected and how prices are checked. `/mod/` is Krudo's moderator page. Reporter links look like `presyo.dunong.org/krudo/?r=CODE`; an old `presyo.dunong.org/?r=CODE` link forwards to Krudo.

## Building

Run `python3 tools/build.py` after editing a guide or the shared header and footer snippets in `tools/snippets/`. It fills in the home page, Krudo and the promise page, and keeps every page hidden from search while `HIDE_FROM_SEARCH` is on.
