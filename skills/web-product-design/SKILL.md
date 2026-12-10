---
name: web-product-design
description: >-
  Build and improve a data-heavy web app (dashboards, observability, admin, internal tools) so it
  feels like a real product and stays flexible: one query layer under every page, built-in pages
  that are dashboards themselves, a consistent shell, every state designed (loading skeleton,
  empty, error, partial, first sync, stale, no data vs zero), honest numbers, caching and
  pagination, integrations with a setup flow, an audit trail, and a loop of independent product
  reviews with scores until both clear 8/10. Use when building or redesigning a web dashboard or
  SaaS-style tool, when the owner says it should feel like a product / 像一個產品 / 要很彈性, when
  pages look broken, frozen or noisy (大家以為當掉了, 畫面很醜, 一片錯誤), or before a PM review.
---

# web-product-design

A web app feels like a product when every page answers the same way: same header, same
states, same words, numbers you can trust, and nothing that looks frozen or broken. It feels
flexible when people can ask their own questions instead of waiting for a new page. Talk to the
user in their language. The owner decides product direction; you propose, build and prove.

## 0. Read what exists

- The spec (`docs/specs/product.md` or equivalent), the decision log, the component folder,
  the route list. Owner decisions are not yours to undo.
- Missing spec → write one before building: phases, what is explicitly out of scope (e.g. "no
  raw log storage, no arbitrary SQL"), the reference products. Commit it to the repo; a chat
  or a scratch folder does not survive a reboot.

## 1. Pick the references, then the spine

Name 2–3 products the owner already trusts (OpenObserve, Grafana, Datadog, Langfuse) and take
their *structure*, not their look:

- **One query layer.** Every source lands in a few tables or a catalog; one API answers
  `sources` and `query` (filter, group by, time bucket, aggregate, formula across queries A/B).
  Explore, panels, alerts and experiments all call it. A page that queries its own way is a
  page that cannot be reused.
- **Built-in pages are dashboards.** Home, quality, costs, service detail render from dashboard
  definitions marked built-in and read-only, with 「複製後自訂」. Then every built-in number can
  open in Explore, be copied, be added to someone's dashboard.
- **Panels are the unit.** Chart, table, KPI, list, text: each a panel type with an editor,
  variables (`$service`, `$env`), units from the field definition, thresholds, links.
- **Alerts read the same query** (including formulas), with a preview of the data before saving.

Flexibility is measured by "can the user answer a new question without us shipping a page".

## 2. Shell and consistency

- One `PageHeader` (title, ⓘ, time range, actions), one `EmptyState` (icon, one line, the next
  step as a button), one table look (right-aligned tabular numbers, one pager). grep for
  hand-made ones and replace them; a second style is how an app drifts.
- Global header owns time range and scope (e.g. service). Whatever it says is exactly what the
  panels query; sync both ways with dashboard variables.
- ⌘K finds pages, dashboards, entities and recent items; `?` lists shortcuts; preferences
  (language, theme, time zone, 24 h) apply everywhere; a notification center for async results.
- One name per concept across the app and both languages. Translate built-in dashboards and
  field names too, not only the chrome.

## 3. Every state, designed

A page is not done until each state is drawn in the same frame:

| State | Rule |
|---|---|
| Loaded | One primary action; the eye hits the answer first. |
| Loading | shadcn-style Skeleton in the loaded geometry. Opacity only: nothing slides up or pushes content. Over ~1 s, keep the skeleton and say what is loading. |
| First sync | Right after a connection is set up or changed: 「正在同步資料（首次約數分鐘）」 with progress per source (3/5). Fetch at once, don't wait for the next poll. Clear old errors. Failures during sync are retries, not alarms. |
| Empty | Same header; one line on why and the next step. |
| No data vs zero | An empty bucket is a gap in the line and 「無資料」, never 0. Division by zero is no data. |
| Partial | Each panel loads and fails on its own; one slow source never holds the page. |
| Error | Plain words, what to do, merged by cause, collapsible, never covering content, opaque in dark mode. Raw HTTP text goes behind 「看細節」. Only after real failure (e.g. 15 min), not on the first miss. |
| Stale | Keep the last good data with "as of 10:24" in ⓘ; the live indicator tells the truth. |
| Expired login | Its own state, said once, not a cascade of 403s. |

Long lists paginate or load lazily; nothing renders 5,000 rows, and nothing looks frozen.

## 4. Less text on screen

Metadata goes in ⓘ: period, sample size, source, delay, last update
(「2026-11 · n = 3,929 · Cloud Billing export（延遲數小時）· 更新於 21:52」). The screen keeps the
number and its label. Help sentences in editors and cards also move into ⓘ.

## 5. Honest numbers

- **One state, one source.** The status light, setup checklist, alert state, service columns and
  home cards all read the same health endpoint. Write an e2e that breaks a source and checks
  every place says the same thing.
- Units and formatting come from the field definition: tokens are not calls, ms are not tokens.
- Ratios show their n; small samples say so (「人工準確率 100%」 from 13 labels is not a fact).
- Estimates say 「估計」 and how (token × price table you can edit); unpriced rows show what was
  priced plus 「n 筆沒有單價」, not a blank.
- Don't mask identifiers (hostnames, agent names) with PII rules meant for free text.

## 6. Speed and caching

Budget: anything a person waits for answers in under 1 s (see the `api-latency` skill).

- Client: stale-while-revalidate request cache; prefetch the next likely page; never refetch what
  the header already has.
- Server: snapshots of expensive aggregates in the DB, served at once and refreshed in the
  background; ETag + gzip; push invalidation over SSE instead of polling every widget.
- Send SSE headers before opening slow sources, or the live light sits on 「連線中」.
- Perf budgets in CI (bundle size, first load, slowest route) so they don't regress quietly.

## 7. Motion

Motion explains a change the user caused (a drawer opening, a row deleted). Data arriving does
not move layout. Short, consistent, and off with `prefers-reduced-motion`.

## 8. Integrations

- Setup is steps: authorize → choose scope → **test** (each source queried for real, result per
  line) → enable. After enable, go to the page and show the first-sync state, not errors.
- Support the standard before the bespoke: an OTLP/HTTP receiver (protobuf and JSON, gzip,
  traces/metrics/logs) lets anything push. Map semantic conventions (GenAI `gen_ai.*`) to
  your model, cost, safety and reliability views.
- Keys are shown once, scoped (ingest only), revocable. The card shows the exact env vars to
  copy, the last received time, counts, and the last rejection reason. If a proxy (IAP) needs
  its own header, the card says so.
- Test the deployed path, not only localhost: real KMS responses, VPC-SC perimeters, IAP and
  ingress rules break things a dev server never sees.

## 9. Trust

Audit trail of what each person viewed, did and changed; roles with sensible defaults; secrets
never printed or logged; read-only built-ins so nobody breaks the shared view by accident.

## 10. Improve in rounds

1. Run an **independent PM review** (a fresh agent or person, not the builder) against the
   running app: real flows end to end, screenshots at 1440 and 375, light/dark, each language.
   It scores **product feel** and **flexibility** out of 10, lists P0/P1/P2 with page, problem,
   why, fix, screenshot, and "what it takes to reach 8".
2. Commit the review to `docs/specs/pm-review-N.md`; split items into lanes (backend, frontend,
   explore/query) with no shared files; each fix lands with an e2e and its own commit.
3. Next round first re-checks every old item as solved / partial / unsolved with evidence. Claims
   of "all fixed" are verified, not trusted.
4. Stop when both scores are ≥ 8 and no P0/P1 is open. Then deploy and look at it where users
   will.

A real run went 6.5/5 → 7.5/6.5 → 8.0/7.5 over three rounds; the last points came from
consistency ("one state, one source") and from turning fixed blocks into panels.

## 11. Verify

- Screenshot each changed page in every state from step 3 (hold requests to catch loading,
  break a source to catch error and first sync), at 1440 and 375, light and dark, each language.
  Look at each one yourself.
- Behind a login you can't do: the `web-validate` skill. Layout shift: skeleton geometry equals
  loaded geometry. Latency: `api-latency`.

Report per page: what changed, why, before/after screenshots, numbers for speed.
