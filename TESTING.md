# Local validation

The redesigned Expo web application was tested against a real local Flask server using Python 3.12, the pinned backend requirements, the original Expo SDK 52 lockfile, and headless Chromium. Browser tests used fictional accounts and a disposable runtime database. No test accounts are bundled.

## Backend smoke test

From the repository root, after installing the Python requirements:

```bash
python tests/smoke_backend.py
```

The test creates a temporary backend copy and database without altering your existing account records. It verifies the 36 modules and 343 topic records, the recommendation filters, credentialed CORS, both registration roles, saved and taught modules, recommendations, profile updates, cross-account update rejection, and session login/logout.

## Web smoke test

Install the optional testing dependency in your Python environment:

```bash
pip install playwright
python -m playwright install chromium
```

Start the backend and web frontend using the README instructions, **in a disposable copy of the project with a fresh runtime database**. The following test creates fictional users and changes their records. Do not run it against your ordinary or production database.

```bash
python tests/smoke_ui.py
```

Use `--screenshots path/to/folder` to retain screenshots in a particular folder, or `--browser-executable path/to/chromium` to use an existing compatible Chromium binary. The default browser URL is `http://127.0.0.1:8081`; when using the production export with its localhost API default, use `--base-url http://localhost:8081` to keep authentication cookie hostnames consistent.

## Browser journeys

- Student: registration including final year dropdown, module search and save, dashboard, original summaries with explicit unvalidated labels and topic drilldown, absence of Analysis tabs, and back buttons, Generator preference selections in dark mode, real recommendation retrieval in Personal, hide/show, profile editing, logout and login.
- Teacher: registration without student-only year field, module search and taught-module selection, dashboard, real stored feedback generation, short and long feedback forms with Markdown rendering, dark mode, module/topic detail navigation and teacher Settings.
- Shared: light and dark themes, matching authentication flow and navigation.

**Result (summary-restoration revision):** Expo production export, all focused browser journeys, backend smoke tests and temporal audit passed. The browser used localhost for both frontend and backend; no unhandled page errors were observed. Restored module and topic summaries were visible, labelled unvalidated, and plot tabs remained absent.

See [actual interface screenshots](ui-screenshot/interface), [light wireframes](ui-screenshot/wireframes/light) and [dark wireframes](ui-screenshot/wireframes/dark). The wireframes illustrate the design; the actual screenshots use the seeded data, not design mock values.

## Temporal data audit

Run the separate research audit (requires pandas; no models or API calls):

```bash
python -m pip install pandas
python tests/audit_temporal.py
```

The audit extracts the original notebook functions in isolation and uses small synthetic **test fixtures only** to demonstrate these issues:

- Module sentiment/emotion charts and topic emotion charts group the full dataframe rather than the intended subset.
- Topic sentiment filtering uses regular-expression substring matching: `Course Material` also includes `Course Material and Understanding`, while unescaped parentheses in `Course Engagement and Course Feelings(Sentiment)` can exclude the exact label. Topic summary/aggregate functions similarly use substring membership on string-encoded labels. Exact module and parsed-list topic membership resolves both counterexamples, but the original review-level input (`final_fully_processed.csv`) is absent, so the historic figures cannot be revalidated.
- The consecutive-month helper counts review rows, not distinct calendar months. The original module improvement date uses the largest increase rather than the last; its claim of increasing counts is unconditional and its emotion improvement uses counts of arbitrary emotion categories.
- The module narrative's sentiment/emotion fields actually describe the latest month, not all reviews. The most-discussed-topic field is computed across the selected module's reviews and is retained only from the recognised non-mock summary template.
- The original educator prompts include a hard-coded or random time trend. Explicit trend passages are conservatively filtered from the stored short and long advice before delivery; the remaining AI-generated advice is presented as illustrative, not as verified evidence. This is a display safeguard, not a re-generation or full semantic verification.

The 508 previously restored chart image assets and their mappings are removed from the current application package. No replacement charts or invented measurements are supplied. All 16 notebooks and the original seed/processed CSVs are byte-identical to the preceding delivered project. The backend continues to mask image-reference fields. Original module and topic summaries are restored verbatim in the interface, labelled unvalidated historical output. The 11 known mock module records are labelled demo data. Topic aggregate percentages and deterministic recommendations are retained explicitly as legacy prototype estimates; their correctness against individual reviews remains unverified. The backend smoke test checks exact API lookup, byte-equivalent original summary text for all 343 stored topic records and all 36 module records, and suppression of plot references.

## Scope and limitations

Validation covers the focused browser journeys, not every possible interaction or native iOS/Android builds. The temporal-data audit covers identified source-code failure modes and safe display behaviour, not empirical recomputation on the unavailable review-level input. The original backend persists name and year through Settings, not role or email changes. The explanatory external module link still has no supplied destination. Live Gemini calls and notebook model inference were not tested or changed.

This is a local academic prototype, not a security-audited production application. Confirm the dataset redistribution terms before publishing. Never commit local user records or API credentials. If the old repository was public, review the original account-containing history separately.
