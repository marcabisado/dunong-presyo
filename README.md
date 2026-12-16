# Dunong Presyo

Gas prices in Metro Manila, at presyo.dunong.org. Part of Dunong Asenso.

- **DOE weekly price ranges** for every NCR city, read from the Department of Energy's weekly monitoring file by `tools/doe_fetch.py` (GitHub Action `doe.yml`, Monday to Thursday). It rebuilds the guides and the weekly trend chart after each new week.
- **Driver price reports** per station, starting with Parañaque. Station list from OpenStreetMap (`tools/osm_stations.py`, Action `stations.yml`). Reports go to the Cloudflare Worker in `worker/`; setup steps are in `worker/README.md`.
- **Eight guides** in Taglish under `/guides/`, written in `tools/guides.py` and built by `tools/build.py`.
- `/pangako/` explains what is collected and how prices are checked. `/mod/` is the moderator page.

Run `python3 tools/build.py` after editing a guide or the shared header and footer snippets in `tools/snippets/`.
