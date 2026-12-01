# Firebase / GA4 / BigQuery from zero

For an app with no `GoogleService-Info.plist` / `google-services.json` yet. The owner clicks
through the consoles; you hand them this as a numbered checklist in their language, with the app's
real bundle ID and package name filled in, and wait for the hand-back list at the end. Don't sign
in for them and don't create projects or apps with the Firebase CLI or the APIs. You do the code
side (SDK, config files in the build, debug switches) once the files arrive.

Console labels below are as of late 2026. If a label has moved, say what to look for, not where.

## 1. Firebase project (Firebase console)

- **One app, one Firebase project.** iOS and Android of the same app are two apps in that one
  project, so they share one GA4 property and one BigQuery dataset. A second app gets its own
  project.
- Create a new Firebase project → project name (the project ID under it can be edited now, never
  later) → Continue.
- Gemini in Firebase: optional, the owner's call.
- **Google Analytics: on.** Pick the existing Google Analytics account the owner keeps their apps
  in, or create one. A new account asks for the **Analytics location**, which sets the reporting
  time zone and currency; accept the data sharing settings and terms → **Create project**.
- After creation, in GA4 **Admin > Property details**, check the reporting time zone and currency.
  Use the owner's local time zone (it decides where "a day" ends in every daily chart) and the
  currency the stores pay out in. Changing the time zone later breaks day boundaries in history.

## 2. Register the apps

**iOS** (project overview → iOS+, or **Add app** → Apple):

- **Bundle ID**: exactly the Xcode **Bundle Identifier** of the Release config, case-sensitive,
  fixed after registration.
- **App nickname**: optional, e.g. "<App> iOS".
- **App Store ID**: the numeric ID from App Store Connect, if the app exists there; it can be added
  later in Project settings.
- **Register app** → **Download GoogleService-Info.plist**.

**Android** (**Add app** → Android):

- **Android package name**: the `applicationId` of the release build (not a `.debug` suffix).
- **App nickname**: optional.
- **Debug signing certificate SHA-1**: optional; needed only for Google Sign-In or phone auth. Analytics and Crashlytics don't need it. Add the release / Play app signing SHA-1
  later in Project settings if one of those comes in.
- **Register app** → **Download google-services.json**.

The owner skips the console's "Add Firebase SDK" and "Add initialization code" pages
(→ Next / Continue to console): you do that in code.

**Config files are not secrets** (Google calls them unique but non-secret identifiers). Commit
them to a private repo. In a public repo, keep them out of git (`.gitignore`) and supply them at
build time from CI secrets or a private location, so forks don't send events into the owner's
property.

## 3. Keep Debug, simulators and tests out of production data

Pick one per app and write it in `tracking-plan.yaml` `meta.internal_user_policy`.

| | (a) Separate dev project | (b) One project, collection off outside release |
|---|---|---|
| Setup | A second Firebase project `<app>-dev` with its own apps; one config file per build config (`Debug` / `Release`, `src/debug` / `src/release`) | Only the project from step 1 |
| Choose when | You will verify events in DebugView often, for a long time (several people, frequent tracking changes) | Default for a small personal app |
| DebugView | Debug builds, any time | A Release-config build run locally (collection on) with the debug flag below |

For (b), collection is off in:

- **Debug builds** (`#if DEBUG`; `BuildConfig.DEBUG`).
- **Simulators / emulators** (`#if targetEnvironment(simulator)`; on Android a debug build covers
  the emulator).
- **Unit and UI tests.** The XCTest host launches the app, and Android instrumented tests start the
  `Application`, so app startup runs `FirebaseApp.configure()` and sends whatever the tests stub,
  straight into production. The same goes for Crashlytics: test crashes land in the real crash list.
  Detect tests on iOS with `ProcessInfo.processInfo.environment["XCTestConfigurationFilePath"] != nil`.

How, with no code path that forgets it:

- iOS: don't call `FirebaseApp.configure()` in those cases, or set
  `FIREBASE_ANALYTICS_COLLECTION_ENABLED = NO` and `FirebaseCrashlyticsCollectionEnabled = NO` in
  Info.plist and call `Analytics.setAnalyticsCollectionEnabled(true)` /
  `Crashlytics.crashlytics().setCrashlyticsCollectionEnabled(true)` only in a real Release run.
- Android: Firebase initializes itself before `Application.onCreate`, so switch it off in the
  manifest per build type: `manifestPlaceholders` feeding
  `firebase_analytics_collection_enabled` and `firebase_crashlytics_collection_enabled`
  (`false` for debug, `true` for release).
