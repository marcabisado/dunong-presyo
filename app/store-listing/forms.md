# Google Play Console forms: draft answers

These are drafts from what the app does today (Dec 21, 2026). Read each before you submit: you are the one declaring them.

## App access
All functionality is available without special access (no sign-in in the app).

## Foreground service permissions
Declare **Location**: "While a trip the user started is running, the app follows the phone's location to alert them before their stop, also with the phone locked. A notification shows the whole time; ending the trip stops it." Play asks for a short video: record the phone screen starting a trip, locking the phone and the alert arriving.

## Location permissions
The app asks only for location while in use (no "Allow all the time"), so the background location declaration does not apply.

## Ads
No, the app does not contain ads.

## Content rating (IARC questionnaire)
- Category: **Reference, News, or Educational**? No. Pick **All Other App Types** (utility/navigation).
- Violence, sexuality, language, controlled substances, gambling, crude humor: **No** to all.
- Does the app let users interact or exchange content with each other? **No**. (Route reports go only to the moderators, not to other users. Sharing a trip uses the phone's own share sheet.)
- Does the app share the user's current physical location with other users? **No**.
- Does the app allow users to purchase digital goods? **No**.
- Expected rating: **Everyone / 3+** (PEGI 3, ESRB Everyone).

## Target audience and content
- Target age groups: **18 and over** (also tick 13 to 17 if you want students; that adds a check that nothing is aimed at children, which is fine here). Do **not** tick under 13, so the Families policy does not apply.
- Could the app unintentionally appeal to children? **No**.

## Data safety
- Does your app collect or share any of the required user data types? **Yes** (only for sign-in and reports).
- Is all user data encrypted in transit? **Yes** (HTTPS only).
- Do you provide a way for users to request that their data be deleted? **Yes**: reports and shared trips are removed on request (contact on presyo.dunong.org/pangako/).

These are for the Play app, which has no sign-in (Google sign-in is only on the website).

| Data type | Collected | Shared | Optional? | Purpose |
|---|---|---|---|---|
| App activity > Other user-generated content (route reports) | Yes | No | Optional | App functionality |
| Personal info > Email address / Phone number | Yes, only if typed in the optional "contact" box of a route report | No | Optional | Developer communications (to follow up on the report) |
| Location > Approximate location | Yes, only when the person shares a trip or sends a report that starts at "my location" (rounded to about 100 m or a nearby landmark) | No | Optional | App functionality |
| Location > Precise location | **No**: GPS (also in the background during a trip) is used on the phone only, never sent | | | |
| App info and performance (crash logs, diagnostics) | No | | | |

Notes:
- Cloudflare Web Analytics on the site counts page views without cookies or personal data; Google treats that as not collected.
- "Shared" means given to a third party. Nothing is.
- Before answering, check `/pangako/` says the same thing (it describes saved places, sign-in and reports).

## Government apps
No, not a government app. (Commute Mo is not a DOTr or LTFRB app.)

## Financial features
None.

## Health
None.

## News app
No.
