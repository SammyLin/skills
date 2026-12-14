---
name: api-latency
description: Keep every user-visible API call under 1 second. Use when designing or changing a backend endpoint (Cloudflare Workers + D1 or any server with a database), when a mobile/web app adds a call to the backend, when a screen "feels slow" / "點每一個東西都很慢" / "開很慢", or before opening a PR that touches a read path. Covers the budget, how to measure where the time goes (network vs database round trips), and the fixes that worked (Smart Placement, parallel queries, batching, edge cache, app-side cache and prefetch).
license: MIT
metadata:
  version: "1.0.0"
---

# API latency: 1 second is the ceiling

The rule: anything a person waits for (open a screen, tap an item, search) must answer in **under 1 s on a phone where your users are, first open, nothing cached**. Over 1 s is too long. Aim lower on the server: the network alone can eat 0.4–0.5 s.

Apply this when you design an endpoint, change a read path, or make an app screen call the backend. Say the numbers in the PR (before → after).

## Where time goes (a real case)

A product page in a shopping app took 3.3 s. Data size was not the problem (78 MB DB, one query 0.28 ms). The time was **distance × number of sequential queries**:

- Users in Taiwan reached the Worker in **SJC** (US); D1's primary was in **NRT** (Tokyo). Every query crossed the Pacific.
- The handler ran **~26 queries one after another** (`await` each, "check A, if none check B, …"). 26 × ~0.1 s ≈ the 2.6 s extra.

Fixes, in order of payoff:
1. **Smart Placement** (`[placement] mode = "smart"` in wrangler.toml): the Worker runs next to D1 (here it moved to TPE). 3.3 s → 1.8 s. One line. Takes a few minutes of traffic to kick in; check the `cf-placement: remote-XXX` response header (`local-XXX` = not moved yet).
2. **Send independent queries together** (`Promise.all`): fetch every candidate source at once, then apply the old precedence rules in code. Answer unchanged, round trips 26 → 8 (search 13 → 4). 1.8 s → 0.85 s.
3. Remaining ~0.45 s is the client's own trip to its Cloudflare colo; code can't remove it.

## Design rules (backend)

- **Count sequential round trips, not queries.** Each `await db…` in a row is one trip. Budget: ≤ 4–5 sequential trips per request.
- **Don't chain "query, then decide whether to query"** when the follow-ups are reads: run them all in parallel, decide afterwards. A few wasted reads are far cheaper than a trip.
- Helpers that run several queries inside (e.g. "ended deals" = 4 queries) should `Promise.all` internally too; merge results in the original order so precedence stays the same.
- **No per-item loops** (N+1): one query with `IN (SELECT value FROM json_each(?))` for all codes.
- **Combine small lookups**: 5 `getMeta(key)` calls → one `WHERE key IN (…)`.
- D1 `db.batch([...])` sends several statements in one trip when they must be in one transaction or when you want strictly one call.
- Keep reads that depend on earlier results to a second (or third) stage; everything else goes in stage one.
- **Edge cache** list/detail answers keyed by a data version (one cheap read of a "last updated" value, also sent to the app as a header), so most opens never reach the database.
- Database far from users? Smart Placement first; D1 read replication is the next lever.
- Don't change behaviour while speeding up: reads only in parallel, same output; run the full test suite.

## App rules (mobile / web)

- **Show cached data immediately**; refresh only when the server's data version changed (a tiny version endpoint, or the version header on any response).
- **Prefetch what the person is about to open**: rows visible ≥ 0.5 s → fetch their detail in the background (≤ 2 at a time, dedupe per data version, skip offline / Low Data Mode, no analytics/ads on prefetch).
- Independent calls for one screen go out in parallel, not one after another; secondary data (personal history, badges…) must not block the main content.
- Images: disk cache keyed by URL; the list thumbnail and the detail photo should share a URL so the detail is already cached.
- A skeleton is for "nothing cached yet", not for every open.

## How to measure (do this before and after)

1. **Uncached wall time from here** (vary a parameter that is part of the cache key — a different search word or filter — so the edge cache can't answer):
   ```bash
   B=https://<worker>; for c in A B C; do curl -s -o /dev/null -w "%{time_total}s $c\n" "$B/api/items/$c?v=$RANDOM"; done
   curl -s -o /dev/null -w "%{time_total}s 404-baseline\n" "$B/api/nope"   # pure network + Worker start
   ```
   Uncached minus the 404 baseline ≈ time spent in the handler.
2. **Which colo serves you**: `curl -s $B/cdn-cgi/trace | grep -E 'colo|loc'`. **Where D1 lives**: run any query with `npx wrangler d1 execute <db> --remote --json --command "SELECT 1"` and read `meta.served_by_colo`, `meta.timings.sql_duration_ms`.
3. **Placement**: `curl -sI $B/... | grep -i cf-placement`.
4. **Is it the data?** `npx wrangler d1 info <db>`: size, `read_queries_24h`, `rows_read_24h` (rows read ÷ queries ≫ 1000 means full scans → add an index).
5. **Count sequential round trips locally**: [`trip_counter.mjs`](trip_counter.mjs) (next to this file) runs the Worker's `fetch` against an in-memory `node:sqlite` copy of `schema.sql`, with every query delayed 50 ms. `sequential ≈ wall time / 50 ms`; pass a path as the 2nd argument to print each query with the trip number it started in (queries sharing a number already run together).
   ```bash
   node --experimental-strip-types --no-warnings <this skill>/trip_counter.mjs <server dir> "/api/items/123" "/api/search?q=milk"
   ```
   Seed the rows the path needs in the `seed` block (empty tables still count trips, but some branches may return early). Needs Node 22.6+ (`node:sqlite`, type stripping); it expects `schema.sql` and `src/index.ts` with a default `fetch` export, and the D1 binding named `DB` (edit `env` otherwise).

Report in the PR: per endpoint, sequential trips before → after, and measured uncached seconds after deploy.

## Keep a log (lessons learned)

Each project keeps `docs/latency.md`: a table with date, change (PR), endpoint, before, after, network baseline (404), where the Worker ran (`cf-placement`), and a note, plus a short "what we learned" list. After every change to a read path or every release, measure in production and **append a row; never edit old rows**. Read it before designing a new endpoint: it holds the real numbers for this stack.

## Don'ts

- Don't blame data size before measuring: 10k–100k rows with indexes is milliseconds.
- Don't add a cache to hide a 26-trip handler; fix the trips, then cache.
- Don't report a pages.dev / preview URL timing as production.
