// functions/_middleware.js — baseline security headers for every HTML page,
// a hard stop for the retired admin panel, and the Amazon disclosure line.
//
// Why the headers: site/_headers covers the static files, but a Pages Function's
// own responses (the on-demand /p/<ASIN> pages and the 404 pages they return)
// never pass through _headers, so those pages were served with no
// Content-Security-Policy, no X-Content-Type-Options and no Referrer-Policy.
// This middleware fills them in for any HTML response that arrives without them.
// It never touches assets, feeds, XML or JSON.
//
// Why the /admin stop: site/admin.html was the old KV dashboard. Its API
// (/api/login, /api/content, /api/upload) no longer exists, so the page could
// never log anyone in, but it still shipped a login box and one password would
// have covered deals, articles, uploads and stats. The file is gone from the
// deploy; this makes the URL answer 410 even if an old copy is still cached at
// the edge, and keeps it out of any future static export by accident.
//
// Why the disclosure: Amazon Associates requires the sentence below to be
// visible on the site. Adding it here covers every page, including the ones the
// Functions render, without touching the 400+ generated HTML files.




const RETIRED = new Set([
  "/admin",
  "/admin.html",
  "/admin/",
  "/admin/index.html",
  "/admin-old",
  "/admin-old.html",
  "/dashboard",
  "/dashboard.html",
  "/wp-admin",
  "/wp-login.php",
]);




const DISCLOSURE = '<span>As an Amazon Associate I earn from qualifying purchases.</span>';




const CSP = [
  "default-src 'self'",
  "script-src 'self' https://www.googletagmanager.com",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' https://m.media-amazon.com https://www.google-analytics.com https://www.googletagmanager.com data:",
  "connect-src 'self' https://takhfidaty-notify.mosaa31.workers.dev https://takhfidaty-deals-api.mosaa31.workers.dev https://www.google-analytics.com https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com",
  "font-src 'self'",
  "manifest-src 'self'",
  "worker-src 'self'",
  "media-src 'self'",
  "object-src 'none'",
  "frame-src 'none'",
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "upgrade-insecure-requests",
].join("; ");




const PERMISSIONS = [
  "accelerometer=()",
  "autoplay=()",
  "browsing-topics=()",
  "camera=()",
  "display-capture=()",
  "encrypted-media=()",
  "geolocation=()",
  "gyroscope=()",
  "hid=()",
  "idle-detection=()",
  "magnetometer=()",
  "microphone=()",
  "midi=()",
  "payment=()",
  "picture-in-picture=()",
  "publickey-credentials-get=()",
  "screen-wake-lock=()",
  "serial=()",
  "usb=()",
  "xr-spatial-tracking=()",
].join(", ");




const SECURITY = {
  "content-security-policy": CSP,
  "x-frame-options": "DENY",
  "x-content-type-options": "nosniff",
  "referrer-policy": "strict-origin-when-cross-origin",
  "strict-transport-security": "max-age=31536000; includeSubDomains; preload",
  "permissions-policy": PERMISSIONS,
  "cross-origin-opener-policy": "same-origin",
};




// ── The shared request gate and the probe tally ──────────────────────────────
// The burst limiter below is a Map inside one isolate, and Cloudflare runs many
// isolates, so its 120/min is per isolate rather than per site. The Worker below
// is one Durable Object: its counters are shared by every isolate and every
// colo, which is what makes the site-wide limit global. The same object keeps
// the per-day tally of what the site blocked, and that tally is the login-attempt
// counter: this site has no login, so an attempt is a request for a login or
// admin path (kind "login"), a dotfile probe, a rate-limited build or a server
// error. Nothing identifying is stored: the key is a SHA-256 of the connecting
// address and the report is counts per day per kind.
//
// Both calls fail open. If the Worker is slow or down the page is served exactly
// as it is today; a control that can take the site down is worse than none.
const GATE = "https://takhfidaty-site-rate-limit.mosaa31.workers.dev";
const GATE_TIMEOUT = 800;

async function clientDigest(request) {
  const ip = request.headers.get("cf-connecting-ip") || "no-ip";
  const raw = new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(ip)));
  let hex = "";
  for (const b of raw) hex += b.toString(16).padStart(2, "0");
  return hex;
}

function recordProbe(context, kind) {
  try {
    context.waitUntil((async function () {
      const digest = await clientDigest(context.request);
      await fetch(GATE + "/e/" + kind + "/" + digest, { method: "POST" });
    })().catch(function () {}));
  } catch (e) {}
}

async function gateAllows(context) {
  try {
    const digest = await clientDigest(context.request);
    const ctl = new AbortController();
    const timer = setTimeout(function () { try { ctl.abort(); } catch (e) {} }, GATE_TIMEOUT);
    const r = await fetch(GATE + "/g/" + digest, { method: "POST", signal: ctl.signal });
    clearTimeout(timer);
    return r.status !== 429;
  } catch (e) {
    return true;
  }
}




// One crawl path that does not depend on the XML sitemaps: every HTML page links
// to the HTML sitemap, and that page lists every category, article and question
// page. Injected here so the generated pages and the hand-written articles all
// get the link without editing a single file.
const MAP_LINK = '<a href="/sitemap">خريطة الموقع</a>';
function withSitemapLink(html) {
  if (html.indexOf('href="/sitemap"') >= 0) return html;
  const footerEnd = html.lastIndexOf("</footer>");
  if (footerEnd < 0) return html;
  const col = html.lastIndexOf('<div class="footer-col">', footerEnd);
  if (col >= 0) {
    const close = html.indexOf("</div>", col);
    if (close > 0 && close < footerEnd) {
      return html.slice(0, close) + MAP_LINK + html.slice(close);
    }
  }
  return html.slice(0, footerEnd) + MAP_LINK + html.slice(footerEnd);
}

// Google Analytics 4. The tag is a same-origin file (site/assets/ga.js) so the
// CSP needs no inline hash and the measurement ID stays in one place. Injected
// here rather than into 800+ generated pages, and skipped on a page that already
// carries it.
const ANALYTICS_TAG = '<script src="/assets/ga.js" defer></script>'
  + '<script src="/assets/cta-src.js?v=3" defer></script>';
function withAnalytics(html) {
  if (html.indexOf("/assets/ga.js") >= 0) return html;
  const headEnd = html.search(/<\/head>/i);
  if (headEnd < 0) return html;
  return html.slice(0, headEnd) + ANALYTICS_TAG + "\n" + html.slice(headEnd);
}

// Product pages on mobile: compact header (logo + burger / three links) and a
// sticky CTA bar. The CSS and the small script live in site/assets and are
// injected here, so the generated /p/ pages stay untouched. Every rule sits in a
// max-width:720px media query, so desktop never changes.
const PDP_MOBILE_TAG = '<link rel="stylesheet" href="/assets/pdp-mobile.css?v=1">'
  + '<script src="/assets/pdp-mobile.js?v=1" defer></script>';
function withPdpMobile(html, path) {
  if (!/^\/p\/[A-Z0-9]{10}\/?$/.test(path || "")) return html;
  if (html.indexOf("/assets/pdp-mobile.css") >= 0) return html;
  const headEnd = html.search(/<\/head>/i);
  if (headEnd < 0) return html;
  return html.slice(0, headEnd) + PDP_MOBILE_TAG + "\n" + html.slice(headEnd);
}

// Put the English disclosure in the FOOTER, next to the Arabic commission line
// when the page has one there, otherwise at the end of the footer. Pages that
// already carry the line in their footer are left alone; a page that mentions it
// somewhere else (the top notice bar, /disclosure) still gets it in the footer.
function withDisclosure(html) {
  const footerEnd = html.lastIndexOf("</footer>");
  if (footerEnd < 0) return html;
  const footerStart = html.lastIndexOf("<footer", footerEnd);
  const scope = footerStart >= 0 ? footerStart : 0;
  const inFooter = html.slice(scope, footerEnd);
  if (inFooter.indexOf("As an Amazon Associate") >= 0) return html;




  const ar = inFooter.lastIndexOf("بناخد عمولة");
  if (ar >= 0) {
    const close = html.indexOf("</span>", scope + ar);
    if (close > 0 && close < footerEnd) {
      const at = close + 7;
      return html.slice(0, at) + "\n      " + DISCLOSURE + html.slice(at);
    }
  }
  return html.slice(0, footerEnd) + "  " + DISCLOSURE + "\n" + html.slice(footerEnd);
}








