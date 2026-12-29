// takhfidaty-go — first-party click + pageview counter for تخفيضاتي.
// Stores no IP and no cookies, and no user id. Each click keeps: second-resolution
// timestamp, Cairo day, ASIN/slug, source tag, coarse device class, bot flag, and
// (since 2026-12-29) the raw user-agent, the referer and the Cloudflare country —
// capped in length, so a human click can be told apart from a bot after the fact.
// Those three fields are personal-ish: they are only read by /stats and /report.

// The tag has one source in the repo: data/affiliate.json. Wrangler bundles this
// import at deploy time, so there is no copy of the value to drift.
// القيمة مطابقة لـ data/affiliate.json بالحرف. الرفع المباشر للـworker مش بيحل الـimport،
// فبنحطها ثابت هنا عشان السورس في الريبو يطابق اللي منشور فعلًا.
const AFFILIATE = { tag: 'takhfidaty00-21' };

const TAG = String(AFFILIATE.tag || '').trim();
const AMZ = 'https://www.amazon.eg/dp/';
const ASIN_RE = /^[A-Z0-9]{10}$/;

// Curated weekly picks used by the static buttons (/go/<slug>). ASINs work directly.
const SLUGS = {
  earbuds: 'B08N5WP9NP',
  cookware: 'B09DL769W9',
  powerbank: 'B0F98H2B53',
  braun: 'B08V11HCW8',
  airfryer: 'B0C8NV1365',
  anker45: 'B0DSZKKJTK',
  bosch: 'B0BBD5F8QX',
  heater: 'B0DWT49H2Z',
};

// Sources we ship links for; shown in the report even at zero so a dead source is visible.
const KNOWN_SOURCES = ['tg', 'tg-pinned', 'tg-desc', 'bot', 'fb', 'ig', 'x', 'wa', 'google', 'bing', 'direct'];

const BOT_RE = /bot\b|bot\/|crawl|spider|slurp|curl\/|wget|python-|headless|phantom|facebookexternalhit|preview|monitor|uptime|axios|go-http|okhttp|libwww|scrapy/i;
const GIF = Uint8Array.from(atob('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'), (c) => c.charCodeAt(0));

function normSrc(v) {
  if (!v) return 'direct';
  const s = String(v).toLowerCase().trim().slice(0, 24);
  return /^[a-z0-9_-]{1,24}$/.test(s) ? s : 'other';
}

function srcOf(url) {
  return normSrc(url.searchParams.get('src') || url.searchParams.get('utm_source') || '');
}

function dayOf(ts) {
  // YYYY-MM-DD in Cairo time (Africa/Cairo, DST-aware inside the runtime).
  return new Date(ts * 1000).toLocaleDateString('en-CA', { timeZone: 'Africa/Cairo' });
}

function deviceOf(ua) {
  if (!ua) return 'u';
  if (/ipad|tablet/i.test(ua)) return 't';
  if (/mobile|android|iphone/i.test(ua)) return 'm';
  return 'd';
}

function isBot(ua) {
  return !ua || BOT_RE.test(ua);
}

function normPath(p) {
  let s = String(p || '/').split('?')[0].split('#')[0];
  if (!s.startsWith('/')) s = '/' + s;
  return s.slice(0, 120);
}

const json = (obj, status = 200) =>
  new Response(JSON.stringify(obj), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' },
  });

