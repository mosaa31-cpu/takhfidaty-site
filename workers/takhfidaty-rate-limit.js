import { DurableObject } from "cloudflare:workers";

const PER_MINUTE = 120;

export class RequestGate extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.storage = ctx.storage;
    this.sql = this.storage.sql;
    this.sql.exec(`CREATE TABLE IF NOT EXISTS counts (
      client TEXT PRIMARY KEY, minute INTEGER NOT NULL, hits INTEGER NOT NULL
    )`);
    this.sql.exec("CREATE INDEX IF NOT EXISTS counts_minute ON counts(minute)");
    this.lastSweep = -1;
  }

  async fetch(request) {
    if (request.method !== "POST") return new Response(null, { status: 405 });
    const digest = new URL(request.url).pathname.slice(1);
    if (!/^[a-f0-9]{64}$/.test(digest)) return new Response(null, { status: 400 });
    const minute = Math.floor(Date.now() / 60000);
    const sweep = this.lastSweep < minute;
    const allowed = this.storage.transactionSync(() => {
      if (sweep) this.sql.exec("DELETE FROM counts WHERE minute < ?", minute - 1);
      const row = [...this.sql.exec("SELECT minute, hits FROM counts WHERE client = ?", digest)][0];
      if (row && row.minute === minute && row.hits >= PER_MINUTE) return false;
      const hits = row?.minute === minute ? row.hits + 1 : 1;
      this.sql.exec(`INSERT INTO counts(client, minute, hits) VALUES (?, ?, ?)
        ON CONFLICT(client) DO UPDATE SET minute = excluded.minute, hits = excluded.hits`, digest, minute, hits);
      return true;
    });
    if (sweep) this.lastSweep = minute;
    return new Response(null, { status: allowed ? 204 : 429 });
  }
}

// No public HTTP service. Only the Pages namespace binding uses RequestGate.
export default {
  fetch() { return new Response(null, { status: 404 }); }
};
