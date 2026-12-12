# takhfidaty-site

Source of the static site served at https://takhfidaty.pages.dev (Cloudflare Pages, project `takhfidaty`).

- `site/` — the deployable tree (what gets uploaded to Pages).
- `scripts/update.py` — daily job: reads the live deals feed, regenerates `site/p/<ASIN>.html`,
  deletes pages for deals that ended, rebuilds `sitemap.xml`, the "كل المنتجات" block in
  `deals.html` and the `KNOWN` map in `assets/deals.js`.
- `.github/workflows/daily-pages.yml` — runs the job every day at 02:17 UTC and deploys to Pages.

Do not hand-edit `site/p/*` (generated) or the blocks between `ALLPRODUCTS:START/END`
and `KNOWN:START/END` (rewritten on every run).