- If consent also gates collection (SKILL.md step 3), "on" means release build and consent given.

DebugView (either option): iOS launch argument `-FIRDebugEnabled` (off: `-FIRDebugDisabled`);
Android `adb shell setprop debug.firebase.analytics.app <package>` (off: `.none.`). Events sent in
debug mode carry `debug_mode`; the GA4 **Developer traffic** data filter (step 4) keeps them out of
reports while DebugView still shows them.

## 4. GA4 property settings (GA4 Admin, property column)

- **Data retention** (Data collection and modification > Data retention; older UI: Data settings >
  Data retention): **Event data retention: 14 months** → Save. The default 2 months limits
  Explorations to 2 months back. It is not retroactive: set it on day one.
- **Data filters** (same section): set **Developer traffic** to Active once DebugView works. An
  active filter drops matching data for good; leave it in Testing until you've seen it work.
  **Internal traffic** filters match IP addresses, which mean little for phones: for apps, use the
  `is_internal` user property (TestFlight / internal testers) and filter it on every dashboard.
- **Key events** (Data display > Events, or Key events): mark the plan's `key_events` once each
  event has arrived at least once (from DebugView or the first release). Not retroactive; standard
  reports take up to 24h; 30 per standard property.
- **Custom definitions** (Data display > Custom definitions): every parameter and user property the
  plan marks for GA4, registered in the same change that ships it (SKILL.md step 2).

## 5. BigQuery export (GA4 Admin > Product links > BigQuery links)

The export goes to the **one GCP project where the owner keeps analytics for all apps**, not to
each app's Firebase project. Cross-app reports and Looker Studio then read one place, and billing
is one account.

If the owner has no such project yet (first app), they create one first and reuse it for every
later app. Before linking, in that GCP project: billing account attached, **BigQuery API** enabled (APIs &
Services > Library), and the owner has Owner on the project and Editor or above on the GA4
account. Without billing the export runs on the BigQuery sandbox (10 GB, tables expire): fine to
try, not to keep.

- **Link** → **Choose a BigQuery project** → that project → Confirm.
- **Data location**: the same region as the owner's other analytics datasets (queries can't join
  across regions; the location can't change once the dataset exists).
- **Configure data streams and events**: both app streams.
- **Include advertising identifiers for mobile app streams**: off, unless the plan does ad
  attribution.
- **Frequency**: **Daily** on; **Streaming** off (it is billed per GB and only matters for
  same-day numbers). Standard properties export up to 1 million events a day in Daily.
- Next → Submit. The first tables arrive within 24h; nothing before the link date is exported.

Result: dataset `analytics_<property id>` with `events_YYYYMMDD` tables. Set a **budget with
alerts** on that GCP project's billing account (Billing > Budgets & alerts) before dashboards
start querying it, and partition-filter every query on `_TABLE_SUFFIX`.

## 6. Store privacy labels

Fill these from `tracking-plan.yaml` in the same release that ships the SDK, and update them when
the plan adds a data type:

- **App Store Connect > App Privacy**: for Firebase Analytics, typically Identifiers (Device ID:
  the app instance ID) and Usage Data (Product Interaction), plus Purchases if purchase events are
  logged and Diagnostics (Crash Data, plus Performance Data with Sentry tracing) with Sentry or Crashlytics. Purpose **Analytics** (and App
  Functionality for crashes); **not linked to the user** unless the plan sets a user ID; **not used
  for tracking** unless the app uses the IDFA for ad attribution.
- **Play Console > App content > Data safety**: App activity (App interactions), Device or other
  IDs, App info and performance (Crash logs, Diagnostics) with Sentry or Crashlytics, approximate location
  (GA4 derives it from the IP); collected, not shared, encrypted in transit, purpose Analytics.
  Declare the advertising ID only if the manifest keeps it on.

Check each answer against what the app actually sends; the labels are the owner's legal statement.

## 7. Hand-back list

Ask the owner for exactly these, then go on with SKILL.md step 0:

1. `GoogleService-Info.plist` and `google-services.json` (and the dev project's pair under (a)).
2. Which option from step 3: (a) or (b).
3. Firebase project ID.
4. GA4 property ID (Admin > Property details).
5. BigQuery dataset name `analytics_<property id>` and the GCP project and region it is in.
6. Done or still open: retention 14 months, budget alert, privacy labels. The Developer traffic
   filter (Active only after DebugView works) and key events (after events arrive) come later.

Record 3–5 in `tracking-plan.yaml` `meta` (`firebase_project`, `ga4_property`, `bigquery_dataset`)
so later sessions don't ask again. In a public repo, keep them out of the committed plan.
