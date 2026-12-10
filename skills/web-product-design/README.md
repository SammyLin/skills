# web-product-design

English · [繁體中文](README.zh-TW.md)

Builds and improves a data-heavy web app (dashboards, observability, admin, internal tools) so it
feels like a product and stays flexible. It starts from the structure of products you already
trust (OpenObserve, Grafana, Datadog, Langfuse): one query layer under every page, built-in pages
that are dashboards you can copy, panels as the unit, alerts on the same queries.

Then it holds every page to the same rules: one header, one empty state, one table look; every
state designed (shape-matched skeletons that don't slide, a first-sync state right after setup,
no data shown as a gap instead of 0, plain-language errors merged and collapsible); metadata in ⓘ
instead of on screen; numbers that agree everywhere; caching and pagination so nothing looks
frozen; integrations with a test step and keys shown once.

It improves in rounds: an independent PM review scores product feel and flexibility, the fixes
land with e2e tests, and the next round checks every old item again. Pair it with
[`api-latency`](../api-latency/) and [`web-validate`](../web-validate/).

Use it in Claude Code: `/web-product-design`, or say "make this feel like a product".

MIT.