const txt = (s, status = 200) =>
  new Response(s, { status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' } });

function esc(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function fmtPct(a, b) {
  if (!b) return '—';
  return (Math.round((a / b) * 1000) / 10).toFixed(1) + '%';
}

async function collect(env, days) {
  const sinceDay = dayOf(Math.floor((Date.now() - days * 86400000) / 1000));
  const q = (sql, ...args) => env.DB.prepare(sql).bind(...args).all();

  // A "burst" = the same page (or product) opened 3+ times from the same source and
  // device class inside an hour. That is a checker or a crawler, not a reader, so it
  // is kept out of the human numbers and shown on its own. No visitor identifier is stored.
  const PVB = `SELECT id, COUNT(*) OVER w AS c, MAX(ts) OVER w - MIN(ts) OVER w AS sp
               FROM pv WHERE day >= ? AND bot = 0
               WINDOW w AS (PARTITION BY path,src,dev)`;
  const CKB = `SELECT id, COUNT(*) OVER w AS c, MAX(ts) OVER w - MIN(ts) OVER w AS sp
               FROM clicks WHERE day >= ? AND bot = 0
               WINDOW w AS (PARTITION BY slug,src)`;
  const isBurst = '(b.c >= 3 AND b.sp <= 3600)';

  const [pvHuman, ckHuman, pvSusp, ckSusp, pvBot, ckBot, pvDay, ckDay, topPaths, topAsins, allTime] =
    await Promise.all([
      q(`SELECT p.src AS src, COUNT(*) AS n FROM pv p JOIN (${PVB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.src ORDER BY n DESC`, sinceDay, sinceDay),
      q(`SELECT p.src AS src, COUNT(*) AS n FROM clicks p JOIN (${CKB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.src ORDER BY n DESC`, sinceDay, sinceDay),
      q(`SELECT p.src AS src, COUNT(*) AS n FROM pv p JOIN (${PVB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND ${isBurst} GROUP BY p.src ORDER BY n DESC`, sinceDay, sinceDay),
      q(`SELECT p.src AS src, COUNT(*) AS n FROM clicks p JOIN (${CKB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND ${isBurst} GROUP BY p.src ORDER BY n DESC`, sinceDay, sinceDay),
      q(`SELECT COUNT(*) AS n FROM pv WHERE day >= ? AND bot = 1`, sinceDay),
      q(`SELECT COUNT(*) AS n FROM clicks WHERE day >= ? AND bot = 1`, sinceDay),
      q(`SELECT p.day AS day, p.src AS src, COUNT(*) AS n FROM pv p JOIN (${PVB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.day, p.src ORDER BY p.day DESC`, sinceDay, sinceDay),
      q(`SELECT p.day AS day, p.src AS src, COUNT(*) AS n FROM clicks p JOIN (${CKB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.day, p.src ORDER BY p.day DESC`, sinceDay, sinceDay),
      q(`SELECT p.path AS path, COUNT(*) AS n FROM pv p JOIN (${PVB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.path ORDER BY n DESC LIMIT 12`, sinceDay, sinceDay),
      q(`SELECT p.asin AS asin, p.src AS src, COUNT(*) AS n FROM clicks p JOIN (${CKB}) b ON b.id = p.id
         WHERE p.day >= ? AND p.bot = 0 AND NOT ${isBurst} GROUP BY p.asin, p.src ORDER BY n DESC LIMIT 12`, sinceDay, sinceDay),
      q(`SELECT (SELECT COUNT(*) FROM pv WHERE bot = 0) AS pv_all, (SELECT COUNT(*) FROM clicks WHERE bot = 0) AS ck_all,
                (SELECT COUNT(*) FROM pv WHERE bot = 1) AS pv_bot, (SELECT COUNT(*) FROM clicks WHERE bot = 1) AS ck_bot`),
    ]);

  const toMap = (rows) => new Map(rows.results.map((r) => [r.src, r.n]));
  const pv = toMap(pvHuman), ck = toMap(ckHuman), pvS = toMap(pvSusp), ckS = toMap(ckSusp);
  const allSrc = [...new Set([...KNOWN_SOURCES, ...pv.keys(), ...ck.keys(), ...pvS.keys(), ...ckS.keys()])];
  const sum = (m) => [...m.values()].reduce((a, b) => a + b, 0);

  return {
    generated_at: new Date().toISOString(),
    days,
    since_day: sinceDay,
    sources: allSrc
      .map((s) => ({
        src: s,
        pageviews: pv.get(s) || 0,
        clicks: ck.get(s) || 0,
        ctr: fmtPct(ck.get(s) || 0, pv.get(s) || 0),
        suspicious_pv: pvS.get(s) || 0,
        suspicious_clicks: ckS.get(s) || 0,
      }))
      .sort((a, b) => b.clicks - a.clicks || b.pageviews - a.pageviews || b.suspicious_pv - a.suspicious_pv),
    daily_pv: pvDay.results,
    daily_clicks: ckDay.results,
    top_paths: topPaths.results,
    top_asins: topAsins.results,
    totals: {
      pv_h: sum(pv),
      ck_h: sum(ck),
      pv_s: sum(pvS),
      ck_s: sum(ckS),
      pv_b: pvBot.results[0].n,
      ck_b: ckBot.results[0].n,
      ...(allTime.results[0] || {}),
    },
  };
}

function linksHtml() {
  const rows = [
    ['tg', 'منشورات قناة تليجرام', 'https://takhfidaty.pages.dev/?src=tg'],
    ['tg-desc', 'وصف القناة (اتظبط)', 'https://takhfidaty.pages.dev/?src=tg-desc'],
    ['bot', 'رسايل البوت', 'https://takhfidaty.pages.dev/?src=bot'],
    ['fb', 'صفحة فيسبوك', 'https://takhfidaty.pages.dev/?src=fb'],
    ['ig', 'انستجرام', 'https://takhfidaty.pages.dev/?src=ig'],
    ['x', 'تويتر / X', 'https://takhfidaty.pages.dev/?src=x'],
    ['wa', 'واتساب', 'https://takhfidaty.pages.dev/?src=wa'],
    ['site', 'أي مكان تاني (دليل، بروفايل، بوست)', 'https://takhfidaty.pages.dev/?src=NAME'],
  ];
  const tr = rows
    .map((r) => `<tr><td class="src">${esc(r[0])}</td><td>${esc(r[1])}</td><td><code>${esc(r[2])}</code></td></tr>`)
    .join('');
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>لينكات تخفيضاتي الوسومة</title>
<style>
:root{--bg:#0f141a;--card:#161d26;--line:#243040;--tx:#e8eef6;--mut:#93a4b8;--ok:#3ddc97}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.7 system-ui,"Segoe UI",Tahoma,sans-serif;padding:18px}
h1{font-size:20px;margin:0 0 6px}.sub{color:var(--mut);font-size:13px;margin-bottom:14px}
.wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px}
th,td{padding:9px 10px;text-align:right;border-bottom:1px solid var(--line)}
th{background:#1b2431;color:var(--mut);font-size:13px}.src{font-weight:700;font-family:ui-monospace,monospace}
code{font-family:ui-monospace,monospace;font-size:12px;color:var(--ok);direction:ltr;display:inline-block;word-break:break-all}
tr:last-child td{border-bottom:0}
@media(max-width:620px){body{padding:12px}th,td{padding:6px 7px;font-size:13px}code{font-size:11px}}
</style></head><body>
<h1>لينكات تخفيضاتي الوسومة</h1>
<div class="sub">استخدم اللينك الصح حسب المكان اللي بتنشر فيه. أي لينك من غير وسم بيتحسب <b>direct</b>. بدل NAME حط اسم قصير للمكان (حروف إنجليزي صغيرة وأرقام وشرطة).</div>
<div class="wrap"><table><thead><tr><th>الوسم</th><th>المكان</th><th>اللينك</th></tr></thead><tbody>${tr}</tbody></table></div>
<div class="sub" style="margin-top:12px">اللينك الوسيط للكليكات على أمازون بيعمل لوحده: <code>https://takhfidaty-go.mosaa31.workers.dev/go/&lt;ASIN&gt;?src=tg</code></div>
</body></html>`;
}

function reportHtml(d, days, key) {
  const rows = d.sources
    .map(
      (s) => `<tr><td class="src">${esc(s.src)}</td><td>${s.pageviews}</td><td>${s.clicks}</td><td>${s.ctr}</td><td>${s.suspicious_pv ? '<span class="warnbox">' + s.suspicious_pv + '</span>' : '—'}</td><td>${s.clicks === 0 && s.pageviews === 0 && !s.suspicious_pv ? '<span class="dead">صفر</span>' : ''}</td></tr>`
    )
    .join('');

  const daySet = [...new Set([...d.daily_pv.map((r) => r.day), ...d.daily_clicks.map((r) => r.day)])].sort().reverse();
  const pvMap = new Map(d.daily_pv.map((r) => [r.day + '|' + r.src, r.n]));
  const ckMap = new Map(d.daily_clicks.map((r) => [r.day + '|' + r.src, r.n]));
  const dayRows = daySet
    .map((day) => {
      const srcs = [...new Set([...d.daily_pv.filter((r) => r.day === day).map((r) => r.src), ...d.daily_clicks.filter((r) => r.day === day).map((r) => r.src)])];
      return srcs
        .map((s) => `<tr><td>${esc(day)}</td><td class="src">${esc(s)}</td><td>${pvMap.get(day + '|' + s) || 0}</td><td>${ckMap.get(day + '|' + s) || 0}</td></tr>`)
        .join('');
    })
    .join('');

  const topP = d.top_paths.map((r) => `<tr><td class="src">${esc(r.path)}</td><td>${r.n}</td></tr>`).join('');
  const topA = d.top_asins.map((r) => `<tr><td class="src">${esc(r.asin)}</td><td>${esc(r.src)}</td><td>${r.n}</td></tr>`).join('');

  const last = d.last_pv_ts ? new Date(d.last_pv_ts * 1000).toLocaleString('ar-EG', { timeZone: 'Africa/Cairo' }) : '—';

  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>تقرير المصادر — تخفيضاتي</title>
<style>
:root{--bg:#0f141a;--card:#161d26;--line:#243040;--tx:#e8eef6;--mut:#93a4b8;--ok:#3ddc97;--warn:#ffb454}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.6 system-ui,"Segoe UI",Tahoma,sans-serif;padding:18px}
h1{font-size:20px;margin:0 0 4px}h2{font-size:16px;margin:26px 0 8px;color:var(--mut);font-weight:600}
.sub{color:var(--mut);font-size:13px;margin-bottom:16px}
table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.wrap{overflow-x:auto;-webkit-overflow-scrolling:touch}
@media(max-width:620px){body{padding:12px}th,td{padding:6px 7px;font-size:13px}}
th,td{padding:8px 10px;text-align:right;border-bottom:1px solid var(--line);font-variant-numeric:tabular-nums}
th{background:#1b2431;color:var(--mut);font-weight:600;font-size:13px}
tr:last-child td{border-bottom:0}.src{font-weight:700;font-family:ui-monospace,monospace}
.dead{color:var(--warn);font-size:12px;border:1px solid var(--warn);border-radius:6px;padding:1px 6px}
.note{color:var(--mut);font-size:12px;margin-top:10px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:0 0 8px}
.card2{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px}
.card2 .k{color:var(--mut);font-size:12.5px;margin-bottom:2px}
.card2 .v{font-size:26px;font-weight:800;font-variant-numeric:tabular-nums}
.card2 .v.ok{color:var(--ok)}
.card2.dim{opacity:.65}
.card2.warn .v{color:var(--warn)}
.warnbox{color:var(--warn);font-weight:700}
.card2.dim .v{font-size:20px}
a{color:var(--ok)}
</style></head><body>
<h1>تقرير المصادر — تخفيضاتي</h1>
<div class="sub">آخر ${days} ${days >= 3 && days <= 10 ? 'أيام' : 'يوم'} · من ${esc(d.since_day)} · آخر زيارة: ${esc(last)} (توقيت القاهرة) · <a href="?k=${encodeURIComponent(key)}&days=1">يوم</a> · <a href="?k=${encodeURIComponent(key)}&days=7">٧ أيام</a> · <a href="?k=${encodeURIComponent(key)}&days=30">٣٠ يوم</a></div>

<div class="cards">
  <div class="card2"><div class="k">زيارات بشرية</div><div class="v">${d.totals.pv_h || 0}</div></div>
  <div class="card2"><div class="k">كليكات أمازون بشرية</div><div class="v ok">${d.totals.ck_h || 0}</div></div>
  <div class="card2 warn"><div class="k">زيارات مشكوك فيها (مستبعدة)</div><div class="v">${d.totals.pv_s || 0}</div></div>
  <div class="card2 dim"><div class="k">زيارات بوت (مستبعدة)</div><div class="v">${d.totals.pv_b || 0}</div></div>
  <div class="card2 dim"><div class="k">كليكات بوت (مستبعدة)</div><div class="v">${d.totals.ck_b || 0}</div></div>
</div>
<div class="note" style="margin:2px 0 4px">«مشكوك فيها» = نفس الصفحة أو نفس المنتج اتفتح ٣ مرات أو أكتر من نفس المصدر ونفس نوع الجهاز في أقل من ساعة. ده فحص آلي أو زاحف، مش قارئ، فمش بيتحسب في الزيارات البشرية ولا في نسبة الكليك.</div>

<h2>المصادر (بشري فقط)</h2>
<div class="wrap"><table><thead><tr><th>المصدر</th><th>زيارات</th><th>كليكات أمازون</th><th>كليك / زيارة</th><th>مشكوك</th><th></th></tr></thead><tbody>${rows}<tr><td class="src">الإجمالي</td><td>${d.sources.reduce((a, b) => a + b.pageviews, 0)}</td><td>${d.sources.reduce((a, b) => a + b.clicks, 0)}</td><td>${fmtPct(d.sources.reduce((a, b) => a + b.clicks, 0), d.sources.reduce((a, b) => a + b.pageviews, 0))}</td><td>${d.sources.reduce((a, b) => a + b.suspicious_pv, 0)}</td><td></td></tr></tbody></table></div>
<div class="note">الزيارات = مرات تحميل الصفحة (مش زوار فريدين، لأن مفيش كوكيز). الكليكات = ضغطة على لينك أمازون واتنفذ التحويل. البوتات والزحف مستبعدة. من غير أي بيانات شخصية. المصادر: tg منشورات القناة · tg-desc وصف القناة · bot رسايل البوت · fb فيسبوك · google/bing بحث · direct من غير وسم.</div>

<h2>يوم بيوم</h2>
<div class="wrap"><table><thead><tr><th>اليوم</th><th>المصدر</th><th>زيارات</th><th>كليكات</th></tr></thead><tbody>${dayRows || '<tr><td colspan="4">مفيش بيانات لسه</td></tr>'}</tbody></table></div>

<h2>أعلى الصفحات</h2>
<div class="wrap"><table><thead><tr><th>الصفحة</th><th>زيارات</th></tr></thead><tbody>${topP || '<tr><td colspan="2">—</td></tr>'}</tbody></table></div>

<h2>أعلى المنتجات</h2>
<div class="wrap"><table><thead><tr><th>ASIN</th><th>المصدر</th><th>كليكات</th></tr></thead><tbody>${topA || '<tr><td colspan="3">—</td></tr>'}</tbody></table></div>

<div class="note">الإجمالي من البداية (بشري): ${d.totals.pv_all || 0} زيارة و ${d.totals.ck_all || 0} كليك · بوت: ${d.totals.pv_bot || 0} زيارة و ${d.totals.ck_bot || 0} كليك.</div>
</body></html>`;
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const path = url.pathname;
    const ua = req.headers.get('user-agent') || '';
    // سياق الكليك: مين اللي ضغط (UA كامل) وجاي منين (referer) ومن أي بلد.
    // مقطوعة الطول عشان الصفوف تفضل صغيرة، ومن غير أي حاجة تانية.
    const uaFull = ua.slice(0, 180);
    const ref = (req.headers.get('referer') || '').slice(0, 200);
    const country = String((req.cf && req.cf.country) || '').slice(0, 2).toUpperCase();
    const now = Math.floor(Date.now() / 1000);
    const day = dayOf(now);

    if (path === '/health') return json({ ok: true, ts: now });

    // ---- outbound click: /go/<slug|ASIN>
    if (path.startsWith('/go/')) {
      const key = decodeURIComponent(path.slice(4)).replace(/\/+$/, '');
      const asin = ASIN_RE.test(key.toUpperCase()) ? key.toUpperCase() : SLUGS[key] || null;
      const s = srcOf(url);
      const bot = isBot(ua) ? 1 : 0;
      if (!asin) {
        // Unknown slug: fall back to the site's static /go/ rules instead of a dead end.
        ctx.waitUntil(
          env.DB.prepare(`INSERT INTO clicks (ts, day, slug, asin, src, ok, bot, ua, referer, country) VALUES (?,?,?,?,?,0,?,?,?,?)`)
            .bind(now, day, key.slice(0, 40), null, s, bot, uaFull, ref, country).run().catch(() => {})
        );
        if (/^[a-z0-9_-]{1,40}$/i.test(key)) {
          return new Response(null, {
            status: 302,
            headers: { location: 'https://takhfidaty.pages.dev/go/' + key, 'cache-control': 'no-store' },
          });
        }
        return txt('unknown link', 404);
      }
      ctx.waitUntil(
        env.DB.prepare(`INSERT INTO clicks (ts, day, slug, asin, src, ok, bot, ua, referer, country) VALUES (?,?,?,?,?,1,?,?,?,?)`)
          .bind(now, day, key.slice(0, 40), asin, s, bot, uaFull, ref, country).run().catch(() => {})
      );
      return new Response(null, {
        status: 302,
        headers: { location: AMZ + asin + (TAG ? '?tag=' + TAG : ''), 'cache-control': 'no-store', 'referrer-policy': 'no-referrer' },
      });
    }

    // ---- pageview beacon: /v?p=/path&s=src  (1x1 gif)
    if (path === '/v' || path === '/v.gif') {
      const p = normPath(url.searchParams.get('p'));
      const s = normSrc(url.searchParams.get('s') || url.searchParams.get('src') || url.searchParams.get('utm_source') || '');
      ctx.waitUntil(
        env.DB.prepare(`INSERT INTO pv (ts, day, path, src, dev, bot) VALUES (?,?,?,?,?,?)`)
          .bind(now, day, p, s, deviceOf(ua), isBot(ua) ? 1 : 0).run().catch(() => {})
      );
      return new Response(GIF, {
        headers: { 'content-type': 'image/gif', 'cache-control': 'no-store, no-cache, must-revalidate', 'access-control-allow-origin': '*' },
      });
    }

    // ---- stats / report (key protected)
    const key = url.searchParams.get('k') || '';
    if (path === '/stats' || path === '/report') {
      if (!env.STATS_KEY || key !== env.STATS_KEY) return txt('forbidden', 403);
      let days = parseInt(url.searchParams.get('days') || '7', 10);
      if (!(days >= 1 && days <= 90)) days = 7;
      let data;
      try {
        data = await collect(env, days);
      } catch (e) {
        return json({ error: 'collect_failed', message: String((e && e.message) || e) }, 500);
      }
      if (path === '/stats') return json(data);
      return new Response(reportHtml(data, days, key), {
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' },
      });
    }

    // ---- migrate (temporary, key protected): adds the two missing click columns only.
    // Reads the live schema first, so a second call changes nothing. It runs no other SQL.
    if (path === '/migrate') {
      if (!env.STATS_KEY || key !== env.STATS_KEY) return txt('forbidden', 403);
      const cols = async () => {
        const r = await env.DB.prepare("SELECT name FROM pragma_table_info('clicks')").all();
        return (r.results || []).map((x) => String(x.name));
      };
      const have = await cols();
      const missing = ['referer', 'country'].filter((c) => !have.includes(c));
      let backup = 'skipped';
      if (missing.length) {
        // نسخة احتياطية كاملة قبل أي تغيير على الجدول.
        await env.DB.prepare('CREATE TABLE IF NOT EXISTS clicks_bak_20261229 AS SELECT * FROM clicks').run();
        backup = 'clicks_bak_20261229';
      }
      const added = [];
      for (const col of missing) {
        await env.DB.prepare('ALTER TABLE clicks ADD COLUMN ' + col + ' TEXT').run();
        added.push(col);
      }
      const after = await cols();
      return json({
        ok: true,
        added,
        idempotent: added.length === 0,
        backup,
        had_ua: have.includes('ua'),
        columns: after,
      });
    }

    if (path === '/links') {
      return new Response(linksHtml(), {
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300', 'x-robots-tag': 'noindex' },
      });
    }

    return json({ error: 'not_found' }, 404);
  },
};