// ── Cookie consent (2027-01-01) ────────────────────────────────────────────────
// Google Analytics used to load from a plain <script> in every page's <head>,
// so gtag.js ran and set _ga before the visitor chose anything. The tag is now
// created by assets/ga.js, and only when the visitor accepted. This adds the
// bar itself to every HTML response: server-side markup, hidden until
// assets/consent.js finds no stored choice, so there is no flash for a visitor
// who already decided.
const CONSENT_TAG = '<link rel="stylesheet" href="/assets/consent.css?v=1">'
  + '<script src="/assets/consent.js?v=1" defer></script>';

const CONSENT_BAR = '<div id="tk-consent" class="tk-consent" role="dialog" aria-modal="false" aria-labelledby="tk-consent-t" aria-describedby="tk-consent-d" tabindex="-1" hidden>'
  + '<div class="tk-consent-inner">'
  + '<div class="tk-consent-txt"><strong id="tk-consent-t">كوكيز التحليلات</strong>'
  + '<p id="tk-consent-d">بنستخدم جوجل أناليتكس نفهم إيه اللي بيتقرا وإيه اللي بيتحوّل لشراء. مفيش تحليلات بتشتغل قبل موافقتك، ومفيش إعلانات ولا بيع بيانات. <a href="/cookies">تفاصيل الكوكيز</a></p></div>'
  + '<div class="tk-consent-btns">'
  + '<button type="button" class="tk-btn tk-yes" data-tk-consent="granted">موافق على التحليلات</button>'
  + '<button type="button" class="tk-btn tk-no" data-tk-consent="denied">مش موافق</button>'
  + '</div></div></div>';

// Belt and braces: a static page built before this change still carries the old
// async <script> for gtag.js in its <head>. Strip it on the way out so no page,
// cached or not, can load the Google tag before the visitor accepts.
const GTAG_TAG = /<script[^>]*src="https:\/\/www\.googletagmanager\.com\/gtag\/js[^"]*"[^>]*><\/script>/gi;
function withConsent(html) {
  html = html.replace(GTAG_TAG, "");
  if (html.indexOf('id="tk-consent"') >= 0) return html;
  var headEnd = html.search(/<\/head>/i);
  if (headEnd >= 0) html = html.slice(0, headEnd) + CONSENT_TAG + "\n" + html.slice(headEnd);
  var bodyEnd = html.lastIndexOf("</body>");
  if (bodyEnd >= 0) html = html.slice(0, bodyEnd) + CONSENT_BAR + "\n" + html.slice(bodyEnd);
  return html;
}

// Who runs the site, in the footer of every page (Egyptian consumer-protection
// and PDPL practice: a reachable operator, not an anonymous page).
const BUSINESS = '<span>تخفيضاتي — موقع مستقل يديره أحمد محمد (فرد)، مصر · <a href="mailto:mosaa31@gmail.com">mosaa31@gmail.com</a></span>';
function withBusiness(html) {
  if (html.indexOf('موقع مستقل يديره') >= 0) return html;
  var i = html.lastIndexOf('class="footer-bottom"');
  if (i < 0) return html;
  var close = html.indexOf('>', i);
  if (close < 0) return html;
  return html.slice(0, close + 1) + BUSINESS + html.slice(close + 1);
}




// ── Live-deal fallback for /p/<ASIN> ───────────────────────────────────────────
// The daily job writes a static page per deal at 02:17 UTC, so a deal that goes
// live at 17:00 had no page until the next run and the channel/Reels links 404'd.
// functions/p/[asin].js covers ASINs the tracker API knows; this covers the rest
// by reading the same deals feed the homepage uses (edge-cached 5 minutes).




const FEED = "https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json";
// 2026-12-31 (main/Ahmed): الزواحف بتضرب /go/<ASIN> من لينكات قديمة، والـ302 كان بيروح
// أمازون بالتاج لأي UA — يعني نقرة آلية على حساب الأفلييت. الزاحف بياخد صفحة المنتج عندنا،
// والإنسان بس هو اللي بيتحوّل لأمازون. نفس قاعدة r3-botguard على الـgo worker.
const CRAWLER_UA = /bot|crawl|spider|slurp|externalhit|facebookexternalhit|claudebot|anthropic|gptbot|chatgpt|googlebot|bingbot|yandex|duckduck|baiduspider|semrush|ahrefs|mj12|dotbot|petalbot|applebot|python-requests|curl|wget|headless|phantom|scrapy|preview|monitor|uptime|pingdom|lighthouse|axios|node-fetch|go-http-client/i;
function isCrawler(ua) {
  return CRAWLER_UA.test(String(ua || ""));
}
const AFF_TAG = "takhfidaty00-21";
const ASIN_RE = /^\/p\/([A-Z0-9]{10})\/?$/;




const CAT_AR = {
  electronics: "إلكترونيات",
  home: "المنزل",
  kitchen: "المطبخ",
  fashion: "أزياء",
  beauty: "تجميل وعناية",
  grocery: "بقالة",
  sports: "رياضة",
  tools: "أدوات",
  office: "مكتبية",
  toys: "ألعاب",
  health: "صحة",
  arts: "فنون وحرف",
  baby: "أطفال",
  books: "كتب",
  automotive: "سيارات",
  other: "منتجات",
};




function esc(v) {
  return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}




async function feedDeal(asin) {
  try {
    const res = await fetch(FEED, { cf: { cacheTtl: 300, cacheEverything: true } });
    if (!res.ok) return null;
    const body = await res.json();
    const deals = (body && body.deals) || [];
    for (let i = 0; i < deals.length; i++) {
      if (String(deals[i].asin || "").toUpperCase() === asin) return deals[i];
    }
  } catch (e) {
    return null;
  }
  return null;
}




async function trackerDeal(asin) {
  try {
    const res = await fetch(TRACKER_API + "/" + encodeURIComponent(asin), { headers: tkHeaders(), cf: { cacheTtl: 120 } });
    if (!res.ok) return null;
    const j = await res.json();
    if (!j || !j.asin) return null;
    return { asin: String(j.asin).toUpperCase(), title: String(j.title || ""), cat: j.category || "other", img: j.image || "" };
  } catch (e) {
    return null;
  }
}




var AR_TITLES = new Map();
async function arTitle(asin, fallback) {
  var fb = String(fallback || "").replace(/\s+/g, " ").trim();
  var key = String(asin || "").toUpperCase();
  if (!key) return fb;
  if (AR_TITLES.has(key)) return AR_TITLES.get(key) || fb;
  try {
    const res = await fetch(TRACKER_API + "/" + encodeURIComponent(key), { headers: tkHeaders(), cf: { cacheTtl: 900, cacheEverything: true } });
    if (res.ok) {
      const j = await res.json();
      const x = String((j && j.title) || "").replace(/\s+/g, " ").trim();
      if (x) { AR_TITLES.set(key, x); return x; }
    }
  } catch (e) {}
  AR_TITLES.set(key, "");
  return fb;
}
function clip(s, n) {
  s = String(s || "").replace(/\s+/g, " ").trim();
  if (s.length <= n) return s;
  var cut = s.slice(0, n);
  var sp = cut.lastIndexOf(" ");
  if (sp > n * 0.5) cut = cut.slice(0, sp);
  return cut.replace(/[\s،,.;:!\-]+$/, "") + "…";
}
async function endedBlock(catLabel, cat) {
  const idx = feedCache;
  const rows = (idx.byCat && idx.byCat[cat]) || [];
  let links = "";
  for (let i = 0; i < rows.length && i < 6; i++) {
    links += '<li><a href="/p/' + esc(rows[i].asin) + '">' + esc(clip(await arTitle(rows[i].asin, rows[i].title), 70)) + "</a></li>";
  }
  return (
    '<div class="tk-ended" data-ended="1" role="status">' +
    "<strong>العرض ده خلص.</strong> المنتج مش متاح دلوقتي على أمازون، فشلنا اللينك المباشر. " +
    "الصفحة باقية عشان اللينكات القديمة تفضل شغالة، وتحت فيه بدائل حية من نفس القسم." +
    "</div>"
  );
}

