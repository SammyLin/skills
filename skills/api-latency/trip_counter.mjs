// Count sequential D1 round trips for a Cloudflare Worker request.
// Every query waits LAT ms, like a Worker far from its database: sequential trips ≈ wall time / LAT.
// Usage: node --experimental-strip-types --no-warnings trip_counter.mjs <server dir> [path ...]
//   <server dir> holds schema.sql and src/index.ts (the Worker's default export with fetch()).
//   One path: also prints every query with the trip number it started in.
import { readFileSync } from "node:fs";
import { registerHooks } from "node:module";
import { DatabaseSync } from "node:sqlite";
import { resolve } from "node:path";

registerHooks({ resolve(s, c, n) { try { return n(s, c); } catch (e) { if (s.startsWith(".")) return n(s + ".ts", c); throw e; } } });
const [dir, ...paths] = process.argv.slice(2);
if (!dir) { console.error("usage: trip_counter.mjs <server dir> [path ...]"); process.exit(1); }
const SRV = resolve(dir);
const LAT = 50;
let calls = 0, t0 = 0, log = [];
const wait = (sql) => {
  calls++;
  log.push(`${Math.round((Date.now() - t0) / LAT)} ${String(sql).replace(/\s+/g, " ").slice(0, 100)}`);
  return new Promise((r) => setTimeout(r, LAT));
};
function d1(db) {
  const stmt = (sql, args = []) => ({
    bind: (...a) => stmt(sql, a),
    first: async () => { await wait(sql); return db.prepare(sql).get(...args) ?? null; },
    all: async () => { await wait(sql); return { results: db.prepare(sql).all(...args) }; },
    run: async () => { await wait(sql); const r = db.prepare(sql).run(...args); return { meta: { changes: Number(r.changes), last_row_id: Number(r.lastInsertRowid) } }; },
    raw: async () => { await wait(sql); return db.prepare(sql).all(...args).map(Object.values); },
    _sql: sql, _args: args,
  });
  return {
    prepare: (s) => stmt(s),
    // One batch = one trip.
    batch: async (list) => { await wait("BATCH x" + list.length); return list.map((s) => ({ results: db.prepare(s._sql).all(...s._args) })); },
  };
}

const db = new DatabaseSync(":memory:");
db.exec(readFileSync(SRV + "/schema.sql", "utf8"));
// ---- seed: rows the endpoint needs, e.g. ----
const seed = (sql, ...a) => { try { db.prepare(sql).run(...a); } catch (e) { console.error("seed skipped:", e.message); } };
// for (let i = 0; i < 30; i++) seed("INSERT INTO items (id, name, price) VALUES (?, ?, ?)", 100 + i, `item ${i}`, 400 + i);
// ---------------------------------------------------------------------------

globalThis.caches = { default: { match: async () => undefined, put: async () => {} } };
globalThis.fetch = async (u) => { throw new Error("no network: " + u); };
const worker = (await import(SRV + "/src/index.ts")).default;
const env = { DB: d1(db) };
if (!paths.length) { console.error("give at least one path, e.g. /api/items/123"); process.exit(1); }
const list = paths;
await worker.fetch(new Request("https://x" + paths[0]), env, { waitUntil() {} }).catch(() => {}); // warm module-level caches
for (const p of list) {
  calls = 0; log = []; t0 = Date.now();
  const res = await worker.fetch(new Request("https://x" + p), env, { waitUntil() {} });
  const ms = Date.now() - t0; await res.text();
  console.log(String(res.status), `queries=${calls}`.padEnd(12), `sequential≈${Math.round(ms / LAT)}`.padEnd(15), p);
  if (list.length === 1) console.log(log.join("\n"));
}
