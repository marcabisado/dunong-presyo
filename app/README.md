# Commute Mo as a phone app

Commute Mo is one web app, presyo.dunong.org/commute/, that also installs as a phone app:

| Where | How | Files |
|---|---|---|
| Any phone browser | Installable web app (PWA): own home screen icon, opens full screen, works offline | `commute/manifest.webmanifest`, `commute/sw.js`, `assets/commute-pwa.js`, `assets/commute-icon-*.png` |
| Google Play and Apple App Store | One Capacitor app (`app/native/`, `android/` and `ios/`) that opens the same page, plus native background GPS and notifications so the get-off alert works with the phone locked | `app/native/`, workflows **Build the Android app** and **Build the iPhone app** |

Both store apps show the live site (`/commute/?app=native`), so a site update reaches the apps at once, with no new store upload. Upload a new store build only when the icon, name, colors, permissions or native plugins change. Pull requests that touch `app/native/` build both apps as a check.

## App mode

When Commute Mo runs as an app (installed from the browser, or the store apps), the page head adds `cm-am` to `<html>`: the Dunong bar, header text, footer, guides and sources are hidden, the options fold into one line, "Find a route" sits above the map, and the results scroll into view after a search. Short links at the bottom lead to the fare guide, popular routes and privacy page.

## Get-off alerts with the phone locked

In a browser the page can only follow GPS while the screen is on, so trip mode keeps the screen awake. In the store apps, `assets/commute-trip.js` uses the native plugins instead (found through `window.Capacitor`):
- `@capacitor-community/background-geolocation`: GPS keeps coming with the phone locked. On Android it shows a "Commute Mo: trip in progress" notification while a trip runs (required by Android). On iPhone the blue location pill shows.
- `@capacitor/local-notifications`: the two get-off alerts, on a loud pop-up channel on Android.
Google sign-in is hidden in the store apps, because Google does not allow its sign-in inside an app's web view; saved places stay on the phone there.

## Map

The street map is OpenFreeMap's vector tiles (free, no key, allows apps), drawn by MapLibre GL (`assets/maplibre/`, loaded only when a map shows) inside the Leaflet maps, by `assets/commute-basemap.js`. Without WebGL, or if OpenFreeMap can't be reached, it falls back to OpenStreetMap's raster tiles.

## Offline

`commute/sw.js` saves the planner page, its scripts and styles, and the route, place and fare data in `/data/commute/` the first time Commute Mo is opened with internet. After that, trips can be planned with no signal. Data packs loaded later (provinces, more places) are saved as they are used. The map only shows tiles the phone has already shown (at most 2,500 files, each kept a week); there is no bulk download, which both OpenFreeMap's and OpenStreetMap's terms limit. Sharing a trip needs internet.

Bump `VERSION` in `commute/sw.js` only to throw away every saved copy on every phone.

## Icon

From the Gemini icon (Dec 21, 2026), cropped to a full-bleed square: `app/store/commute-icon-1024.png` (App Store), `app/store/play-icon-512.png` (Google Play listing). `assets/commute-icon-maskable-*.png` keeps the pin inside the safe circle, so Android's adaptive icon masks (circle, squircle, teardrop) never cut it.

The "Commute Mo" wordmark (Gemini, for dark backgrounds) is cut out with a clear background in `app/store/wordmark-on-dark.png`. It is on the iPhone launch screen (icon above the wordmark) and the Google Play feature graphic `app/store/play-feature-1024x500.png`. Android's own launch screen can only show the icon on the navy color.

## Google Play: steps for the account owner

1. **Make a Google Play developer account** at play.google.com/console (US$25 once). A personal account must pass identity checks, and new personal accounts must run a **closed test with at least 12 testers for 14 days** before they can publish. An organization account (needs a D-U-N-S number) skips that test.
2. In the repository, **Settings > Secrets and variables > Actions > New repository secret**: `ANDROID_KEYSTORE_PASSWORD`, a long password you choose. Keep it in your password manager.
3. **Actions > Build the Android app > Run workflow** (build number 1, version 1.0.0). On this first run it makes your upload key: download **upload-key** from the run page within a day, open `ANDROID_KEYSTORE_B64.txt`, and paste its text into a new secret `ANDROID_KEYSTORE_B64`. Keep the file somewhere safe too.
4. Download **commute-mo-android**. In Play Console: **Create app** (name Commute Mo, App, Free), then fill **App content** (privacy policy: `https://presyo.dunong.org/pangako/`, ads: no, target audience 18+ or 13+, data safety and the rest: see `app/store-listing/forms.md`), the store listing (icon `app/store/play-icon-512.png`, feature graphic `app/store/play-feature-1024x500.png`, at least 2 phone screenshots), then upload the `.aab` to **Closed testing** (or Production for an organization account).
5. Play Console > **App content > Foreground service permissions**: declare **Location** for "following a trip the user started, to alert them before their stop" and give a short video link of trip mode (a phone screen recording is enough).
6. Each later upload: run the workflow again with the build number one higher.

## Apple App Store: steps for the account owner

1. **Join the Apple Developer Program** at developer.apple.com/programs (US$99 a year). As a person, or as an organization (needs a D-U-N-S number; the seller name shown is the organization's).
2. **developer.apple.com > Account > Membership**: copy the **Team ID** into the secret `APPLE_TEAM_ID`.
3. **appstoreconnect.apple.com > Users and Access > Integrations > App Store Connect API**: make a key with the **App Manager** role. Put its Key ID in `ASC_KEY_ID`, the Issuer ID in `ASC_ISSUER_ID`, and the whole text of the downloaded `.p8` file in `ASC_KEY_P8`.
4. **App Store Connect > Apps > + New App**: iOS, name Commute Mo, bundle ID `org.dunong.commutemo` (register it first under Certificates, Identifiers & Profiles > Identifiers if it is not offered), SKU `commutemo`.
5. **Actions > Build the iPhone app > Run workflow** (version 1.0.0). No Mac is needed: GitHub's Mac builds, signs and sends it. It shows in TestFlight after Apple processes it.
6. Fill the listing (6.9-inch iPhone screenshots, description, keywords, support URL, privacy policy `https://presyo.dunong.org/pangako/`, privacy answers: see `app/store-listing/app-store.md`), pick the build, and **Submit for Review**.

Apple can reject apps that are "just a website" (guideline 4.2). The native get-off alerts (background location and notifications, which a website can't do) and offline planning are the answer: say so in the review notes. Apple also checks the background location use: the review notes must show how to start a trip.
