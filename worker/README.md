# Krudo report API (Dunong Presyo): Cloudflare Worker + D1 + R2

The same Worker also serves Commute Mo: short trip links, route reports, saved-place sync and, since Dec 23, 2026, the opt-in ride counts (`POST /api/ride-count`, table `ride_counts`, read at `/api/mod/ride-counts`). The table is made on the first request; no setup is needed beyond deploying `worker.js`.

Krudo is the gas price app of Dunong Presyo, at presyo.dunong.org/krudo/. Its driver price reports, confirmations, "Mali ang presyo" flags, station suggestions and the moderator tools live in one small Worker with a D1 database and two R2 buckets. The DOE price ranges do not need the Worker: a GitHub Action saves them into `data/doe/` every week and the page reads them directly.

## Easiest: let GitHub set it up

The workflow `.github/workflows/deploy-worker.yml` ("Deploy the report server") does sections 1, 2 and 4 below by itself: it makes the D1 database, puts `worker.js` on Cloudflare as `presyo-api` at presyo-api.dunong.org with the nightly job, sets the secrets, loads the station lists, and can send one test report, check that it shows on the live map, and delete it. After that it runs again by itself whenever `worker/worker.js` changes on `main`. It never wipes data, so it is safe to run again.

What it needs from you, once:

1. **A Cloudflare API token.** Cloudflare › your profile › API Tokens › Create Token › template **Edit Cloudflare Workers** › Use template. Under Permissions press **+ Add more** and pick **Account › D1 › Edit**. Under Account Resources pick your account; under Zone Resources pick **Specific zone › dunong.org**. Continue to summary › Create Token, then copy it.
2. **Two repository secrets** (GitHub › this repo › Settings › Secrets and variables › Actions › New repository secret):
   - `CLOUDFLARE_API_TOKEN`: the token from step 1.
   - `MOD_KEY`: a long password of your own (16 characters or more). It opens presyo.dunong.org/mod/. Keep it on your own devices only.
3. **Run it:** Actions › Deploy the report server › Run workflow.

Optional secrets: `CLOUDFLARE_ACCOUNT_ID` (only if the token can see more than one account), `BACKUP_KEY` (to list or run backups by curl; otherwise a random one is made), `TURNSTILE_SECRET` (section 5). `SALT` is made once, the first time, and never changed.

