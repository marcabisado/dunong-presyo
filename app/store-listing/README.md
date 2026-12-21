# Store listing for Commute Mo

- `play-tl.md`, `play-en.md`: Google Play name, short and full descriptions (Filipino default, English translation).
- `app-store.md`: App Store name, subtitle, promotional text, keywords, URLs, privacy label and review notes.
- `forms.md`: draft answers for Play Console's content rating, target audience, data safety and other forms. Check them before you submit.
- `screenshots/`: six captioned phone screenshots per store and language, taken from the app on Dec 21, 2026 (SM North EDSA to Makati).
  - `play-tl/`, `play-en/`: 1080 x 1920 (Google Play phone screenshots)
  - `ios-tl/`, `ios-en/`: 1320 x 2868 (App Store 6.9-inch iPhone; Apple scales them for smaller iPhones)
  - Order: 1 route and fare, 2 map, 3 get-off alert, 4 trip mode, 5 saved places, 6 offline.
- Icon and feature graphic are in `../store/`.

Retake the screenshots after a big change to the page: the script that made these runs the planner in headless Chrome with a fake GPS (see the PR that added this folder).
