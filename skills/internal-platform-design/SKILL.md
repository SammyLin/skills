---
name: internal-platform-design
description: >-
  Build and improve an internal platform that many services plug into (observability, AI or
  data governance, cost and usage hubs, ops consoles: the OpenObserve / Grafana / Datadog /
  Langfuse kind) so it feels like a product and stays flexible: a service registry and
  onboarding path, standard ingest (OTLP, webhooks) and pull integrations, one query layer under
  every page, built-in pages that are dashboards, per-service views, every state designed
  (first sync, no data vs zero, plain errors), honest numbers, caching, audit, and independent
  PM review rounds scored until 8/10. Use when building such a platform, when the owner says it
  should feel like a product / 像 OpenObserve / 要很彈性 / 讓多個服務串接, when its pages look
  broken, frozen or noisy, or before a PM review. Not for consumer web apps, marketing sites or
  single-purpose CRUD tools.
license: MIT
metadata:
  version: "1.0.0"
---

# internal-platform-design

An internal platform is a product whose users are other teams and whose data comes from other
services. It feels like a product when every page answers the same way and every number can be
trusted. It is flexible when a new service can plug in, and a person can ask a new question,
without the platform team shipping a page. Talk to the user in their language. The owner decides
product direction; you propose, build and prove.

## When this applies

| Fits | Does not fit (use something else) |
|---|---|
| Many services send or expose data; people slice it by service, env, time | A consumer app or site: brand, conversion, onboarding funnels matter more |
| Users build their own views, alerts, comparisons | A single-purpose CRUD tool with fixed screens |
| Operators need to trust status and numbers across sources | A one-off report or a static dashboard |

For a consumer web app, keep only sections 4–8 (states, less text, honest numbers, speed, motion).

## 0. Read what exists

- The spec (`docs/specs/product.md` or equivalent), the decision log, the component folder,
  the route list. Owner decisions are not yours to undo.
- Missing spec → write one before building: phases, what is explicitly out of scope (e.g. "no
  raw log storage, no arbitrary SQL"), the reference products. Commit it to the repo; a chat
  or a scratch folder does not survive a reboot.

## 1. Services are the first dimension

- **Registry.** Every service has an id, owners, environments, how it calls models or APIs
  (call path), and the names it appears under in each source (labels, OTel `service.name`,
  callers). Pages filter and group by it; the header holds the current service.
- **Aliases, not code.** Sources disagree on names (`run-x-d-ase1-svc-…run.app`, `x-svc`,
  caller key names). Map them with alias rules (exact, prefix, regex) the user can edit, and
  show 「N 個名稱還沒對應」 with one-click add. Nothing silently lands in "unmapped".
- **Onboarding path.** A new service goes: register → connect a source (push key or pull
  connection) → first data seen → governance checklist. Each step shows its state.

## 2. Pick the references, then the spine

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

## 3. Shell and consistency

- One `PageHeader` (title, ⓘ, time range, actions), one `EmptyState` (icon, one line, the next
  step as a button), one table look (right-aligned tabular numbers, one pager). grep for
  hand-made ones and replace them; a second style is how an app drifts.
- Global header owns time range and scope (e.g. service). Whatever it says is exactly what the
  panels query; sync both ways with dashboard variables.
- ⌘K finds pages, dashboards, entities and recent items; `?` lists shortcuts; preferences
  (language, theme, time zone, 24 h) apply everywhere; a notification center for async results.
- One name per concept across the app and both languages. Translate built-in dashboards and
  field names too, not only the chrome.

## 4. Every state, designed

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

## 5. Less text on screen

Metadata goes in ⓘ: period, sample size, source, delay, last update
(「2026-11 · n = 3,929 · Cloud Billing export（延遲數小時）· 更新於 21:52」). The screen keeps the
number and its label. Help sentences in editors and cards also move into ⓘ.

## 6. Honest numbers

- **One state, one source.** The status light, setup checklist, alert state, service columns and
  home cards all read the same health endpoint. Write an e2e that breaks a source and checks
  every place says the same thing.
- Units and formatting come from the field definition: tokens are not calls, ms are not tokens.
- Ratios show their n; small samples say so (「人工準確率 100%」 from 13 labels is not a fact).
- Estimates say 「估計」 and how (token × price table you can edit); unpriced rows show what was
  priced plus 「n 筆沒有單價」, not a blank.
- Don't mask identifiers (hostnames, agent names) with PII rules meant for free text.

## 7. Speed and caching

Budget: anything a person waits for answers in under 1 s (see the `api-latency` skill).

- Client: stale-while-revalidate request cache; prefetch the next likely page; never refetch what
  the header already has.
- Server: snapshots of expensive aggregates in the DB, served at once and refreshed in the
  background; ETag + gzip; push invalidation over SSE instead of polling every widget.
- Send SSE headers before opening slow sources, or the live light sits on 「連線中」.
- Perf budgets in CI (bundle size, first load, slowest route) so they don't regress quietly.

## 8. Motion

Motion explains a change the user caused (a drawer opening, a row deleted). Data arriving does
not move layout. Short, consistent, and off with `prefers-reduced-motion`.

## 9. Integrations

- Setup is steps: authorize → choose scope → **test** (each source queried for real, result per
  line) → enable. After enable, go to the page and show the first-sync state, not errors.
- Decide push or pull per source with the owner, and write it down. Push (the service sends
  OTLP to the platform) scales to many services and needs a reachable ingest endpoint; pull
  (the platform reads an API or a log store) needs credentials and network to each source.
  Cross-network push usually means firewall, proxy (IAP) and perimeter (VPC-SC) rules on both
  sides: plan them in the same change, and prove the path with the first real 200.
- Support the standard before the bespoke: an OTLP/HTTP receiver (protobuf and JSON, gzip,
  traces/metrics/logs) lets anything push. Map semantic conventions (GenAI `gen_ai.*`) to
  your model, cost, safety and reliability views.
- Keys are shown once, scoped (ingest only), revocable. The card shows the exact env vars to
  copy, the last received time, counts, and the last rejection reason. If a proxy (IAP) needs
  its own header, the card says so.
- Test the deployed path, not only localhost: real KMS responses, VPC-SC perimeters, IAP and
  ingress rules break things a dev server never sees.

## 10. Trust

Audit trail of what each person viewed, did and changed; roles with sensible defaults; secrets
never printed or logged; read-only built-ins so nobody breaks the shared view by accident.

## 11. Improve in rounds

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

## 12. Verify

- Screenshot each changed page in every state from section 4 (hold requests to catch loading,
  break a source to catch error and first sync), at 1440 and 375, light and dark, each language.
  Look at each one yourself.
- Behind a login you can't do: the `web-validate` skill. Layout shift: skeleton geometry equals
  loaded geometry. Latency: `api-latency`.

Report per page: what changed, why, before/after screenshots, numbers for speed.
