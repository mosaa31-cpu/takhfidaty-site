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
