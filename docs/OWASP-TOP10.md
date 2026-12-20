# OWASP Top 10 (2025) — takhfidaty.pages.dev

Audit date: 18 December 2026. Scope: the live site `https://takhfidaty.pages.dev`,
this repository, its Pages Functions and its GitHub Actions workflows.

The list is the one from the Dev Dose video Ahmed sent (`facebook.com/reel/2849850975446323`).
A hardening pass on 17 December already covered most of it (headers, the retired
admin panel, dotfile blocking, a generic 500 page, a burst limiter, a daily
backup). This audit re-checks every item against the live site and closes the
three gaps that were still open.

Status legend: **Applied** — verified on the live site; **N/A → equivalent** —
the item does not exist here, the listed control is the equivalent that does;
**Partial** — a real control exists but does not cover the whole item.

| # | Item | Status | Evidence |
|---|------|--------|----------|
| A01 | Broken Access Control | N/A → equivalent | No per-user objects and no accounts exist on the site. The only dynamic route is `/p/<ASIN>`, which reads a public feed. `/go/` takes its target from a server-side constant, so `?u=https://evil.example` is ignored (checked). Retired admin URLs answer 410, everything else 404. |
| A02 | Security Misconfiguration | Applied | `/.env`, `/.env.local`, `/.git/config`, `/.git/HEAD`, `/backup.sql`, `/site.zip` all 404. No debug output: the deploy tree is only `site/`, the Python scripts never ship. `scripts/security_check.py` now fails the hourly run if any of those paths starts answering, or if a credential pattern appears in the home page or in `deals.js` / `notify.js`. |
| A03 | Supply Chain Failures | Applied (closed today) | Every `uses:` in `.github/workflows` is now pinned to a commit SHA (`actions/checkout` 3d3c42e, `actions/setup-python` 6d4fd22, `cloudflare/wrangler-action` 953926a) and `wranglerVersion: '4.176.0'` is pinned, so the action no longer installs `wrangler@latest` at deploy time. `.github/dependabot.yml` moves the pins weekly with a reviewable PR. No npm or pip dependencies exist. |
| A04 | Cryptographic Failures | Applied | `http://` answers 301 to https; TLS 1.0 and 1.1 are refused, only 1.2 and 1.3 complete a handshake; `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`. No password is stored anywhere: there is no login, and no `Set-Cookie` is issued on any page. |
| A05 | Injection | Applied | No database in the site code (the D1 access lives in the bot Worker and uses `prepare().bind()`). `/p/<ASIN>` is matched against `^[A-Z0-9]{10}$`; a path payload returns 404 and a traversal attempt returns 400. Every value written into a generated page goes through `esc()` in the Functions and `html.escape` in the build scripts. A reflected `<script>` payload on `/?q=` is not echoed back. CSP is `script-src 'self'` with no `unsafe-inline`. |
| A06 | Insecure Design | Applied | Nothing the browser sends decides a business outcome: no prices, no discount codes, no coupons, no client-supplied affiliate tag (it comes from `data/affiliate.json` server-side). The `/p/` route cannot be used to amplify requests: an ASIN with no page and no index entry returns 404 before any upstream call, so a random id cannot burn the tracker's database quota. |
| A07 | Authentication Failures | Applied (equivalent) | There is no login to brute-force: `/admin`, `/admin.html`, `/dashboard`, `/dashboard.html` answer 410, `/wp-login.php` and `/api/login` answer 404, and no credential store exists. Every request for one of those paths is now counted in the shared gate as kind `login`, one aggregate row per day, and the hourly check turns red past 200 attempts in a day. The burst limiter in `functions/_middleware.js` still caps `/p/` page generation per isolate (120/min, fail-open) and the shared gate caps it per client and per site. |
| A08 | Data Integrity Failures | Applied (closed today) | Same SHA pinning as A03: a deploy can no longer pick up a re-pointed action tag or a new wrangler release mid-run. The deploy itself is `wrangler pages deploy site` from a checkout of `main`, and the daily build regenerates pages from the feed rather than accepting uploaded HTML. |
| A09 | Logging & Alerting Failures | Applied (closed 20 Dec) | The hourly `Site health` run executes `scripts/security_check.py` (37 assertions: headers, retired paths, dotfiles, redirects, error-page hygiene, credential scan, and the request tally below). A regression turns the run red, which is the alert path to the repository owner. `workers/takhfidaty-rate-limit.js` is deployed as the Worker `takhfidaty-site-rate-limit`: it counts blocked requests per day per kind (`login`, `admin`, `dotfile`, `rate`, `error`) and answers `GET /r` with the aggregate. The D1 click database is exported daily by `d1-backup.yml`. |
| A10 | Exceptional Conditions | Applied | `context.next()` is wrapped in `try/catch` and returns a generic page, not a stack. The 404 page says nothing about paths, hostnames or versions (checked: no `traceback`, `/home/runner`, `node_modules` or `internal server error` in the body). Errors fail closed: the security headers are attached to the 404/410/429/500 responses too. |

