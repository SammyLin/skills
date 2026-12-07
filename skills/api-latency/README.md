# api-latency

English · [繁體中文](README.zh-TW.md)

Keeps every request a person waits for under one second: first open, nothing cached, on a phone
where your users are. Use it when you design or change a backend endpoint, when an app screen adds
a call to the backend, or when someone says the app feels slow.

It explains where the time usually goes (distance to the database times the number of queries run
one after another, rarely data size), the backend rules that fix it (run the code next to the
database, send independent queries together, no per-item loops, edge cache keyed by a data
version), the app rules (show cached data first, prefetch what is about to be opened, never block
the main content on secondary calls), and how to measure before and after.

`trip_counter.mjs` runs a Cloudflare Worker against an in-memory copy of its D1 schema with every
query delayed, and prints how many round trips each endpoint makes in a row.

From a real case: a product page went from 3.3 s to 0.85 s, search from 2.0 s to 0.93 s.

In Claude Code use `/api-latency`, or say "this screen is slow" or "why does every tap take so long".

MIT.
