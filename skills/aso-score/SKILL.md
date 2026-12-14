---
name: aso-score
description: >-
  Use when checking how well an App Store or Google Play listing is optimized, before or after
  changing its name, subtitle, short description, description, promotional text, screenshots or
  preview video: scores each element red/yellow/green the way AppTweak's ASO Score does, gives the
  Texts / Visuals / Details sub-scores and the overall score, and ranks the fixes by how much they
  raise it. Works on a live store URL, an App ID or package name, or draft copy. Also for "ASO
  score", "AppTweak score", "is my listing optimized", ASO 分數, 商店頁優化, 上架文案檢查.
license: MIT
metadata:
  version: "1.0.0"
---

# aso-score

Score a store listing like AppTweak's ASO Report. The rules here are reverse-engineered from
AppTweak, not its official formula: always call the result an estimate. Talk to the user in their
language.

The score checks whether a listing follows store best practice (fields filled, enough characters,
visuals present). It does not predict downloads or ranking; say so once at the end.

## 1. Collect the listing

Input is a store URL, an App ID, a package / bundle id, or draft copy (draft mode scores only the
text fields it is given).

**iOS**
- iTunes Lookup API: `https://itunes.apple.com/lookup?id=<id>&country=<cc>` (the user's storefront,
  `tw` if unsure) → name, description, `screenshotUrls`, `fileSizeBytes`, `averageUserRating`,
  `userRatingCount`, `currentVersionReleaseDate`.
- Subtitle, promotional text and preview videos are not in the API: read
  `https://apps.apple.com/<cc>/app/id<id>` with WebFetch or a browser.
- The keyword field is private; check it only if the user gives it.

**Google Play**
- `https://play.google.com/store/apps/details?id=<package>&hl=<lang>` → title, short description,
  full description, screenshot count, promo video, feature graphic, rating, rating count, last
  updated, size.

A field you could not read is left out of the JSON (or `null`): it is not scored, and the report
says so. Never guess a value.

## 2. Score with the script

Write the listing to a JSON file in the shape shown at the top of `aso_score.py`, then:

```bash
python3 aso_score.py listing.json            # report
python3 aso_score.py listing.json --json     # for further processing
```

Characters are counted one per code point (a CJK character, a letter, a punctuation mark and a space
each count 1). Always use the script's numbers; do not score by hand.

## 3. The rules (what the script implements)

Green = 1, yellow = 0.5, red = 0.

**iOS**

| Group | Element | Limit | Green | Yellow | Red |
|---|---|---|---|---|---|
| Texts | Name | 30 | ≥ 24 | 16–23 | ≤ 15 |
| Texts | Subtitle | 30 | ≥ 26 | 13–25 | ≤ 12 |
| Texts | Promotional text | 170 | ≥ 1 | empty | — |
| Texts | Description | 4000 | ≥ 1000 | 501–999 | ≤ 500 |
| Visuals | Screenshots | 10 | ≥ 5 | 1–4 | 0 |
| Visuals | Preview video | 3 | ≥ 1 | — | 0 |
| Details | Size | — | ≤ 200 MB | > 200 MB (no cellular download) | — |
| Details | Ratings | — | average ≥ 4.0 | 3.0–3.9 | < 3.0 or none |
| Details | Versions | — | updated ≤ 90 days ago | 91–180 days | > 180 days |

Apple Watch: AppTweak shows it red for apps without a Watch app, but it does not change the score,
so it is not scored here. Do not suggest building a Watch app for the score.

**Google Play** (provisional: not yet calibrated against AppTweak; say so in the report)

| Group | Element | Limit | Green | Yellow | Red |
|---|---|---|---|---|---|
| Texts | Title | 30 | ≥ 24 | 16–23 | ≤ 15 |
| Texts | Short description | 80 | ≥ 64 | 1–63 | empty |
| Texts | Full description | 4000 | ≥ 1000 | 1–999 | empty |
| Visuals | Screenshots | 8 | ≥ 5 | 1–4 | 0 |
| Visuals | Promo video | 1 | present | — | missing |
| Visuals | Feature graphic | 1 | present | — | missing |
| Details | Size, ratings, versions | as iOS | | | |

