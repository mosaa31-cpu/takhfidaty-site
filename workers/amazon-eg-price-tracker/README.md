# amazon-eg-price-tracker

Cloudflare Worker behind the Telegram bot `@ahmed_deals_radar_bot`: price watching, the deals feed, and the `/app` mini app.

- Worker: `amazon-eg-price-tracker`
- Account id: `508ac8497e03ddf1cb63123a0061a856`
- D1 database: `819757fd-0e15-4328-9ff3-adf6096893b7`
- Public base: `https://amazon-eg-price-tracker.mosaa31.workers.dev`

## Files

| Path | What it is |
| --- | --- |
| `index.js` | The deployed Worker source, as it runs in production (bundled ES module). The build id is in `BUILD_ID` — `uw-9e` at this commit. |
| `mini-app/app.html` | Readable source of the `/app` mini app. It is embedded into `index.js` as a template string by the local build step, so `index.js` is what actually serves. |
| `deploy.sh` | Deploy helper: PUTs the module to the Cloudflare API and keeps every existing binding. |

## Deploy

`deploy.sh` reads the API token from a local vault file (never from this repo), copies the non-secret bindings from the live Worker settings, keeps `secret_text` bindings as they are, and uploads the module with:

- multipart field name **`index.js`** (the filename must match `main_module`),
- content type `application/javascript+module`,
- `metadata.main_module = index.js`.

After a deploy, check `GET /health` — it returns `{"ok":true,"build":"uw-9e",...}`. Bump `BUILD_ID` on every deploy; open mini apps reload themselves when the id changes.

## Secrets

No credentials live in this repository. Everything sensitive is a Worker binding set in the Cloudflare dashboard (Telegram bot token, admin session key, and the rest), and the deploy token is supplied at run time. The repo root `.gitignore` keeps local settings dumps out.

## Behaviour that is deliberately fixed

- **No extra Amazon load.** Prices come only from our own tables (`deals_cache`, `user_products`). Adding a product never fetches Amazon: it joins the scan queue with a `next_check_at`, one product per cycle behind a 90 second gate, and the UI says "first check in the next scan cycle" instead of promising a live price.
- **Add by link only.** Non-Amazon links are rejected with a clear message; products that turn out to be phantom are removed automatically.
- **Free plan limits** — 3 products, 5 adds a day, 12 a month — are enforced inside the Worker (`userAddByLink`) before any insert, not in the UI. A global cap of 200 tracked products protects the scanner.
- **Auth.** Telegram `initData` is verified with HMAC-SHA256 keyed by the bot token, with a 10 minute `auth_date` window; a bare `user.id` from JSON is never trusted. Admin authority comes from a signed session token minted from fresh owner initData and compared to the configured owner id — never from a user row.
- **Notifications** respect per-user `notify` and quiet hours before anything is sent, and only fire on a real drop or a genuine back-in-stock transition.