async function endedAlts(cat, catLabel) {
  const idx = feedCache;
  let rows = (idx.byCat && idx.byCat[cat]) || [];
  const broad = rows.length === 0;
  if (broad) {
    rows = [];
    for (const k in idx.byCat) rows = rows.concat(idx.byCat[k]);
  }
  let links = "";
  for (let i = 0; i < rows.length && i < 6; i++) {
    links += '<li><a href="/p/' + esc(rows[i].asin) + '">' + esc(clip(await arTitle(rows[i].asin, rows[i].title), 70)) + "</a></li>";
  }
  return (
    '<div class="tk-ended-alt"><h2>' + (broad ? "بدائل حية" : "بدائل حية من نفس القسم") + "</h2>" +
    (links ? "<ul>" + links + "</ul>" : "") +
    (broad ? '<p><a href="/">كل العروض الحية</a></p>' : '<p><a href="/c/' + esc(cat) + '">كل ' + esc(catLabel) + '</a> · <a href="/">كل العروض الحية</a></p>') +
    "</div>"
  );
}



async function dealPage(deal, ended) {
  const asin = String(deal.asin).toUpperCase();
  const title = esc(clip(await arTitle(asin, deal.title), 140));
  const cat = deal.cat || "other";
  const catLabel = CAT_AR[cat] || CAT_AR.other;
  const img = deal.img ? esc(deal.img) : "";
  const url = "https://takhfidaty.com/p/" + asin;
  // 2026-12-31 (main/Ahmed): لينك أمازون مباشر بالتاج. الوسيط = Redirecting Link
  // (سياسة الأفلييت 2(e)) والشراء اللي بيعدي عليه بيبقى غير مؤهل.
  const amazon = "https://www.amazon.eg/dp/" + asin + "?tag=" + AFF_TAG;
  const catHref = "/c/" + esc(cat);
  const CSS =
    ".tkp{max-width:1000px;margin:0 auto;padding:26px 18px 50px}" +
    ".tkp-crumb{font-size:13px;color:#6b7280;margin:0 0 16px}" +
    ".tkp-card{background:#fff;border:1px solid #e8e0d1;border-radius:18px;padding:22px;display:grid;grid-template-columns:1fr 460px;gap:26px}" +
    "@media(max-width:760px){.tkp-card{grid-template-columns:1fr}}" +
    ".tkp-chip{display:inline-block;background:#f1ece0;border-radius:999px;padding:4px 12px;font-size:13px;color:#3d3a35}" +
    ".tkp h1{font-size:26px;line-height:1.45;margin:10px 0 14px}" +
    ".tkp-box{border:1px solid #e8e0d1;border-radius:14px;padding:14px 16px;margin:16px 0}" +
    ".tkp-btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}" +
    ".tkp-btn{display:inline-block;background:#0a0a0e;color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px}" +
    ".tkp-ghost{background:transparent;color:#0a0a0e;border:1px solid #e8e0d1}" +
    ".tkp-note{font-size:13px;color:#6b7280;margin-top:14px}" +
    ".tkp-shot{border:1px solid #e8e0d1;border-radius:14px;background:#fff;padding:10px;text-align:center}.tkp-noimg{grid-template-columns:1fr}" +
    ".tkp-shot img{max-width:100%;height:auto;border-radius:8px}" +
    TG_CSS;
  const header =
    '<header class="site-header"><div class="wrap header-inner">' +
    '<a class="brand" href="/" aria-label="تخفيضاتي — الصفحة الرئيسية">' +
    '<span class="brand-mark">٪</span><span class="brand-name">تخفيضاتي</span>' +
    '<span class="brand-tag">عروض ومقالات</span></a>' +
    '<nav class="nav" aria-label="أقسام الموقع"><a href="/">الرئيسية</a>' +
    '<a href="/articles">المقالات</a><a href="/about">إزاي بنختار</a>' +
    '<a href="/contact">تواصل</a></nav>' +
    '<div class="header-cta"><a class="btn btn-ghost btn-sm" href="https://t.me/takhfidaty_eg" target="_blank" rel="noopener">القناة على تليجرام</a></div>' +
    "</div></header>";
  const footer =
    '<footer class="site-footer"><div class="wrap"><div class="footer-grid">' +
    '<div><a class="brand" href="/"><span class="brand-mark">٪</span><span class="brand-name">تخفيضاتي</span></a>' +
    "<p>موقع عروض تحريري لمصر. بنختار عروض أمازون مصر، وبنقسّمها صفحات، وبنشرح إزاي تختار الحاجة الصح قبل ما تدفع.</p></div>" +
    '<div class="footer-col"><h3>الموقع</h3><a href="/">الرئيسية</a><a href="/articles">المقالات</a>' +
    '<a href="' + catHref + '">' + esc(catLabel) + "</a></div>" +
    '<div class="footer-col"><h3>عن الموقع</h3><a href="/about">إزاي بنختار العروض</a>' +
    '<a href="/contact">تواصل معانا</a><a href="/disclosure">الإفصاح عن اللينكات التابعة</a></div>' +
    '</div><div class="footer-bottom">' +
    "<span>© 2026 تخفيضاتي. مفيش أسعار محفوظة على الموقع. السعر المعتمد هو اللي في صفحة المنتج على أمازون.</span>" +
    "<span>" + DISCLOSURE + "</span></div></div></footer>";




  return (
    '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width,initial-scale=1">' +
    '<meta name="robots" content="' + (ended ? "noindex,follow" : "index,follow,max-image-preview:large") + '">' +
    "<title>" + title + " — تخفيضاتي</title>" +
    '<meta name="description" content="' + title + " — عرض من قسم " + esc(catLabel) + ' اخترناه من أمازون مصر.">' +
    '<link rel="canonical" href="' + url + '">' +
    '<meta property="og:type" content="product">' +
    '<meta property="og:title" content="' + title + ' — تخفيضاتي">' +
    '<meta property="og:description" content="' + title + " — عرض من قسم " + esc(catLabel) + ' اخترناه من أمازون مصر.">' +
    '<meta property="og:url" content="' + url + '">' +
    (img ? '<meta property="og:image" content="' + img + '">' : '') +
    '<meta name="twitter:card" content="summary_large_image">' +
    '<link rel="stylesheet" href="/assets/site.css">' +
    "<style>" + CSS + "</style>" +
    "</head><body>" + header +
    '<main class="tkp"><div class="tkp-crumb"><a href="/">الرئيسية</a> ← <a href="' + catHref + '">' + esc(catLabel) + "</a></div>" +
    (img ? '<div class="tkp-card">' : '<div class="tkp-card tkp-noimg">') + "<div>" +
    '<span class="tkp-chip">' + esc(catLabel) + "</span>" +
    "<h1>" + title + "</h1>" +
    (ended ? await endedBlock(catLabel, cat) : "") +
    '<div class="tkp-box"><p style="margin:0;font-weight:700">السعر والحالة على أمازون</p>' +
    '<p class="tkp-note" style="margin:6px 0 0">السعر المعتمد هو اللي في صفحة المنتج على أمازون، وممكن يتغير في أي وقت.</p></div>' +
    '<div class="tkp-btns">' +
    '<a class="tkp-btn" href="' + amazon + '" rel="nofollow sponsored noopener" target="_blank">' + (ended ? "شوف المنتج على أمازون" : "شوف السعر على أمازون") + "</a>" +
    tgCtaBlock() +
    '<a class="tkp-btn tkp-ghost" href="' + catHref + '">كل عروض ' + esc(catLabel) + "</a>" +
    '<a class="tkp-btn tkp-ghost" href="/">أحدث العروض</a></div>' +
    '<p class="tkp-note">الصفحة دي بتتحدث تلقائيًا. العرض ده مش مؤكد عندنا دلوقتي، وهتلاقي في قسم ' + esc(catLabel) + " عروض تانية شغالة.</p>" +
    '</div>' + (img ? '<div class="tkp-shot"><img src="' + img + '" alt="' + title + '" loading="lazy"></div>' : "") + (ended ? await endedAlts(cat, catLabel) : "") + "</div></main>" +
    footer +
    "</body></html>"
  );
}