**Sub-scores and overall**
Each is a weighted sum × 100; an element that could not be read drops out and the rest are
re-weighted.

- Texts, iOS: name 0.2 · subtitle 0.4 · promotional text 0.2 · description 0.2. The subtitle counts
  double: it is the best single text fix. Google Play (provisional): title 0.3 · short description
  0.4 · full description 0.3.
- Visuals, iOS: screenshots 0.64 · preview video 0.36. Google Play (provisional): screenshots 0.5 ·
  promo video 0.25 · feature graphic 0.25.
- Details: ratings 0.62 · size 0.19 · versions 0.19. An app with no ratings loses most of this group;
  the fix is asking for ratings in the app, not copy.
- Overall: texts 0.34 · visuals 0.27 · details 0.39.

Fitted on three apps, these reproduce every AppTweak sub-score exactly and the overall score within
1 point.

## 4. Checks that are not scored

The script reports the mechanical ones; add the rest from reading the listing.

- iOS keyword field: commas only, no spaces, ≤ 100 characters, no words already in the name or
  subtitle (Apple indexes the three together, so repeats waste space).
- No other company's trademark or a competitor's app name in any field (App Review Guideline 2.3.7).
- iOS descriptions are not indexed for search: a green description means complete, not better ranked.
- Copy that contradicts the app (free-tier limits, prices, features it does not have) is flagged.
- A listing with subscriptions keeps its subscription terms paragraph.

## 5. Report

In this order, short:

1. One line: overall score (estimate) and the weakest group.
2. The element table: element, current state, light, why.
3. Sub-scores with their arithmetic.
4. The three fixes that raise the score most: what to change and the new overall score, recomputed
   with the script on the changed JSON (never estimated).
5. Unscored check findings.
6. One line: an AppTweak-style estimate, not AppTweak's own score, and not a download forecast.

For text fixes, propose actual copy only from what the app does (its current listing, release
notes, the user); never invent features to reach a character count.

## 6. Calibration

The rules come from testing an education app (Taiwan App Store, iPhone) in AppTweak's ASO Report on
2026-11-30, using its "Test a new …" boxes:

| Field | Characters → light |
|---|---|
| Name | 11 red · 15 red · 24 green · 30 green |
| Subtitle | 17 yellow · 23 yellow · 25 yellow (one other 25-character test was green) · 26 green · 28 green |
| Promotional text | 0 yellow · 54 green |
| Description | 742 yellow · 904 yellow · 1039 green |
| Summary | Texts 40% (name red, other three yellow) · Visuals 64% (5 screenshots green, video red) · Details 100% (Apple Watch red) · Overall 70; the script gives 38 / 64 / 100 / 67 |

Second app, a shopping-deals app (Taiwan App Store, iPhone), 2026-11-30:

| Field | Characters → light |
|---|---|
| Name | 13 red · 25 green |
| Subtitle | 19 yellow · 26 green |
| Promotional text | 0 yellow · 49 green |
| Description | 1242 green |
| Summary | Texts 50% · Visuals 64% (6 screenshots, no video) · Details 100% · Overall 73; the script gives 50 / 64 / 100 / 71 |

Third app, a theme-park planning app (Taiwan App Store, iPhone), 2026-11-30:

| Field | Characters → light |
|---|---|
| Name | 11 red |
| Subtitle | 12 red |
| Promotional text | 28 green |
| Description | 485 red |
| Summary | Texts 20% · Visuals 64% · Details 38% (no ratings, Apple Watch red) · Overall 39 |

The three summaries pin the weights in section 4: text weights from 40 / 50 / 20, the ratings
weight from 38, and the group weights from 70 / 73 / 39.

When AppTweak shows a light or a score that disagrees with the script, add the data point to this
table and adjust `aso_score.py` and section 3 together. Once Google Play has measured data, drop
"provisional".
