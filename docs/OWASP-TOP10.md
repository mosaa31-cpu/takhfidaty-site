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
| A07 | Authentication Failures | N/A → equivalent | There is no login to brute-force: `/admin`, `/admin.html`, `/dashboard`, `/dashboard.html` answer 410, `/wp-login.php` and `/api/login` answer 404, and no credential store exists. The burst limiter in `functions/_middleware.js` still caps `/p/` page generation per isolate (120/min, fail-open). |
| A08 | Data Integrity Failures | Applied (closed today) | Same SHA pinning as A03: a deploy can no longer pick up a re-pointed action tag or a new wrangler release mid-run. The deploy itself is `wrangler pages deploy site` from a checkout of `main`, and the daily build regenerates pages from the feed rather than accepting uploaded HTML. |
| A09 | Logging & Alerting Failures | Partial | The hourly `Site health` run now executes `scripts/security_check.py` (34 assertions: headers, retired paths, dotfiles, redirects, error-page hygiene, credential scan). A regression turns the run red, which is the alert path to the repository owner. What is still missing is a durable record of *requests*: the limiter blocks a burst but nothing counts or reports repeated probes. See "Open" below. |
| A10 | Exceptional Conditions | Applied | `context.next()` is wrapped in `try/catch` and returns a generic page, not a stack. The 404 page says nothing about paths, hostnames or versions (checked: no `traceback`, `/home/runner`, `node_modules` or `internal server error` in the body). Errors fail closed: the security headers are attached to the 404/410/429/500 responses too. |

## What changed on 18 December

- `.github/workflows/*.yml` — every action pinned to a commit SHA with the tag in a
  trailing comment; `wranglerVersion: '4.176.0'` added to the four deploy jobs.
- `.github/dependabot.yml` — new; weekly grouped PRs for the action pins.
- `scripts/security_check.py` — new; 34 read-only assertions against the live site.
- `.github/workflows/health.yml` — runs `security_check.py` after the existing
  feed/sitemap check, so a security regression fails the same hourly job.
- `docs/OWASP-TOP10.md` — this file.

No public page, asset or URL changed. The only deployed artefact is unchanged;
these edits are in CI and docs only.

## Open

1. **A09 — request logging.** The free plan gives no durable log sink for Pages
   Functions (`console.log` is only visible in a live `wrangler pages deployment
   tail`). Recording repeated probes needs either a log sink or a tiny counter
   endpoint in an existing Worker. That is a decision, not a code change.
2. **Global rate limiting.** The limiter in the middleware is per isolate, so a
   burst spread across Cloudflare's edge is only partly slowed. A global limit
   needs a KV or Durable Object counter, i.e. a new binding on the Pages project.
3. **D1 backup.** `backup.yml` snapshots the site data and proves it restores, but
   the D1 export step needs a token with D1:Read (the deploy token returns
   `Authentication error [code: 10000]`).

## Re-run the audit

```bash
python3 scripts/security_check.py
```

Exits non-zero and prints each failed assertion. It is read-only: GET/HEAD only,
no credentials, no third party.