// ── "Deal ended" pages ─────────────────────────────────────────────────────────
// A /p/ page can outlive the deal (channel posts, Reels links, search results).
// When the ASIN is no longer in the live feed the page must say so instead of
// pretending the offer is still on, and it must stay indexable with a real
// alternative path for the visitor. Nothing here changes a page whose deal is
// still live.




const TRACKER_API = "https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product";
// 2026-12-30 (المسوق): دعوة القناة في صفحة المنتج وآخر المقال. اللينك موسوم باسم site
// (createChatInviteLink على @takhfidaty_eg)، فإحصائيات تليجرام بتقول عدد المنضمين منه.
// لو اللينك مش جاهز البلوك مبيظهرش خالص — مفيش لينك عادي بيتبعت ويتقاس كأنه موسوم.
const TG_INVITE = "https://t.me/+Nu3ERoKv0go3YzU0";
const TG_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M21.9 4.3 18.9 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.2.2-.4.4-.9.4l.3-4.7 8.5-7.7c.4-.3-.1-.5-.6-.2L7.3 12.9 2.8 11.5c-1-.3-1-1 .2-1.5l17.6-6.8c.8-.3 1.5.2 1.3 1.1Z" fill="currentColor"/></svg>';
const TG_CSS_PDP =
  ".tg-cta{margin-top:12px;background:#f1ece0;border:1px solid #e8e0d1;border-radius:12px;padding:14px 16px}" +
  ".tg-cta p{margin:0;font-size:14px;line-height:1.7;color:#0a0a0e}" +
  ".tg-cta .tg-cta-l1{font-weight:700}" +
  ".tg-cta .tg-cta-btn{display:flex;width:100%;box-sizing:border-box;align-items:center;justify-content:center;gap:8px;background:#229ED9;color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px;margin-top:10px}" +
  "@media(max-width:720px){.tg-cta .tg-cta-btn{width:100%;box-sizing:border-box}}";
const TG_CSS =
  ".tkp-tg{flex-basis:100%;margin-top:12px;background:#f1ece0;border:1px solid #e8e0d1;border-radius:12px;padding:14px 16px}" +
  ".tkp-tg p{margin:0;font-size:14px;line-height:1.7;color:#0a0a0e}" +
  ".tkp-tg .tkp-tg-l1{font-weight:700}" +
  ".tkp-tg .tkp-tg-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:#229ED9;color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px;margin-top:10px}" +
  "@media(max-width:760px){.tkp-btns .tkp-btn,.tkp-tg .tkp-tg-btn{width:100%;box-sizing:border-box;text-align:center}}";
function tgCtaBlock() {
  if (!TG_INVITE) return "";
  return '<div class="tkp-tg">' +
    '<p class="tkp-tg-l1">العرض ده ممكن يخلص في أي وقت</p>' +
    '<p>العروض الجديدة بتنزل على القناة الأول، واللي بيخلص بسرعة بنبعته هناك قبل الموقع.</p>' +
    '<a class="tkp-tg-btn" href="' + TG_INVITE + '" target="_blank" rel="noopener">' + TG_ICON + 'انضم للقناة على تليجرام</a>' +
    '</div>';
}

// The tracker refuses an unauthenticated read (401), so every call carries the key.
// onRequest sets TRACKER_KEY from the PRODUCT_API_KEY Pages secret on each request.
var TRACKER_KEY = "";
function tkHeaders() { return TRACKER_KEY ? { "x-api-key": TRACKER_KEY } : {}; }




let feedCache = { at: 0, asins: new Set(), byCat: {}, seenByAsin: new Map() };

const SEEN_DATE = new Intl.DateTimeFormat("ar-EG-u-nu-latn", {
  timeZone: "Africa/Cairo", day: "numeric", month: "long", year: "numeric",
});
function lastSeenBadge(value) {
  const ts = Number(value);
  if (!Number.isSafeInteger(ts) || ts <= 0 || ts > Date.now() / 1000 + 300) return "";
  return '<span data-last-seen="' + ts + '">آخر تحديث: ' + SEEN_DATE.format(new Date(ts * 1000)) + '</span>';
}
const TG_BLOCK_STATIC = '<div class="tg-cta"><p class="tg-cta-l1">العرض ده ممكن يخلص في أي وقت</p><p>العروض الجديدة بتنزل على القناة الأول، واللي بيخلص بسرعة بنبعته هناك قبل الموقع.</p><a class="tg-cta-btn" href="' + TG_INVITE + '" target="_blank" rel="noopener">' + TG_ICON + 'انضم للقناة على تليجرام</a></div>';