## What changed on 18 December

- `.github/workflows/*.yml` — every action pinned to a commit SHA with the tag in a
  trailing comment; `wranglerVersion: '4.176.0'` added to the four deploy jobs.
- `.github/dependabot.yml` — new; weekly grouped PRs for the action pins.
- `scripts/security_check.py` — new; 34 read-only assertions against the live site.
- `.github/workflows/health.yml` — runs `security_check.py` after the existing
  feed/sitemap check, so a security regression fails the same hourly job.
- `workers/takhfidaty-rate-limit.js` and its `.toml` — the Worker that holds the
  shared gate and the per-day tally (written 18 December, deployed 20 December).
- `docs/OWASP-TOP10.md` — this file.

No public page, asset or URL changed. The only deployed artefact is unchanged;
these edits are in CI and docs only.

## What changed on 20 December (the three open items)

- **The shared gate is deployed.** Worker `takhfidaty-site-rate-limit`
  (`workers/takhfidaty-rate-limit.js`) runs at
  `https://takhfidaty-site-rate-limit.mosaa31.workers.dev`. One Durable Object
  holds both minute counters, so the count is shared by every isolate and colo.
- **Global request limit.** `POST /g/<sha256>` allows 120 page builds per client
  per minute and 600 page builds per minute for the whole site; either limit
  answers 429. 600/min is far above the site's real traffic, so it only bites a
  burst; a single client can add at most 120 to the site-wide counter.
- **Login-attempt counter.** Every 410 on a retired admin/login path is recorded
  as kind `login` (plus `dotfile`, `rate`, `error` for the other blocked
  requests), one aggregate row per day per kind. `GET /r` returns the tally: no
  address, path or identifier, only day, kind and count.
- `functions/_middleware.js` — calls `gateAllows()` before a `/p/` page is built
  and `recordProbe()` when it blocks something. Both fail open with an 800 ms
  timeout: an unreachable Worker never takes a page down.
- `scripts/security_check.py` — three new read-only assertions (the tally
  answers, it is aggregate only, and a day of `login` attempts over 200 turns the
  hourly run red).
- `scripts/d1_export.py` and `.github/workflows/d1-backup.yml` — a daily gzipped
  SQL dump of the D1 click database into `backups/<UTC day>/`, verified by
  reading it back and printing its sha256, pruned to 14 days. It uses its own
  secret, `CLOUDFLARE_D1_TOKEN`, so the Pages token keeps its narrow scope.

Verified after each deploy: `/`, a product page, `/go/<ASIN>`, `/admin` (still
410), and a `/p/` page built on request (still 200).

## Open

Nothing on the list. The one thing worth knowing: the site-wide limit lives in
`workers/takhfidaty-rate-limit.js`, so changing it means `wrangler deploy` with a
token that has Workers Scripts:Edit; the Pages token does not carry that.

## Re-run the audit

```bash
python3 scripts/security_check.py
```

Exits non-zero and prints each failed assertion. It is read-only: GET/HEAD only,
no credentials, no third party.
