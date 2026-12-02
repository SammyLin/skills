# app-store-release

English · [繁體中文](README.zh-TW.md)

One release flow for iOS apps on GitHub Actions with a self-hosted Mac: **merge into `main` ships a
TestFlight build; push a `vX.Y` tag on that commit to submit it for App Store review.**

The build number is `base + commit count`, so the same commit always gets the same number and the
submit job finds the right build from the tag alone. Store text (name, subtitle, keywords,
description, What's New) lives in the repo as one JSON file per locale and is written through the App
Store Connect API. Before anything is written, a pre-submit check stops on a tag that doesn't match
the version or isn't on main, a commit that never went to TestFlight, a missing or unchanged What's
New, or text over Apple's limits. Every script has a read-only mode that prints what it would change,
so the whole submit can be rehearsed, even while a version is in review.

`templates/` has the API helper, the submit and check scripts, a store-text linter, a one-time
exporter for apps already on the store, and both workflows.

In Claude Code use `/app-store-release`, or say "set up the release flow", "merge ships TestFlight,
tag submits", or "why did the submit attach the wrong build".

MIT.
