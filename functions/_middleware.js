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

const RETIRED = new Set(["/admin", "/admin.html", "/admin/"]);

const DISCLOSURE = '<span>As an Amazon Associate I earn from qualifying purchases.</span>';

const CSP = [
  "default-src 'self'",
  "script-src 'self'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' https://m.media-amazon.com https://takhfidaty-go.mosaa31.workers.dev data:",
  "connect-src 'self' https://takhfidaty-go.mosaa31.workers.dev https://takhfidaty-notify.mosaa31.workers.dev https://takhfidaty-deals-api.mosaa31.workers.dev",
  "frame-ancestors 'self'",
  "base-uri 'self'",
  "form-action 'self'",
].join("; ");

const SECURITY = {
  "content-security-policy": CSP,
  "x-frame-options": "SAMEORIGIN",
  "x-content-type-options": "nosniff",
  "referrer-policy": "strict-origin-when-cross-origin",
  "strict-transport-security": "max-age=31536000; includeSubDomains; preload",
};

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


// ── Live-deal fallback for /p/<ASIN> ───────────────────────────────────────────
// The daily job writes a static page per deal at 02:17 UTC, so a deal that goes
// live at 17:00 had no page until the next run and the channel/Reels links 404'd.
// functions/p/[asin].js covers ASINs the tracker API knows; this covers the rest
// by reading the same deals feed the homepage uses (edge-cached 5 minutes).

const FEED = "https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json";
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
  other: "عروض",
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

function dealPage(deal) {
  const asin = String(deal.asin).toUpperCase();
  const title = esc(String(deal.title || "").slice(0, 140));
  const cat = deal.cat || "other";
  const catLabel = CAT_AR[cat] || CAT_AR.other;
  const img = deal.img ? esc(deal.img) : "";
  const url = "https://takhfidaty.pages.dev/p/" + asin;
  const amazon = "https://www.amazon.eg/dp/" + asin + "?tag=" + AFF_TAG;
  return (
    '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">' +
    '<meta name="viewport" content="width=device-width,initial-scale=1">' +
    '<meta name="robots" content="noindex,follow">' +
    '<title>' + title + " — تخفيضاتي</title>" +
    '<meta name="description" content="' + title + " — عرض من قسم " + esc(catLabel) + ' رصدناه على أمازون مصر.">' +
    '<link rel="canonical" href="' + url + '">' +
    '<link rel="stylesheet" href="/assets/site.css">' +
    '<style>.tkp{max-width:960px;margin:0 auto;padding:24px 18px 48px}.tkp-card{background:#fff;border:1px solid #e8e0d1;border-radius:18px;padding:22px;display:grid;grid-template-columns:1fr 300px;gap:24px}@media(max-width:760px){.tkp-card{grid-template-columns:1fr}}.tkp-chip{display:inline-block;background:#f1ece0;border-radius:999px;padding:4px 12px;font-size:13px;color:#3d3a35}.tkp h1{font-size:24px;line-height:1.5;margin:12px 0 16px}.tkp-box{border:1px solid #e8e0d1;border-radius:14px;padding:14px 16px;margin:14px 0}.tkp-btn{display:inline-block;background:#0a0a0e;color:#fff;text-decoration:none;padding:13px 22px;border-radius:12px;font-weight:700}.tkp-note{font-size:13px;color:#6b7280;margin-top:14px}.tkp img{max-width:100%;border-radius:12px}</style>' +
    "</head><body>" +
    '<header class="site-header"><div class="wrap"><a class="brand" href="/">تخفيضاتي</a></div></header>' +
    '<main class="tkp"><div class="tkp-card"><div>' +
    '<span class="tkp-chip">' + esc(catLabel) + "</span>" +
    "<h1>" + title + "</h1>" +
    '<div class="tkp-box"><p style="margin:0;font-weight:700">السعر والحالة على أمازون</p>' +
    '<p class="tkp-note" style="margin:6px 0 0">السعر المعتمد هو اللي في صفحة المنتج على أمازون، وممكن يتغير في أي وقت.</p></div>' +
    '<a class="tkp-btn" href="' + amazon + '" rel="nofollow sponsored noopener" target="_blank">شوف السعر على أمازون</a>' +
    '<p class="tkp-note"><a href="/c/' + esc(cat) + '">كل عروض ' + esc(catLabel) + "</a> · <a href="/">أحدث العروض</a></p>" +
    "</div><div>" + (img ? '<img src="' + img + '" alt="' + title + '" loading="lazy">' : "") + "</div></div></main>" +
    '<footer class="site-footer"><div class="wrap"><div class="footer-bottom">' +
    '<span>© 2026 تخفيضاتي. مفيش أسعار محفوظة على الموقع. السعر المعتمد هو اللي في صفحة المنتج على أمازون.</span>' +
    "<span>" + DISCLOSURE + "</span>" +
    "</div></div></footer></body></html>"
  );
}

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";

  if (RETIRED.has(path) || RETIRED.has(path + "/")) {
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

  const res = await context.next();

  // A live deal with no static page yet: build it from the feed instead of 404.
  const m = ASIN_RE.exec(path);
  if (m && res.status === 404) {
    const deal = await feedDeal(m[1]);
    if (deal && deal.title) {
      return new Response(dealPage(deal), {
        status: 200,
        headers: Object.assign({}, SECURITY, {
          "content-type": "text/html; charset=utf-8",
          "cache-control": "public, max-age=300",
          "x-takhfidaty-feed-page": "1",
        }),
      });
    }
  }

  try {
    const type = String(res.headers.get("content-type") || "").toLowerCase();
    if (!type.includes("text/html")) return res;

    const headers = new Headers(res.headers);
    for (const name of Object.keys(SECURITY)) {
      if (!headers.has(name)) headers.set(name, SECURITY[name]);
    }

    const html = await res.text();
    const out = withDisclosure(html);
    if (out.length !== html.length) headers.delete("content-length");

    return new Response(out, {
      status: res.status,
      statusText: res.statusText,
      headers,
    });
  } catch (e) {
    // Never break a page because of a header or a footer line.
    return res;
  }
}
