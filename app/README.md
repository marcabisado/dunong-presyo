# Commute Mo as a phone app

Commute Mo is one web app, presyo.dunong.org/commute/, that also installs as a phone app:

| Where | How | Files |
|---|---|---|
| Any phone browser | Installable web app (PWA): own home screen icon, opens full screen, works offline | `commute/manifest.webmanifest`, `commute/sw.js`, `assets/commute-pwa.js`, `assets/commute-icon-*.png` |
| Google Play | Trusted Web Activity built with Bubblewrap | `app/android/twa-manifest.json`, workflow **Build the Android app** |
| Apple App Store | Capacitor shell that opens the same page (App-Bound Domain, so offline works) | `app/ios/`, workflow **Build the iPhone app** |

Both store apps show the live site, so a site update reaches the apps at once, with no new store upload. Upload a new store build only when the icon, name, colors or the wrapper change.

## Offline

`commute/sw.js` saves the planner page, its scripts and styles, and the route, place and fare data in `/data/commute/` the first time Commute Mo is opened with internet. After that, trips can be planned with no signal. Data packs loaded later (provinces, more places) are saved as they are used. The map only shows tiles the phone has already shown (at most 1,500, each kept a week), because OpenStreetMap's tile policy does not allow bulk downloads. Sharing a trip needs internet.

Bump `VERSION` in `commute/sw.js` only to throw away every saved copy on every phone.

## Icon

From the Gemini icon (Dec 21, 2026), cropped to a full-bleed square: `app/store/commute-icon-1024.png` (App Store), `app/store/play-icon-512.png` (Google Play listing). `assets/commute-icon-maskable-*.png` keeps the pin inside the safe circle, so Android's adaptive icon masks (circle, squircle, teardrop) never cut it.

The "Commute Mo" wordmark (Gemini, for dark backgrounds) is cut out with a clear background in `app/store/wordmark-on-dark.png`. It is on the iPhone launch screen (icon above the wordmark) and the Google Play feature graphic `app/store/play-feature-1024x500.png`. Android's own launch screen can only show the icon on the navy color.

## Google Play: steps for the account owner

1. **Make a Google Play developer account** at play.google.com/console (US$25 once). A personal account must pass identity checks, and new personal accounts must run a **closed test with at least 12 testers for 14 days** before they can publish. An organization account (needs a D-U-N-S number) skips that test.
2. In the repository, **Settings > Secrets and variables > Actions > New repository secret**: `ANDROID_KEYSTORE_PASSWORD`, a long password you choose. Keep it in your password manager.
3. **Actions > Build the Android app > Run workflow** (build number 1, version 1.0.0). On this first run it makes your upload key: download **upload-key** from the run page within a day, open `ANDROID_KEYSTORE_B64.txt`, and paste its text into a new secret `ANDROID_KEYSTORE_B64`. Keep the file somewhere safe too.
4. Download **commute-mo-android**. In Play Console: **Create app** (name Commute Mo, App, Free), then fill **App content** (privacy policy: `https://presyo.dunong.org/pangako/`, ads: no, target audience 18+ or 13+, data safety: location used on the phone only, not collected), the store listing (icon `app/store/play-icon-512.png`, feature graphic `app/store/play-feature-1024x500.png`, at least 2 phone screenshots), then upload the `.aab` to **Closed testing** (or Production for an organization account).
5. Play Console > **Test and release > App integrity > App signing**: copy the **SHA-256 certificate fingerprint**. Send it with the upload key SHA-256 from the run's summary, so both go into `/.well-known/assetlinks.json`. Until that file is live, the app shows a small browser bar at the top.
6. Each later upload: run the workflow again with the build number one higher.

## Apple App Store: steps for the account owner

1. **Join the Apple Developer Program** at developer.apple.com/programs (US$99 a year). As a person, or as an organization (needs a D-U-N-S number; the seller name shown is the organization's).
2. **developer.apple.com > Account > Membership**: copy the **Team ID** into the secret `APPLE_TEAM_ID`.
3. **appstoreconnect.apple.com > Users and Access > Integrations > App Store Connect API**: make a key with the **App Manager** role. Put its Key ID in `ASC_KEY_ID`, the Issuer ID in `ASC_ISSUER_ID`, and the whole text of the downloaded `.p8` file in `ASC_KEY_P8`.
4. **App Store Connect > Apps > + New App**: iOS, name Commute Mo, bundle ID `org.dunong.commutemo` (register it first under Certificates, Identifiers & Profiles > Identifiers if it is not offered), SKU `commutemo`.
5. **Actions > Build the iPhone app > Run workflow** (version 1.0.0). No Mac is needed: GitHub's Mac builds, signs and sends it. It shows in TestFlight after Apple processes it.
6. Fill the listing (6.9-inch iPhone screenshots, description, keywords, support URL, privacy policy `https://presyo.dunong.org/pangako/`, privacy answers: location not collected), pick the build, and **Submit for Review**.

Apple can reject apps that are "just a website" (guideline 4.2). In the review notes, say that Commute Mo plans trips fully offline, uses the phone's location for the start point, and is built for phones. Phone features such as the "get off" alert make a rejection less likely; add them before submitting if they are ready.