function withTelegramCta(html, path) {
  // آخر المقال، قبل الفوتر — نفس البلوك ونفس النص اللي في صفحة المنتج.
  if (!TG_INVITE) return html;
  if (/^\/p\//.test(path)) {
    // صفحة منتج استاتيكية: البلوك تحت زرار أمازون جوه نفس الصندوق.
    if (html.indexOf('class="tg-cta"') !== -1) return html;
    const m = html.match(/<a class="btn btn-deal"[^>]*>[\s\S]*?<\/a>/);
    if (!m) return html;
    return html.replace(m[0], m[0] + '<style>' + TG_CSS_PDP + '</style>' + TG_BLOCK_STATIC);
  }
  if (!/^\/articles\/[^/]+/.test(path)) return html;
  if (html.indexOf('class="tkp-tg"') !== -1) return html;
  const style = "<style>" + TG_CSS.replace(/\.tkp-tg\{flex-basis:100%;/, ".tkp-tg{max-width:760px;margin:26px auto;") + "</style>";
  const block = style + tgCtaBlock();
  if (html.indexOf("</main>") !== -1) return html.replace("</main>", block + "</main>");
  if (html.indexOf("<footer") !== -1) return html.replace("<footer", block + "<footer");
  return html;
}

function withLastSeen(html, value) {
  const badge = lastSeenBadge(value);
  if (!badge) return html;
  const re = /<span(?: data-last-seen="[0-9]+")?>آخر (?:رصد|تحديث):[^<]*<\/span>/;
  if (re.test(html)) return html.replace(re, badge);
  return html.replace('<div class="pdp-meta">', '<div class="pdp-meta">' + badge);
}




async function feedIndex() {
  const now = Date.now();
  if (now - feedCache.at < 300000 && feedCache.asins.size) return feedCache;
  const asins = new Set();
  const byCat = {};
  const seenByAsin = new Map();
  try {
    const res = await fetch(FEED, { cf: { cacheTtl: 300, cacheEverything: true } });
    if (res.ok) {
      const body = await res.json();
      const deals = (body && body.deals) || [];
      for (let i = 0; i < deals.length; i++) {
        const d = deals[i] || {};
        const a = String(d.asin || "").toUpperCase();
        if (!a) continue;
        asins.add(a);
        if (d.seen) seenByAsin.set(a, d.seen);
        const c = d.cat || "other";
        if (!byCat[c]) byCat[c] = [];
        if (byCat[c].length < 8) byCat[c].push({ asin: a, title: String(d.title || "") });
      }
    }
  } catch (e) {
    return feedCache;
  }
  feedCache = { at: now, asins, byCat, seenByAsin };
  return feedCache;
}




const INDEX_URL = "https://takhfidaty.com/data/deals-index.json";
let indexCache = { at: 0, deals: {} };




async function indexLookup(asin) {
  const now = Date.now();
  if (now - indexCache.at > 300000) {
    try {
      const res = await fetch(INDEX_URL, { cf: { cacheTtl: 300, cacheEverything: true } });
      if (res.ok) {
        const body = await res.json();
        indexCache = { at: now, deals: (body && body.deals) || {} };
      }
    } catch (e) {
      return null;
    }
  }
  const row = indexCache.deals[asin];
  if (!row) return null;
  return { asin: asin, title: row[0], cat: row[1] || "other", img: "" };
}




async function trackerCategory(asin) {
  try {
    const res = await fetch(TRACKER_API + "/" + encodeURIComponent(asin), {
      headers: tkHeaders(),
      cf: { cacheTtl: 300, cacheEverything: true },
    });
    if (!res.ok) return "other";
    const j = await res.json();
    return String((j && j.category) || "other");
  } catch (e) {
    return "other";
  }
}




async function endedBanner(cat, alternatives) {
  const label = CAT_AR[cat] || CAT_AR.other;
  let links = "";
  for (let i = 0; i < alternatives.length; i++) {
    const it = alternatives[i];
    if (!it || !it.asin) continue;
    links += '<li><a href="/p/' + esc(it.asin) + '">' + esc(clip(await arTitle(it.asin, it.title), 70)) + "</a></li>";
  }
  return (
    '<div class="tk-ended" data-ended="1" role="status">' +
    "<strong>الموقع وقف تأكيد العرض ده.</strong> الصفحة سايبينها عشان اللينكات القديمة تشتغل، " +
    "بس السعر والتوافر مش زي ما كانوا. العروض الشغالة دلوقتي في نفس القسم تحت." +
    "</div>" +
    '<div class="tk-ended-alt"><h2>عروض شغالة دلوقتي في ' + esc(label) + "</h2>" +
    (links ? "<ul>" + links + "</ul>" : "") +
    '<p><a href="/c/' + esc(cat) + '">كل عروض ' + esc(label) + '</a> · <a href="/">أحدث العروض</a></p></div>' +
    "<style>.tk-ended{margin:16px 0;padding:14px 16px;border:1px solid #f0d9a8;background:#fdf5e7;border-radius:12px;font-size:15px;line-height:1.9}" +
    ".tk-ended-alt{margin:22px 0;padding:16px;border:1px solid #e8e0d1;border-radius:14px;background:#fff}" +
    ".tk-ended-alt h2{font-size:16px;margin:0 0 10px}.tk-ended-alt ul{margin:0;padding-inline-start:18px;line-height:2}" +
    ".tk-ended-alt a{text-decoration:none}</style>"
  );
}




function markEnded(html, banner) {
  // a page that already carries an ended notice from scripts/update.py keeps its own
  // banner: injecting a second one produced three stacked notices on 529 pages.
  if (html.indexOf('data-ended="1"') >= 0) return html;
  if (html.indexOf('ended-box') >= 0) return html;
  let out = html.replace(new RegExp('<meta name="robots" content="[^"]*">'), '<meta name="robots" content="noindex,follow">');
  out = out.replace("شوف السعر على أمازون", "شوف المنتج على أمازون");
  const h1 = out.indexOf("</h1>");
  if (h1 > 0) out = out.slice(0, h1 + 5) + banner + out.slice(h1 + 5);
  else {
    const m = out.indexOf("<main");
    if (m > 0) out = out.slice(0, m + 5) + banner + out.slice(m + 5);
  }
  return out;
}








// ── Internal links: articles -> question pages ────────────────────────────────
// The question pages are the ones assistants quote; the 20 buying guides should
// point at them. Injected server-side so the links are in the HTML a crawler
// gets, without touching 20 hand-written files.




const Q_LINKS = [
  ["/q/amazon-eg-real-deals", "فين ألاقي عروض أمازون مصر الحقيقية؟"],
  ["/q/real-discount-check", "إزاي تعرف إن الخصم على أمازون حقيقي؟"],
  ["/seasons", "مواسم تخفيضات أمازون مصر"],
];




// ── Internal links: the 20 buying guides ─────────────────────────────────────
// Google has not read a single XML sitemap on this host, and the URL inspection
// for an article reports "no referring sitemap, no referring page": a page that
// nothing links to stays unknown. Every HTML page therefore carries a compact
// "دليل الشراء" list of the guides in the footer, and the homepage carries a short
// block above it. Injected server-side so the links are in the HTML a crawler
// receives, without editing 500+ generated files.
const GUIDES = [
  ["/articles/real-discount", "السعر قبل الخصم: إزاي تعرف إنه حقيقي؟"],
  ["/articles/fake-reviews", "تقييمات المنتجات: إزاي تقراها من غير ما تنضحك عليك"],
  ["/articles/warranty-guide", "الضمان: إزاي تتأكد قبل ما تشتري"],
  ["/articles/online-returns", "إرجاع أو استبدال منتج أونلاين في مصر"],
  ["/articles/best-time-to-buy", "إمتى تشتري: مواسم العروض في مصر"],
  ["/articles/energy-label", "بطاقة كفاءة الطاقة: الثلاجة والغسالة والتكييف"],
  ["/articles/grocery-online", "توصيل بقالة أونلاين: إمتى يوفر فعلًا"],
  ["/articles/phone-online-buying", "شراء موبايل أونلاين: ٧ حاجات تتأكد منها"],
  ["/articles/charger-guide", "إزاي تختار شاحن سريع مناسب لموبايلك"],
  ["/articles/powerbank-guide", "الباور بانك: إزاي تحسب السعة الحقيقية"],
  ["/articles/powerbank-flight", "الباور بانك في الطيارة: المسموح والممنوع"],
  ["/articles/earbuds-guide", "سماعات بلوتوث اقتصادية: اللي يستاهل فلوسه"],
  ["/articles/bluetooth-cutting", "سماعة بلوتوث بتقطع؟ الأسباب والحل"],
  ["/articles/airfryer-guide", "قلاية هوائية: ٤ ولا ٦ ولا ٨ لتر؟"],
  ["/articles/food-processor-guide", "محضرة طعام: إمتى تحتاجها فعلًا؟"],
  ["/articles/dough-kneading-guide", "العجين في البيت: إيه اللي محتاجه من المحضرة"],
  ["/articles/cookware-granite", "حلل الجرانيت: إيه اللي بيعيش وإيه اللي بيتقشر"],
  ["/articles/vacuum-guide", "مكنسة كهربائية: الواط ولا الستيك؟"],
  ["/articles/water-heater", "سخان غاز ولا كهرباء: إمتى تختار كل واحد"],
  ["/articles/clothing-size-guide", "مقاسات اللبس أونلاين: إزاي تختار المقاس صح"],
];

// Six of the twenty: the ones that answer what a deals visitor asks before
// paying. The homepage block is a pointer, not a second article index.
const GUIDES_HOME = [
  "/articles/real-discount",
  "/articles/fake-reviews",
  "/articles/warranty-guide",
  "/articles/online-returns",
  "/articles/best-time-to-buy",
  "/articles/clothing-size-guide",
];

// Eight in the footer of every page, not twenty: on a phone the full list was
// twenty lines of footer on every page. The rest are one click away on
// /articles, which the homepage block and the footer heading both link to.
const GUIDES_FOOTER = [
  "/articles/real-discount",
  "/articles/fake-reviews",
  "/articles/warranty-guide",
  "/articles/online-returns",
  "/articles/best-time-to-buy",
  "/articles/clothing-size-guide",
  "/articles/powerbank-guide",
  "/articles/charger-guide",
];

function guidesStrip() {
  let items = "";
  for (let i = 0; i < GUIDES.length; i++) {
    if (GUIDES_FOOTER.indexOf(GUIDES[i][0]) < 0) continue;
    // The colour is explicit: site.css sets a dark colour on every <li>, and the
    // links inherit it, which made this list unreadable on the black footer.
    items += '<li style="margin:0"><a href="' + GUIDES[i][0] + '" style="color:#cbd2dc;text-decoration:none;font-weight:700;font-size:13px;line-height:1.9">' + GUIDES[i][1] + "</a></li>";
  }
  items += '<li style="margin:0"><a href="/articles" style="color:#ffc72c;text-decoration:none;font-weight:800;font-size:13px;line-height:1.9">كل المقالات ←</a></li>';
  return '<div class="tk-guides wrap" style="padding-top:18px">' +
    '<h3 style="font-size:13px;font-weight:800;margin:0 0 6px;color:#fff">دليل الشراء قبل ما تدفع</h3>' +
    '<ul style="list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:2px 18px">' +
    items + "</ul></div>";
}

function homeGuidesBlock() {
  let cards = "";
  for (let i = 0; i < GUIDES.length; i++) {
    if (GUIDES_HOME.indexOf(GUIDES[i][0]) < 0) continue;
    cards += '<a href="' + GUIDES[i][0] + '" style="display:block;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--card);color:var(--navy);font-weight:700;font-size:14px;line-height:1.7;text-decoration:none">' + GUIDES[i][1] + "</a>";
  }
  return '<section class="tk-guides-home wrap" style="padding-top:34px">' +
    '<h2 style="font-size:20px;margin:0 0 6px;color:var(--navy)">قبل ما تشتري: دليل سريع</h2>' +
    '<p style="margin:0 0 14px;font-size:14px;color:#5b6470;line-height:1.8">ست مقالات مختصرة بتفرق في الفلوس: إزاي تعرف الخصم الحقيقي، تقرا التقييمات، وتتأكد من الضمان والإرجاع.</p>' +
    '<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:10px">' + cards + "</div>" +
    '<p style="margin:14px 0 0"><a href="/articles" style="font-weight:800;color:var(--navy)">كل المقالات ←</a></p>' +
    "</section>";
}

function withArticleLinks(html, path) {
  if (html.indexOf('class="tk-guides') >= 0) return html;
  let out = html;
  if (path === "/") {
    const fStart = out.lastIndexOf("<footer");
    if (fStart > 0) out = out.slice(0, fStart) + homeGuidesBlock() + out.slice(fStart);
  }
  const footerEnd = out.lastIndexOf("</footer>");
  if (footerEnd < 0) return out;
  // Above the legal line at the bottom of the footer, not under it.
  const bottom = out.lastIndexOf('<div class="footer-bottom">', footerEnd);
  const at = bottom > 0 ? bottom : footerEnd;
  return out.slice(0, at) + guidesStrip() + out.slice(at);
}


// WCAG 2.5.3 (label in name): the brand link's aria-label must contain the words
// that are visible inside it ("تخفيضاتي" + "عروض ومقالات"). One transform here covers
// every page, including the 400+ generated ones.
const BRAND_OLD = 'aria-label="تخفيضاتي — الصفحة الرئيسية"';
const BRAND_NEW = 'aria-label="تخفيضاتي عروض ومقالات — الصفحة الرئيسية"';

// Amazon only serves a larger rendition for some image IDs, so the upgrade is
// paired with /assets/pdpimg.js, which drops back to the 320px URL on error.
// Product pages only: cards elsewhere keep their exact current markup.
// 2026-12-30 (main): the transform is what shrinks the picture, so drop it entirely and
// serve the original /images/I/<ID>.jpg. Measured on 40 deals: the base URL is >=1000px on
// 20% of deal-listing images and on 73% of gallery images; _AC_SL500_ was always 500.
const PDP_IMG_OLD = "._AC_UL320_.jpg";
const PDP_IMG_NEW = ".jpg";
const PDP_IMG_SCRIPT = '<script src="/assets/pdpimg.js" defer></script>';

function withPdpImage(html, path) {
  if (!/^\/p\//.test(path || "")) return html;
  let out = html;
  if (out.indexOf(PDP_IMG_OLD) >= 0) out = out.split(PDP_IMG_OLD).join(PDP_IMG_NEW);
  // Pages rendered with another transform (_AC_SL500_ etc) are not covered by the pair above,
  // so drop any Amazon transform on a product-page image: 4 of 14 sampled pages kept _AC_SL500_.
  out = out.replace(/(https:\/\/m\.media-amazon\.com\/images\/I\/[A-Za-z0-9+._-]+?)\._[A-Za-z0-9_,]+_\.(jpg|jpeg|png|webp)/g, "$1.$2");
  if (out.indexOf(PDP_IMG_SCRIPT) < 0 && out.indexOf("</body>") >= 0) {
    out = out.replace("</body>", PDP_IMG_SCRIPT + "</body>");
  }
  return out;
}


function withBrandLabel(html) {
  if (html.indexOf(BRAND_OLD) < 0) return html;
  return html.split(BRAND_OLD).join(BRAND_NEW);
}


function withQuestionLinks(html, path) {
  if (path.indexOf("/articles/") !== 0) return html;
  if (html.indexOf("tk-qlinks") >= 0) return html;
  let items = "";
  for (let i = 0; i < Q_LINKS.length; i++) {
    items += '<li><a href="' + Q_LINKS[i][0] + '">' + Q_LINKS[i][1] + "</a></li>";
  }
  const block =
    '<aside class="tk-qlinks" style="margin:28px 0 0;padding:16px;border:1px solid #e8e0d1;border-radius:14px;background:#fff">' +
    '<h2 style="font-size:16px;margin:0 0 10px">أسئلة مرتبطة</h2><ul style="margin:0;padding-inline-start:18px;line-height:2">' +
    items +
    '<li><a href="/q/">كل الأسئلة عن العروض</a></li></ul></aside>';
  const i = html.lastIndexOf("</main>");
  if (i > 0) return html.slice(0, i) + block + html.slice(i);
  return html;
}








// The generated pages style .btn-deal inside their own <style>; the hand-written
// question pages inherit site.css only, where the label came out dark on dark.
// One rule here keeps every call-to-action readable.
// Two generated-link defects found in the 16 Dec crawl: related-post links point at
// /articles/<slug>.html (a 308 hop to the canonical path) and pages whose category
// resolves to "other" link to /c/other, which has no page (404). Normalise both at
// serve time until the generator itself emits canonical hrefs.
function withLinkFix(html) {
  // 2026-12-31 (Ahmed): this function no longer touches product links at all. Product links
  // are direct amazon.eg links with the tag in the HTML itself; the middleware neither
  // rewrites them nor routes them through anything. Only two serving fixes are left here.
  const hasAmazon = html.indexOf("amazon.eg/dp/") >= 0;
  if (!hasAmazon && html.indexOf(".html") < 0 && html.indexOf("/c/other") < 0) return html;
  let out = html
    .replace(/\/articles\/([a-z0-9-]+)\.html(?=["'#?])/g, "/articles/$1")
    .replace(/\/c\/other(?=["'#?\s])/g, "/");
  return out;
}




const CTA_CSS = "<style>.btn.btn-deal{color:#fff;background:#0a0a0e;border-color:#0a0a0e}</style>";




function withCtaFix(html) {
  if (html.indexOf("tk-cta-fix") >= 0 || html.indexOf("btn-deal") < 0) return html;
  const i = html.lastIndexOf("</head>");
  if (i < 0) return html;
  return html.slice(0, i) + CTA_CSS.replace("<style>", '<style data-tk="tk-cta-fix">') + html.slice(i);
}
// ── Hardening: dotfiles, a generic error page, burst limiting ──────────────────
// 1) Nothing in the deploy should ever answer for a dotfile, a VCS directory or a
//    backup/config path (.env, .git/config, wp-config.php, *.sql...). None of them
//    are in the build, so this can only ever catch a file that got in by accident.
const BLOCKED_RE =
  /(^|\/)\.(?!well-known(\/|$))|^\/wp-(admin|login|config)|(^|\/)(backup|backups|private)(\/|$)|(^|\/)[^/]*\.(sql|bak|old|orig|swp|zip|tar|gz|env)$/i;




function blockedPath(path) {
  return BLOCKED_RE.test(path);
}




// A blocked path is recorded under the kind that makes the tally readable: a
// request for a login or admin surface is a login attempt (the counter this site
// keeps in place of a login), anything else is a dotfile probe.
const LOGIN_ISH = /wp-(admin|login)|(^|\/)(login|signin|sign-in|admin|dashboard|auth)/i;

function probeKind(path) {
  return LOGIN_ISH.test(path) ? "login" : "dotfile";
}




// 2) One generic error page for anything that throws. No stack, no path, no
//    version, no upstream host: a reader gets "حصلت مشكلة" and a way back.
const ERROR_PAGE =
  '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">' +
  '<meta name="viewport" content="width=device-width,initial-scale=1">' +
  '<meta name="robots" content="noindex,nofollow">' +
  "<title>حصلت مشكلة — تخفيضاتي</title>" +
  '<body style="font-family:system-ui;padding:40px;text-align:center;background:#fdf5e7;color:#14181f">' +
  '<h1 style="font-size:22px">حصلت مشكلة</h1>' +
  "<p>جرّب تحديث الصفحة بعد شوية.</p>" +
  '<p><a href="/">أحدث العروض</a> · <a href="/articles">المقالات</a></p>' +
  "</body></html>";




function serverError() {
  return new Response(ERROR_PAGE, {
    status: 500,
    headers: Object.assign({}, SECURITY, {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "no-store",
      "x-robots-tag": "noindex, nofollow",
    }),
  });
}




// Same answer for a blocked path as for a page that does not exist: a plain 404.
function notFoundPlain() {
  return new Response(
    '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">' +
      '<meta name="robots" content="noindex,nofollow">' +
      "<title>الصفحة مش موجودة — تخفيضاتي</title>" +
      '<body style="font-family:system-ui;padding:40px;text-align:center">' +
      '<h1 style="font-size:22px">الصفحة مش موجودة</h1>' +
      '<p><a href="/">أحدث العروض</a> · <a href="/articles">المقالات</a></p></body></html>',
    {
      status: 404,
      headers: Object.assign({}, SECURITY, {
        "content-type": "text/html; charset=utf-8",
        "cache-control": "no-store",
        "x-robots-tag": "noindex, nofollow",
      }),
    }
  );
}




function tooMany() {
  return new Response(
    '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8">' +
      '<meta name="robots" content="noindex,nofollow">' +
      "<title>استنى شوية — تخفيضاتي</title>" +
      '<body style="font-family:system-ui;padding:40px;text-align:center">' +
      '<h1 style="font-size:22px">استنى شوية</h1>' +
      "<p>الطلبات كتير من نفس الاتصال. جرّب تاني بعد دقيقة.</p>" +
      '<p><a href="/">أحدث العروض</a></p></body></html>',
    {
      status: 429,
      headers: Object.assign({}, SECURITY, {
        "content-type": "text/html; charset=utf-8",
        "cache-control": "no-store",
        "retry-after": "60",
        "x-robots-tag": "noindex, nofollow",
      }),
    }
  );
}




// 3) Burst limit for the one path that does real work per request: a /p/ page
//    that is not cached and has to be built from the feed. 120 requests a minute
//    per client, counted inside the isolate. It fails open on purpose: a cold
//    isolate or any error can only let a request through, never block a reader.
const LIMIT_PER_MIN = 120;
const hits = new Map();




function overLimit(request) {
  try {
    const ip = request.headers.get("cf-connecting-ip") || "";
    if (!ip) return false;
    const key = Math.floor(Date.now() / 60000) + "|" + ip;
    const n = (hits.get(key) || 0) + 1;
    hits.set(key, n);
    if (hits.size > 5000) hits.clear();
    return n > LIMIT_PER_MIN;
  } catch (e) {
    return false;
  }
}




// Small, bounded set of hashes for style elements actually rendered by the page.
// Attr styles are still allowed; they are used by the static templates and UI.
async function documentResponse(html, init) {
  const headers = new Headers(init.headers);
  if (/https:\/\/m\.media-amazon\.com\//i.test(html)) {
    html = html.replace(/<img\b([^>]*\bsrc="https:\/\/m\.media-amazon\.com\/[^"<>]*"[^>]*)>/gi,
      (tag, attrs) => /\bcrossorigin\s*=/i.test(attrs) ? tag : `<img crossorigin="anonymous"${attrs}>`);
    if (!/rel="preconnect" href="https:\/\/m\.media-amazon\.com"/i.test(html)) {
      html = html.replace(/<\/head>/i, '<link rel="preconnect" href="https://m.media-amazon.com" crossorigin>\n</head>');
    }
  }
  const css = [...new Set(Array.from(html.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style\s*>/gi),
    m => m[1].replace(/\r\n?/g, '\n')))];
  if (css.length <= 40) {
    const hashes = await Promise.all(css.map(async text => {
      const raw = new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)));
      return "'sha256-" + btoa(String.fromCharCode(...raw)) + "'";
    }));
    const allow = ["'self'", ...hashes].join(' ');
    headers.set('content-security-policy', CSP.replace(/style-src [^;]+/,
      "style-src " + allow + "; style-src-elem " + allow + "; style-src-attr 'unsafe-inline'"));
  }
  headers.set('cross-origin-resource-policy', 'same-origin');
  headers.set('cross-origin-embedder-policy', 'require-corp');
  headers.delete('content-length');
  return new Response(html, { ...init, headers });
}

// ---------------------------------------------------------------------------
// Price verification, server-side only.
// The tracker's /api/deals/verified payload carries prices. It is read here and
// reduced to {ASIN: age} so the browser never receives a price from it: the only
// thing a card gets is data-verified="fresh|stale" and data-verified-age.
// A price may only reach the page from Amazon's own link (Associates terms), and
// this site shows no price at all.
// ---------------------------------------------------------------------------
const VERIFIED_URL = "https://amazon-eg-price-tracker.mosaa31.workers.dev/api/deals/verified?limit=100";
let verifiedCache = { at: 0, map: new Map(), fresh: 900 };

async function verifiedMap() {
  const now = Date.now();
  if (verifiedCache.map.size && now - verifiedCache.at < 60000) return verifiedCache;
  try {
    const ctl = new AbortController();
    const timer = setTimeout(function () { try { ctl.abort(); } catch (e) {} }, 2000);
    const r = await fetch(VERIFIED_URL, { signal: ctl.signal });
    clearTimeout(timer);
    if (!r.ok) throw new Error("HTTP " + r.status);
    const j = await r.json();
    const map = new Map();
    const list = (j && j.deals) || [];
    for (const v of list) {
      if (!v || !v.asin) continue;
      map.set(String(v.asin).toUpperCase(), Number(v.verified_age_sec) || 0);
    }
    verifiedCache = { at: now, map: map, fresh: Number(j && j.fresh_sec) || 900 };
  } catch (e) {
    verifiedCache = { at: now, map: verifiedCache.map, fresh: verifiedCache.fresh };
  }
  return verifiedCache;
}

async function withVerification(html) {
  if (html.indexOf('class="deal"') === -1) return html;
  const v = await verifiedMap();
  if (!v.map.size) return html;
  return html.replace(/<article class="deal" data-asin="([A-Z0-9]{10})"/g, function (m, asin) {
    const age = v.map.get(asin);
    if (age == null) return m;
    const state = age <= v.fresh ? "fresh" : "stale";
    return '<article class="deal" data-asin="' + asin + '" data-verified="' + state + '" data-verified-age="' + age + '"';
  });
}

export async function onRequest(context) {
  TRACKER_KEY = String((context.env && context.env.PRODUCT_API_KEY) || "");
  const url = new URL(context.request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";

  // النطاق القديم بقى تحويل دائم على الدومين الرسمي، بنفس المسار والكويري.
  // البريميوم (<hash>.takhfidaty.pages.dev) مش بيتأثر: المقارنة على الاسم بالظبط.
  if (url.hostname === "takhfidaty.pages.dev") {
    return new Response(null, { status: 301, headers: {
      location: "https://takhfidaty.com" + url.pathname + url.search,
      "cache-control": "public, max-age=3600",
    }});
  }




  // 2026-12-31 (main): /q/track-price-before-buying بقى /q/good-deal-before-buying.
  // الصفحة القديمة مفهرسة، فتحويل 301 دائم من المسار القديم للمسار الجديد بنفس الكويري.
  if (path === "/q/track-price-before-buying") {
    return new Response(null, { status: 301, headers: {
      location: "https://takhfidaty.com/q/good-deal-before-buying" + url.search,
      "cache-control": "public, max-age=3600",
    }});
  }

  // 2026-12-31 (Ahmed): an old /go/<ASIN> link still works, but in ONE hop: straight to
  // Amazon with the tag. No worker, no second redirect. A Redirecting Link in the middle is
  // an Associates violation (2(e)) and the purchase stops qualifying, so the chain is gone.
  const go = /^\/go\/([A-Z0-9]{10})$/i.exec(path);
  if (go && (context.request.method === "GET" || context.request.method === "HEAD")) {
    // 302 لا 301 (main, 2026-12-31): الـ301 بيتكاش للأبد في المتصفح، فالزائر اللي داس مرة
    // بيفضل يروح أمازون من الكاش ونبقة الكليك بعد كده مش هتشوفه. الـ302 مع no-store
    // بتخلي كل نقرة تعدي على الوسيط، فالنقرة تتحسب والتحويل لسه في خطوة واحدة.
    const goUa = context.request.headers.get("user-agent") || "";
    if (isCrawler(goUa)) {
      return new Response(null, { status: 302, headers: {
        location: "https://takhfidaty.com/p/" + go[1].toUpperCase(),
        "cache-control": "no-store",
      }});
    }
    return new Response(null, { status: 302, headers: {
      location: "https://www.amazon.eg/dp/" + go[1].toUpperCase() + "?tag=" + AFF_TAG,
      "cache-control": "no-store",
    }});
  }

  if (blockedPath(path)) {
    recordProbe(context, probeKind(path));
    return notFoundPlain();
  }




  if (RETIRED.has(path) || RETIRED.has(path + "/")) {
    recordProbe(context, "login");
    return new Response(
      "<!doctype html><html lang=\"ar\" dir=\"rtl\"><meta charset=\"utf-8\">" +
        "<meta name=\"robots\" content=\"noindex,nofollow\">" +
        "<title>الصفحة مش موجودة — تخفيضاتي</title>" +
        "<body style=\"font-family:system-ui;padding:40px;text-align:center\">" +
        "<h1>الصفحة مش موجودة</h1>" +
        "<p><a href=\"/\">أحدث العروض</a> · <a href=\"/articles\">المقالات</a></p>" +
        "</body></html>",
      {
        status: 410,
        headers: Object.assign({}, SECURITY, {
          "content-type": "text/html; charset=utf-8",
          "cache-control": "no-store",
          "x-robots-tag": "noindex, nofollow",
        }),
      }
    );
  }




  let res;
  try {
    res = await context.next();
  } catch (e) {
    recordProbe(context, "error");
    return serverError();
  }




  let latestSeen;
  const m = ASIN_RE.exec(path);
  if (m) {
    const asin = m[1];
    const idx = await feedIndex();
    latestSeen = idx.seenByAsin.get(asin);




    // الصفحة الاستاتيكية بتتولد وقت البيلد؛ بين بيلدين العرض ممكن يرجع حيّ
    // (الفيد بيكبر كل ساعة) والملف لسه شايل «العرض خلص». الـtracker هو الحكم
    // على إن العرض شغال، فبنرجّع نسخة حية بدل ما نسيب صفحة حية ظاهرة كمنتهية.
    if (res.status === 200) {
      const staticHtml = await res.clone().text();
      if (staticHtml.indexOf('ended-box') >= 0 || staticHtml.indexOf('data-ended="1"') >= 0) {
        const revived = await trackerDeal(asin);
        if (revived && revived.title) {
          const live = await dealPage(revived, false);
          const headers = new Headers(SECURITY);
          headers.set("content-type", "text/html; charset=utf-8");
          headers.set("cache-control", "public, max-age=300");
          headers.set("x-takhfidaty-revived", "1");
          return documentResponse(withBusiness(withConsent(withAnalytics(live))), { status: 200, headers });
        }
      }
    }

    // A live deal with no static page yet: build it from the feed instead of 404.
    if (res.status === 404) {
      // Local burst limiter first (cheap), then the shared site-wide gate.
      if (overLimit(context.request) || !(await gateAllows(context))) {
        recordProbe(context, "rate");
        return tooMany();
      }
      let deal = await feedDeal(asin);
      let ended = false;
      if (!deal || !deal.title) {
        deal = await indexLookup(asin);
        ended = true;
      }
      if (!deal || !deal.title) {
        // Neither the live feed nor the index knows this ASIN. It still deserves the
        // ended page (with alternatives), never a bounce to the category page.
        deal = { asin: asin, title: "عرض منتهي — " + asin, cat: "other", img: "" };
        ended = true;
      }
      if (deal) {
        return documentResponse(await dealPage(deal, ended), {
          status: 200,
          headers: Object.assign({}, SECURITY, {
            "content-type": "text/html; charset=utf-8",
            "cache-control": ended ? "no-store, max-age=0, must-revalidate" : "public, max-age=300",
            "x-takhfidaty-feed-page": "1",
          }),
        });
      }
    }




    // A page for a deal that is no longer in the live feed: keep it, say so.
    if (res.status === 200 && idx.asins.size && !idx.asins.has(asin)) {
      // The feed rotates deals out after a while. That is not the same as the
      // deal being over: if the tracker still confirms a fresh price for this
      // ASIN, the page stays live and we never show the ended notice.
      // The tracker's deals_cache is the only authority on whether an offer is
      // over: /api/product answers 404 once ended_at is set and keeps answering
      // while the deal is open. The feed rotates deals out on its own and price
      // confirmation is not recorded for every deal, so neither closes a page.
      // Both the prerendered and the dynamic path end up here, so both decide
      // the same way.
      const trackerLive = !!(await trackerDeal(asin));
      if (!trackerLive) {
        const cat = await trackerCategory(asin);
        const banner = await endedBanner(cat, (idx.byCat[cat] || []).filter(function (x) { return x.asin !== asin; }).slice(0, 6));
        const headers = new Headers(res.headers);
        for (const name of Object.keys(SECURITY)) if (!headers.has(name)) headers.set(name, SECURITY[name]);
        headers.set("x-takhfidaty-ended", "1");
        // an ended copy must never outlive the fact: if the offer comes
        // back, the very next request has to see the live page
        headers.set("cache-control", "no-store, max-age=0, must-revalidate");
        headers.delete("etag");
        headers.delete("cdn-cache-control");
        headers.delete("content-length");
        const html = await res.clone().text();
        return documentResponse(withAnalytics(markEnded(html, banner)), { status: 200, headers });
      }
    }
  }




  try {
    const type = String(res.headers.get("content-type") || "").toLowerCase();
    if (!type.includes("text/html")) return res;




    const headers = new Headers(res.headers);
    for (const name of Object.keys(SECURITY)) {
      if (!headers.has(name)) headers.set(name, SECURITY[name]);
    }
    // The Pages CDN stamps `access-control-allow-origin: *` on every static
    // file. Nothing on this site needs to read its own HTML from another origin,
    // so the HTML responses drop it.
    headers.delete("access-control-allow-origin");




    const html = await res.clone().text();
    const dated = latestSeen ? withLastSeen(html, latestSeen) : html;
    const verified = await withVerification(dated);
    let out = withAnalytics(withPdpImage(withBrandLabel(withCtaFix(withQuestionLinks(withLinkFix(withSitemapLink(withDisclosure(verified))), path))), path));
    out = withArticleLinks(out, path);
    out = withPdpMobile(out, path);
    out = withTelegramCta(out, path);
    out = withConsent(out);
    out = withBusiness(out);
    if (out.length !== html.length) headers.delete("content-length");




    return await documentResponse(out, {
      status: res.status,
      statusText: res.statusText,
      headers,
    });
  } catch (e) {
    // Never break a page because of a header or a footer line.
    return res;
  }
}
