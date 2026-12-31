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
