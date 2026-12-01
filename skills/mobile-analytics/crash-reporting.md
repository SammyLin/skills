# Crash reporting: Sentry (default here) or Crashlytics

Analytics answers "what do people do"; crash reporting answers "where does the app break".
Keep them separate: Firebase Analytics for events, one crash tool for crashes, hangs and
non-fatal errors. Never log errors as Analytics events.

| | Sentry | Firebase Crashlytics |
|---|---|---|
| Use when | The owner already has a Sentry org (one place for iOS, Android, web, workers) | No Sentry; everything else is already in Firebase |
| Extra it gives | App hangs, MetricKit, performance traces, release health, one inbox across platforms | Free, lives next to Analytics in the Firebase console |
| Don't | Install both for the same app: two SDKs fight over the crash handler and double the upload work | |

## Sentry on iOS (SwiftUI)

1. **Project.** One Sentry project per app (platform `apple-ios`; Android `android`), in the
   owner's org. Create it in the Sentry UI or with the API
   (`POST /api/0/teams/<org>/<team>/projects/`, then `GET /api/0/projects/<org>/<project>/keys/`
   for the DSN). The DSN is public by design; it can live in the repo.
2. **SDK.** SPM `https://github.com/getsentry/sentry-cocoa`, product `Sentry`. In xcodegen:
   `packages:` + target `dependencies: [{package: Sentry}]`.
3. **DSN in config, not code.** Build setting `SENTRY_DSN` → Info.plist key `SENTRY_DSN =
   $(SENTRY_DSN)`. Empty DSN → don't start the SDK (lets forks and CI without the setting run).
4. **One module.** `CrashReporting.swift` is the only file that imports Sentry:
   - `SentrySDK.start` at launch with `dsn`, `environment` (`debug` / `testflight` /
     `production`; TestFlight = sandbox receipt or `AppTransaction` environment `.sandbox`),
     `releaseName` = `<bundle id>@<version>+<build>`, `sendDefaultPii = false`,
     `enableAppHangTracking = true`, MetricKit on, `tracesSampleRate` 0.1 or lower.
   - Don't start under XCTest (`XCTestConfigurationFilePath` in the environment) or in UI tests:
     test crashes would land in the real issue list.
   - `capture(error:)` for non-fatal errors that matter (save failed, purchase load failed). Not
     for expected states (offline, user cancelled).
   - No user ID unless the app has accounts; then the same opaque ID as Analytics, never email.
5. **Symbols.** Crash stacks are unreadable without dSYMs. Release builds use
   `DEBUG_INFORMATION_FORMAT = dwarf-with-dsym`; the release script uploads after archiving:
   `sentry-cli debug-files upload --org <org> --project <project> <archive>/dSYMs`. Token
   `SENTRY_AUTH_TOKEN` (scopes `project:releases`, `project:write`) comes from the environment,
   never the repo. No token or no `sentry-cli` → print a warning and keep releasing; wrap the
   upload in a timeout (`perl -e 'alarm 300; exec @ARGV' sentry-cli ...`) so a slow upload can't
   block TestFlight.
6. **Consent.** Crash reporting is App Functionality, not tracking: it does not wait for the EEA
   analytics consent. When the user turns off "share usage data", also turn off performance
   tracing (`tracesSampleRate = 0`); keep crash reports.
7. **Privacy.** `PrivacyInfo.xcprivacy`: Crash Data and Performance Data, purpose App
   Functionality, not linked, not tracking. App Store privacy label: Diagnostics (Crash Data,
   Performance Data), same answers. The privacy policy names Sentry as a processor.
8. **Verify.** A DEBUG-only launch argument (for example `-sentryTest`) sends
   `capture(message: "<app> sentry smoke test")`; run it once on the simulator with the SDK debug
   log on and confirm the event arrives in the project (environment `debug`). Remove nothing
   afterwards; the argument is DEBUG-only.

## Sentry on Android (Compose)

Gradle plugin `io.sentry.android.gradle` (uploads ProGuard/R8 mappings on `bundleRelease` when
`SENTRY_AUTH_TOKEN` is set) and `io.sentry:sentry-android`. DSN via `manifestPlaceholders` or
`<meta-data android:name="io.sentry.dsn">`; `io.sentry.auto-init` false under instrumented tests.
Same environment, release, PII and consent rules as iOS.

## Crashlytics (when there is no Sentry)

Firebase products `FirebaseCrashlytics` / `firebase-crashlytics`, the Crashlytics run script for
dSYMs on iOS, the Gradle plugin for mappings on Android. Collection off in debug, simulator and
tests (see [firebase-setup.md](firebase-setup.md) step 3). `recordError` for non-fatals.

## Dashboards

`crash_free_users` in `tracking-plan.yaml` `external_metrics` names its source: Sentry Release
Health (crash-free sessions / users per release) or Crashlytics. The Health and Release dashboards
link to that view instead of rebuilding it in Looker Studio.