**R2 (photos and nightly backups):** Cloudflare asks you to turn R2 on with a checkout in the dashboard before any bucket can be made, even on the free tier. If R2 is not on, the workflow skips the two buckets: reports, confirmations, flags and the moderator page all work, the photo field is hidden on Krudo, and there are no nightly copies (D1's own Time Travel can still restore the database). Turn R2 on later and run the workflow again to add them.

## By hand in the Cloudflare dashboard

Setup in the Cloudflare dashboard (same account as dunong.org, songs-api and damayan-api), about 20 minutes. Do the steps in order.

## 1. Database and buckets

1. **D1:** Storage & Databases › D1 SQL Database › Create › name `presyo`. Tables are made on the first request; no SQL to run.
2. **R2 for price board photos:** R2 Object Storage › Create bucket › `presyo-photos`. Keep it private (the Worker serves images at `/img/…`).
3. **R2 for backups:** Create bucket › `presyo-backup`.

## 2. The Worker

1. Workers & Pages › Create › Worker › name `presyo-api` › Deploy the hello-world, then **Edit code** › paste the whole of `worker.js` › Deploy.
2. **Bindings** (Settings › Bindings › Add):
   - D1 database, variable `DB`, database `presyo`
   - R2 bucket, variable `IMG`, bucket `presyo-photos`
   - R2 bucket, variable `BACKUP`, bucket `presyo-backup`
3. **Variables and secrets** (Settings › Variables and Secrets):
   - Secret `MOD_KEY`: a long random string. It opens presyo.dunong.org/mod/. Keep it on your own devices only.
   - Secret `BACKUP_KEY`: a long random string, for listing or running backups by curl.
   - Secret `SALT`: a long random string. It is mixed into the phone and address fingerprints, so the database never holds a real IP address.
   - Secret `TURNSTILE_SECRET`: from step 5 (optional, but do it before sharing the link widely).
   - Variable `SITE` = `https://presyo.dunong.org`
   - Variable `HOLD_MARGIN` = `3` (pesos outside the DOE brand range before a report waits for a confirmation)
4. **Cron trigger** (Settings › Triggers › Cron Triggers): `0 19 * * *` (3 AM Manila). Each night it copies the database to `presyo-backup`, deletes photos older than 30 days and clears old rate-limit rows.
5. **Custom domain** (Settings › Domains & Routes › Add › Custom domain): `presyo-api.dunong.org`. Wait until it shows Active.
6. Check: https://presyo-api.dunong.org/api/health should answer `{"ok":true}`.

## 3. The website (GitHub Pages) and DNS

1. Repo `marcabisado/dunong-presyo` › Settings › Pages › Source: Deploy from branch `main`, folder `/ (root)`. Custom domain: `presyo.dunong.org` (the `CNAME` file already says this). Leave **Enforce HTTPS** unchecked; Cloudflare gives the certificate.
2. Cloudflare › dunong.org › DNS › Add record: **CNAME** `presyo` → `marcabisado.github.io`, **Proxied ON**. SSL/TLS mode stays **Full** (not strict), as for the other Dunong sites.
3. Open https://presyo.dunong.org/ (the Dunong Presyo home page) and https://presyo.dunong.org/krudo/ (Krudo). On Krudo the DOE table shows right away; the station list is empty until step 4.

## 4. Load the station list

Open https://presyo.dunong.org/mod/, enter `MOD_KEY`, and press **I-load ang stations** under "Listahan ng stations". It loads the 85 Parañaque stations from OpenStreetMap (`data/stations/paranaque.json`). It is safe to press again; stations already loaded are skipped. Drivers can suggest missing stations, and they show up on the moderator page for approval.

## 5. Turnstile (bot check, free)

From GitHub: add the permission **Account › Turnstile › Write** to the `CLOUDFLARE_API_TOKEN` token (editing a token's permissions keeps the same token), then run **Actions › Turn on the bot check**. The first run makes the widget and prints its site key; put that key in `assets/config.js` (`turnstile: '…'`), run `python3 tools/build.py`, and push. Once the live site has it, run the action again: it puts the secret into the Worker and checks that a report without the bot check is refused. After that, the deploy workflow skips its test report.

By hand:

1. Cloudflare › Turnstile › Add widget: name `Krudo`, hostname `presyo.dunong.org`, mode **Managed**. Copy the site key and the secret key.
2. Secret key → Worker secret `TURNSTILE_SECRET`.
3. Site key → `assets/config.js` (`turnstile: '…'`), then push.

Until both are set, reports work without the bot check.

## How a report is checked

| Check | What happens |
|---|---|
| Same phone, same station and fuel within 3 hours | refused ("kaka-report mo lang") |
| More than 15 reports a day from one phone, or 200 from one internet address | refused for the day (mobile carriers share addresses, so the address limit is loose) |
| Price more than ₱3 outside that brand's DOE range for the city | saved as **Hinihintay ang kumpirmasyon**, not ranked, until another phone confirms the same price or a price board photo is added |
| Another phone reports the same price within 2 hours | counted as a confirmation |
| 3 "Mali ang presyo" flags | report hidden until the moderator looks |
| Reporter link from the moderator page | that phone's reports skip the hold (for trusted drivers, TODA officers, station staff) |
| Report from before the latest Tuesday price change, or older than 7 days | shown with a "Bago ang price change" or "Luma na" badge and not ranked |

Photos are JPEG only, up to 700 KB, made smaller on the phone (which also drops the location data), and can only be added by the same phone within 30 minutes.

## Commute Mo route reports

The "May mali o kulang na ruta? I-report" buttons on Commute Mo send a report to `POST /api/route-report`: what is wrong (route changed or gone, missing route, fare, stop or place, travel time, other), the rider's words, the ride's name, an optional email or number, and the trip they were looking at. Nothing is shown to other riders. They are listed on the moderator page under "Commute Mo: mga report sa ruta", where you mark one done (with an optional note), delete it, or delete it and ban the phone (the same ban list as Krudo).

Spam checks: the Turnstile bot check (when it is on), a hidden field that only bots fill (they get "ok" and nothing is saved), a form sent less than 3 seconds after it opened is refused, at most 2 links in the text, 8 reports a day per phone and 40 per internet address, and the same text from the same phone within a day is saved once. Contact details are cleared by the nightly job after 90 days. The table is `route_reports`, made on the first request like the others, and is in the nightly backup.
## Commute Mo: Google sign-in for saved places (optional)

Saved places (Home, Work, your own) and recent trips work with no setup: they stay on the phone. Signing in with Google only adds syncing between a person's phones and computers. Until the steps below are done, the sign-in link is hidden.

1. **Google OAuth client** (Google Cloud Console, console.cloud.google.com, any Google account):
   - Make a project (for example `Dunong Presyo`).
   - Google Auth Platform › Branding (the OAuth consent screen): app name `Commute Mo`, your support email, home page `https://presyo.dunong.org/commute/`, privacy page if you have one, authorized domain `dunong.org`. Audience: **External**, then **Publish app** (the basic sign-in scopes need no Google review).
   - Google Auth Platform › Clients › Create client › type **Web application**, name `Commute Mo`. Authorized JavaScript origins: `https://presyo.dunong.org` (add `http://localhost:8788` and `http://127.0.0.1:8788` for local testing). No redirect URI is needed. Create, then copy the **Client ID** (ends in `.apps.googleusercontent.com`). No client secret is used.
2. **GitHub repository variable** (Settings › Secrets and variables › Actions › **Variables** tab › New repository variable): `GOOGLE_CLIENT_ID` = that Client ID. It is not a secret.
3. Run **Actions › Deploy the report server › Run workflow** once. Check: https://presyo-api.dunong.org/api/auth/config shows the Client ID. The page picks it up within 6 hours (or at once in a new browser).

What the server keeps: a scrambled form of the Google account id, the saved list, and a random sign-in key per device (180 days). No email, name or picture. "Burahin ang naka-sync" on the page deletes the list and every sign-in key. The list is in the nightly backup like the other tables.

## Commute Mo: live traffic (optional, TomTom)

When someone plans a trip that leaves now, the app asks `GET /api/traffic/12/x/y` for TomTom's traffic flow tiles on the roads of the shown trips, and times each jeep, bus, UV and tricycle ride by how fast those roads are moving compared with an empty road. The Worker keeps each tile for 10 minutes and shares it with everyone, so TomTom is asked at most once per tile every 10 minutes no matter how many people use the app. Trains and the EDSA Carousel busway are not affected. With no key, over the allowance, or when TomTom fails, the app keeps its own light / moderate / heavy estimates.

1. Make a free account at [developer.tomtom.com](https://developer.tomtom.com/) and copy the API key it makes for you (Dashboard › Keys). No card is needed for the free tier.
2. GitHub › this repo › Settings › Secrets and variables › Actions › New repository secret: `TOMTOM_KEY` = that key.
3. Run **Actions › Deploy the report server** (or merge any change to `worker/worker.js`). It puts the key in the Worker.

The free tier (December 2026) includes 200,000 traffic tile requests a month. The Worker stops at `TRAFFIC_DAILY` requests a Manila day (default 6,000, about 180,000 a month) and then answers "no live traffic" until midnight. Metro Manila is about 20 tiles, so even with every tile asked for every 10 minutes from 5 AM to 11 PM it uses about 2,200 a day. Usage is counted in the D1 table `rate` (`key = 'tomtom'`).

## Backups

- Nightly into `presyo-backup/backups/YYYYMMDD/HHMM/`, one JSONL file per table; the last 35 runs are kept.
- Run one now: `curl -X POST -H "Authorization: Bearer BACKUP_KEY" https://presyo-api.dunong.org/api/backup/run`
- List: `curl -H "Authorization: Bearer BACKUP_KEY" https://presyo-api.dunong.org/api/backup`

## Commute Mo train status

`GET /api/advisories` reads the operators' own public pages: the LRTA feed (www.lrta.gov.ph/feed/, which includes LRT-2's "Operations Status Update" posts), the LRMC feed (lrmc.ph/feed/) and the DOTr MRT-3 news list (dotrmrt3.gov.ph/news). The answer is kept in the edge cache for 10 minutes, and the last good copy of each page is kept in the D1 table `advisories`, so a page that is down shows its last copy marked as old. Nothing to set up. PNR's site sits behind a bot check and DOTr/MMDA post EDSA Carousel notices only on Facebook, so those two are shown as links, not live status.

## Free plan limits (December 2026)

Workers: 100,000 requests a day. D1: 5 million row reads and 100,000 row writes a day. The station board is cached for 60 seconds, so a few thousand visitors a day stay well inside this.

## Local testing

`npx wrangler dev --local --var SITE:http://127.0.0.1:8788` in this folder, with a `.dev.vars` file holding test values for `MOD_KEY`, `BACKUP_KEY` and `SALT`, and the site served on port 8788. Then `python3 tests/api_test.py` and `python3 tests/browser_test.py`. The GitHub workflow `test.yml` does exactly this on every push and keeps the screenshots on the `test-shots` branch.
