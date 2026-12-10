# internal-platform-design

English · [繁體中文](README.zh-TW.md)

For internal platforms that many services plug into: observability, AI or data governance,
cost and usage hubs, ops consoles. The OpenObserve / Grafana / Datadog / Langfuse kind. Not for
consumer web apps, marketing sites or single-purpose CRUD tools.

It makes such a platform feel like a product and stay flexible:

- **Services first**: services are the first dimension, with a registry, editable alias rules
  for the names each source uses, and an onboarding path (register → connect → first data →
  checklist).
- **One query layer** under every page, with built-in pages that are copyable dashboards and
  panels as the unit.
- **Integrations**: standard push ingest (OTLP) and pull connections, chosen per source, with
  the network path proved by a real first request.
- **Every state designed**: a first-sync state right after setup, no data shown as a gap instead
  of 0, plain-language errors.
- **Trustworthy views**: numbers that agree everywhere, metadata in ⓘ, caching and an audit
  trail.

It improves in rounds: an independent PM review scores product feel and flexibility, fixes land
with e2e tests, and the next round re-checks every old item. Pair it with
[`api-latency`](../api-latency/) and [`web-validate`](../web-validate/).

Use it in Claude Code: `/internal-platform-design`, or say "make this platform feel like a product".

MIT.
