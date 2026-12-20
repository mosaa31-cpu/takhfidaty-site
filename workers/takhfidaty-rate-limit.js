import { DurableObject } from "cloudflare:workers";

// One Durable Object instance holds every counter the site's security controls
// keep: a per-client minute counter and a site-wide minute counter for the /p/
// page builder (the only route that does real work per request), and a per-day
// tally of the probes the middleware blocks. Because it is a single object, the
// counts are shared by every isolate and every colo, which a Map inside a Pages
// Function can never be. The site-wide counter is the global request limit: one
// client cannot spend the whole budget, and no crowd of clients can spend more
// than GLOBAL_PER_MINUTE page builds a minute of the tracker's quota.
//
// The client is identified only by a SHA-256 the Pages Function computes from the
// connecting address. No address, path or identifier is stored.

const PER_MINUTE = 120;         // /g/ — page builds per client per minute
const GLOBAL_PER_MINUTE = 600;  // /g/ — page builds per minute across every client
const EVENTS_PER_MINUTE = 30;   // /e/ — events one client may report per minute
const KINDS = new Set(["login", "admin", "dotfile", "rate", "error"]);
const HEX64 = /^[a-f0-9]{64}$/;

export class RequestGate extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.storage = ctx.storage;
    this.sql = this.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS counts (
      client TEXT PRIMARY KEY, minute INTEGER NOT NULL, hits INTEGER NOT NULL
    )`);
    this.sql.exec("CREATE INDEX IF NOT EXISTS counts_minute ON counts(minute)");
    this.sql.exec(`CREATE TABLE IF NOT EXISTS events (
      day TEXT NOT NULL, kind TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (day, kind)
    )`);
    this.lastSweep = -1;
  }

  async fetch(request) {
    const path = new URL(request.url).pathname;

    // POST /g/<sha256>  ->  204 allowed, 429 over the per-client or the site-wide
    // minute limit. The site-wide limit is the last one: it is what a distributed
    // burst hits, and it is why the counter lives in one object rather than in
    // each isolate.
    if (request.method === "POST" && path.startsWith("/g/")) {
      const digest = path.slice(3);
      if (!HEX64.test(digest)) return new Response(null, { status: 400 });
      return new Response(null, { status: this.gate(digest) ? 204 : 429 });
    }

    // POST /e/<kind>/<sha256>  ->  204 recorded, 429 too chatty, 400 bad input
    if (request.method === "POST" && path.startsWith("/e/")) {
      const parts = path.slice(3).split("/");
      if (parts.length !== 2 || !KINDS.has(parts[0]) || !HEX64.test(parts[1])) {
        return new Response(null, { status: 400 });
      }
      if (!this.count(parts[1], "e", EVENTS_PER_MINUTE)) return new Response(null, { status: 429 });
      const day = new Date().toISOString().slice(0, 10);
      this.sql.exec(
        "INSERT INTO events(day, kind, n) VALUES (?, ?, 1) ON CONFLICT(day, kind) DO UPDATE SET n = n + 1",
        day, parts[0]
      );
      return new Response(null, { status: 204 });
    }

    // GET /r  ->  the tally, aggregate only
    if (request.method === "GET" && path === "/r") return this.report();

    return new Response(null, { status: 404 });
  }

  // Per-client and site-wide in one transaction, so the two counters can never
  // disagree about the same request.
  gate(digest) {
    const minute = Math.floor(Date.now() / 60000);
    const sweep = this.lastSweep < minute;
    const allowed = this.storage.transactionSync(() => {
      if (sweep) this.sql.exec("DELETE FROM counts WHERE minute < ?", minute - 1);
      if (this.bump("g:" + digest, minute) > PER_MINUTE) return false;
      if (this.bump("all", minute) > GLOBAL_PER_MINUTE) return false;
      return true;
    });
    if (sweep) this.lastSweep = minute;
    return allowed;
  }

  // One minute counter: returns the hit count for this key in this minute.
  bump(key, minute) {
    const row = [...this.sql.exec("SELECT minute, hits FROM counts WHERE client = ?", key)][0];
    const hits = row && row.minute === minute ? row.hits + 1 : 1;
    this.sql.exec(
      `INSERT INTO counts(client, minute, hits) VALUES (?, ?, ?)
       ON CONFLICT(client) DO UPDATE SET minute = excluded.minute, hits = excluded.hits`,
      key, minute, hits
    );
    return hits;
  }

  count(digest, scope, limit) {
    const minute = Math.floor(Date.now() / 60000);
    const key = scope + ":" + digest;
    const sweep = this.lastSweep < minute;
    const allowed = this.storage.transactionSync(() => {
      if (sweep) this.sql.exec("DELETE FROM counts WHERE minute < ?", minute - 1);
      return this.bump(key, minute) <= limit;
    });
    if (sweep) this.lastSweep = minute;
    return allowed;
  }

  report() {
    const rows = [...this.sql.exec("SELECT day, kind, n FROM events ORDER BY day DESC, kind LIMIT 200")];
    const events = rows.map((r) => ({ day: r.day, kind: r.kind, n: r.n }));
    return new Response(JSON.stringify({
      generated: new Date().toISOString(),
      note: "Counts of requests the site blocked: login/admin attempts, dotfile probes, rate-limited builds, server errors. No addresses, paths or identifiers.",
      events,
    }), {
      headers: {
        "content-type": "application/json; charset=utf-8",
        "cache-control": "public, max-age=60",
      },
    });
  }
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (!(path.startsWith("/g/") || path.startsWith("/e/") || path === "/r")) {
      return new Response(null, { status: 404 });
    }
    const id = env.REQUEST_GATE.idFromName("takhfidaty");
    return env.REQUEST_GATE.get(id).fetch(request);
  },
};
