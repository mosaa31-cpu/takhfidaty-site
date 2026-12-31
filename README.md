# takhfidaty-site

Source of the static site served at https://takhfidaty.pages.dev (Cloudflare Pages, project `takhfidaty`).

- `site/` — the deployable tree (what gets uploaded to Pages).
- `scripts/update.py` — daily job: reads the live deals feed, regenerates `site/p/<ASIN>.html`,
  deletes pages for deals that ended, rebuilds `sitemap.xml`, the "كل المنتجات" block in
  `deals.html` and the `KNOWN` map in `assets/deals.js`.
- `.github/workflows/daily-pages.yml` — runs the job every day at 02:17 UTC and deploys to Pages.

Do not hand-edit `site/p/*` (generated) or the blocks between `ALLPRODUCTS:START/END`
and `KNOWN:START/END` (rewritten on every run).

## Workflows switched off

Two workflows were disabled on 2026-12-31 (31 Dec). Both were red on every run, and neither
can go green with the token the repo holds. Reasons recorded here so nobody turns them back on
blind:

- `sync-worker-source.yml` — **disabled 31/12**. The Cloudflare token cannot read worker source
  (`GET .../workers/scripts/<name>` → `403 No access to the specified resource`). The replacement
  is a snapshot of the bundle kept outside this public repo (this repo is public; worker source
  does not belong in it), refreshed by whoever deploys the worker.
- `migrate-clicks.yml` — **disabled 31/12**. Its job is already done: the live `clicks` table has
  every column the migration adds (`referer`, `country` confirmed by `pragma_table_info`), and the
  token returns `code 7403` (account not authorized) for D1 writes from CI. Re-running it is a
  no-op that can only fail.
- `clicks-report.yml` — **deleted 31/12**. Clicks are no longer a GitHub job: the daily Telegram
  report carries them (`clicksReportBlock` in the price-tracker worker), read straight from the
  clicks D1. There is nothing left for a workflow to do.

## Secrets shared between two workers

Some secrets must hold the **same value in two different workers**. Nothing in the platform
enforces that, and a change made on one side alone breaks the other **silently**. That is what
stopped the daily Telegram report between 29 and 31 December 2026: the two sides disagreed and
the send failed with a bare `return false`.

| what it protects | worker | secret name |
| --- | --- | --- |
| `GET /stats` on the go worker | `amazon-eg-price-tracker` | `SITE_STATS_KEY` |
| `GET /stats` on the go worker | `takhfidaty-go` | `STATS_KEY` |

Rules:

1. Change **both sides in the same sitting**. Never one.
2. The value is never printed, logged, committed, or pasted into a report. Set it through the
   Workers secrets API, not a file in this repo.
3. After any change, the bot worker's hourly `site_daily_probe` row in `repair_log` must read
   `result=ok` and `stats_key_match=true`. `http=403` there means the two sides disagree; the
   owner gets a Telegram alert once per day while it stays broken.

## Checks from a script need a browser user-agent

Cloudflare answers a default Python/`curl` user-agent with **error 1010 before the request
reaches the worker**. A 403 from a scripted check is therefore not proof that the worker refused
it. Always send a browser user-agent in health and API checks, and look at the response body:
`forbidden` is our worker, an HTML 1010 page is the edge.
