---
name: app-store-release
description: >-
  Use when setting up or fixing how an iOS app ships through GitHub Actions on a self-hosted Mac:
  "merge into main ships a TestFlight build, push a vX.Y tag submits for App Store review",
  commit-count build numbers, store text (name, subtitle, keywords, What's New) kept in the repo
  and written by the App Store Connect API, pre-submit checks, a read-only rehearsal of the submit.
  Also when a submit job attached the wrong build, a build number collides ("bundle version must be
  higher"), What's New was forgotten, or a release has to be tested while a version is in review.
  發版流程, 送審, 打標籤送審, 合併就發 TestFlight, build 號, 新功能說明, release flow, submit for review.
license: MIT
metadata:
  version: "1.0.0"
---

# app-store-release

One release flow for every iOS app: **merging into `main` ships a TestFlight build; pushing a tag
`v<MARKETING_VERSION>` on a commit that already has one submits it for review.** Nothing is bumped by
hand, nothing is submitted from a laptop, and every check that can stop a bad submission runs
before anything is written. Talk to the user in their language.

Templates are in `templates/` next to this file. They assume XcodeGen (`MARKETING_VERSION` in
`project.yml`), a self-hosted macOS runner that can sign, and the App Store Connect API key in the
runner's environment. Adapt paths, don't change the shape.

## The shape

| Piece | Rule |
|---|---|
| Build number | `BUILD_BASE + git rev-list --count HEAD`. The same commit always gets the same number, so the submit job finds the build to attach from the tag alone. Checkout with `fetch-depth: 0`; refuse to run on a shallow clone (the count is silently wrong). If App Store Connect already holds numbers above the commit count, set `BUILD_BASE` (e.g. 1000) once, in both workflows and `asc.py`. Never compute "latest + 1" from the API: a just-uploaded build is not visible for minutes, so two runs pick the same number. |
| TestFlight | `testflight.yml` on push to `main`. Pass the number to `xcodebuild archive CURRENT_PROJECT_VERSION=…`; the committed value only matters for local builds. Docs-only pushes skip it, **except the store-text folder**: the commit that updates What's New is the one you will tag, so it needs a build. Manual dispatch defaults to validate-only (`altool --validate-app`), which is how a branch is tested. |
| Store text | `docs/aso/<locale>.json`: `name`, `subtitle`, `privacyPolicyUrl` (app info) and `description`, `keywords`, `promotionalText`, `whatsNew`, `supportUrl`, `marketingUrl` (version). The repo is the source; nobody edits the web form. Adopting the flow on a live app: run `export_store_text.py` once, then a read-only prepare must say every locale is unchanged. |
| Submit | `appstore-submit.yml` on `push: tags: ['v*']`: `release_check.py` → `asc_submit.py --prepare` → `--submit`. A tag means submit. A manual run is read-only unless `submit=true`. |
| Read-only | `ASC_READ_ONLY=1` is checked in exactly one place, the API helper: every non-GET is printed, not sent. Every script gets a safe rehearsal for free, and nobody can forget a branch. |

## Pre-submit checks (`release_check.py`), all before any write

1. The tag equals `v` + `MARKETING_VERSION`, and the tagged commit is an ancestor of `origin/main`
   (a tag on a feature branch would ship untested code).
2. This commit's build (same formula) exists on App Store Connect. If not, the tag is on a commit
   that never went to TestFlight: tag the one you actually tried.
3. Every locale has `whatsNew`, and it differs from the live version's. Skip when nothing is live:
   Apple rejects What's New on an app's first version, so leave it `""` for 1.0.
4. `check_store_text.py`: 30/30/100/170/4000 limits, no empty keyword terms, https URLs, no emoji.

## What `asc_submit.py` must handle (each of these bit us)

- **A version in review or live can't be edited.** If `MARKETING_VERSION` already exists in a
  non-editable state, stop with "bump the version". This guard is also what makes pushing a tag
  against an in-review version a safe end-to-end test.
- A new version has **no review contact**: copy it from the latest version that has one.
- Name/subtitle live on the **app info**, and a new version opens an editable copy: pick the info
  whose state is not `READY_FOR_SALE`/`READY_FOR_DISTRIBUTION`.
- Write only fields that differ (PATCH the diff, POST missing locales). The output then doubles as a
  readable diff in read-only mode.
- Waiting for processing can exceed the 20-minute token lifetime: refresh the JWT every 15 minutes.
- A failed run can leave a `READY_FOR_REVIEW` review submission: reuse it instead of creating another.
- Screenshots are left alone (a new version inherits them); replacing them is a separate script.

## Workflow gotchas

- `GITHUB_ENV` only reaches **later** steps. If the check and the submit run in one step, compute
  `BUILD_NUMBER` again there.
- In bash, `echo "$BUILD（…"` with a full-width character right after the name prints garbage (the
  multibyte bytes get read into the variable name). Write `${BUILD}`.
- `${{ cond && '0' || '1' }}` works because `'0'` is a non-empty, truthy string.
- `paths-ignore` accepts `!pattern` to re-include a folder; order matters (exclude, then re-include).
- altool prints `ERROR: … CDUploaderStateInfoResumeFilePath … doesn't exist` on success; trust
  `UPLOAD SUCCEEDED`. A new build appears in the API minutes later: poll, don't fail.
- Only one build per version can be in external Beta review; if the workflow also sends builds to an
  external group, print that failure, don't fail the job.
- Guard free disk before archiving (an archive needs 3-6 GB; fail early with a clear message).
- Load keys from a runner-only env file, never from a personal shell profile; mask the IDs.

## Adopting it in an app

1. Read the app's current release path (scripts, workflows, how the build number is set, where store
   text lives, external TestFlight groups) and list what changes. Keep existing extras (external
   testers, dSYM upload) and drop only what the new flow replaces, such as manual build bumps or a
   second submit script.
2. Copy `templates/` into the app (scripts next to its other release scripts, workflows into
   `.github/workflows/`), set `APP_ID`, `PROJECT_YML`, `ASO_DIR`, `BUILD_BASE`, and the runner env path.
   Make `release.sh` honour `BUILD_NUMBER`.
3. Store text: `export_store_text.py` (live app), or write the JSON (new app). Add a `whatsNew` key to
   every locale.
4. Verify, in this order, without touching what's in review:
   - locally `release_check.py --tag v<version>`: expect check 2 to fail on an unbuilt commit, and a
     wrong tag to fail check 1;
   - locally `ASC_READ_ONLY=1 asc_submit.py --prepare` and `--submit` (`BUILD_NUMBER=` an existing
     build): every locale "unchanged" after an export; the writes only printed;
   - on GitHub, the TestFlight workflow on the branch in validate-only mode: version and build number
     as expected, Apple validation passes;
   - after merge, the first real TestFlight run, then poll the API until that build is `VALID`;
   - a read-only manual run of the submit workflow on `main`.
5. Document the flow in the app's CLAUDE.md/README (merge = TestFlight, tag = submit, where What's
   New lives, how to rehearse).

Ask before: pushing a tag (it is a real submit), merging, or anything that writes to a version that
is in review. Show What's New to the owner before tagging.
