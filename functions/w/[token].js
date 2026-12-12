// functions/w/[token].js — صفحة المنتج اللي بيتابعه بوت تخفيضاتي.
//
// اللينك بيبقى رمز عشوائي غير قابل للتخمين: /w/<token>
// الصفحة بتروح تجيب اسم المنتج من الربط الداخلي المحمي بتاع البوت بالرمز نفسه،
// مفيش بحث عام بالكود، ومفيش أي بيانات عن مين بيتابع إيه.
//
// لو الرمز مش معروف → 404 حقيقي بصفحة الموقع. مفيش أسعار ولا ادعاء خصم.
//
// مصدر الاسم: Service Binding اسمه WATCH_PREVIEW (بيئة المعاينة بس) على خدمة
// takhfidaty-watch-preview، مسار /t/<token>، بيرجع {"ok":true,"asin":"...","title":"..."}. مفيش وصول لقاعدة بيانات المتابعات
// من مشروع الموقع. على دومين المعاينة بس (watch-preview.*) وفي غياب الـbinding،
// مفيش أي مسار بديل، ولا أي نداء لدومين تاني، ولا كاش لنتيجة البحث.

const SITE = "https://takhfidaty.pages.dev";
const TOKEN_RE = /^[0-9a-f]{32}$/i;  // ٣٢ خانة سداسية بالظبط، زي ما العقد بيقول

// الصفحة شخصية لصاحبها: مفيش كاش مشترك، ومفيش إرسال لعنوان الصفحة كـreferrer.
const HEADERS = {
  "content-type": "text/html; charset=utf-8",
  "cache-control": "private, no-store, max-age=0",
  "referrer-policy": "no-referrer",
  "x-robots-tag": "noindex, follow",
};

const esc = (v) => String(v == null ? "" : v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function page(title, canonicalPath) {
  const head = title || "المنتج اللي بتتابعه";
  return `<!doctype html><html lang="ar" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(head)} — تخفيضاتي</title>
<meta name="description" content="صفحة المنتج اللي بيتابعه بوت تخفيضاتي. مفيش أسعار محفوظة عندنا — السعر والحالة على أمازون.">
<meta name="robots" content="noindex,follow">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#12161c">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%2312161c'/%3E%3Ctext x='32' y='45' font-size='34' font-family='Arial' font-weight='bold' fill='white' text-anchor='middle'%3E%D9%AA%3C/text%3E%3C/svg%3E">
<style>
/* نسخة مصغّرة مضمّنة: الصفحة تفضل مقروءة ومتنسّقة حتى لو ملف الستايل الخارجي ما وصلش */
:root{--ink:#12161c;--ink2:#414b57;--ink3:#5a6472;--paper:#f7f6f2;--line:#e5e2d9}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:'Cairo','Segoe UI',Tahoma,'Noto Naskh Arabic',Arial,sans-serif;font-size:17px;line-height:1.8}
a{color:inherit;text-decoration:none}
h1{line-height:1.35;font-weight:900;letter-spacing:-.3px}
p{margin:0}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
.site-header{background:#fff;border-bottom:1px solid var(--line)}
.header-inner{display:flex;align-items:center;gap:14px;min-height:64px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px}
.brand-mark{width:34px;height:34px;border-radius:11px;background:var(--ink);color:#fff;display:grid;place-items:center;font-weight:900}
.brand-name{font-weight:900;font-size:20px}
.brand-tag{font-size:12px;color:var(--ink3)}
.nav{display:flex;gap:6px;flex-wrap:wrap}
.nav a{padding:8px 13px;border-radius:999px;font-size:14px;font-weight:700;color:var(--ink2);background:var(--paper);border:1px solid var(--line)}
.aff-disclosure{background:#faf7ee;border-bottom:1px solid var(--line);font-size:12.5px;color:var(--ink2)}
.aff-disclosure-inner{display:flex;flex-wrap:wrap;gap:6px 12px;align-items:center;padding:9px 20px;max-width:1160px;margin:0 auto}
.aff-en{direction:ltr;unicode-bidi:isolate;font-weight:700;color:var(--ink)}
.aff-link{text-decoration:underline;font-weight:700}
.page{max-width:720px;margin:0 auto;padding:36px 20px 10px}
.page h1{font-size:clamp(24px,5vw,34px);margin:0 0 12px}
.btn{display:inline-flex;align-items:center;justify-content:center;border-radius:12px;padding:12px 20px;font-weight:800;font-size:15px;border:1px solid transparent}
.btn-primary{background:var(--ink);color:#fff}
.site-footer{background:var(--ink);color:#cfd4db;margin-top:60px;padding:26px 0}
.footer-bottom{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;font-size:12.5px;color:#9aa3ad}
@media(max-width:720px){.page{padding:24px 16px 10px}.brand-tag{display:none}}
</style>
<link rel="stylesheet" href="/assets/site.css">
</head><body>
<header class="site-header"><div class="wrap header-inner">
  <a class="brand" href="/" aria-label="تخفيضاتي — الصفحة الرئيسية"><span class="brand-mark">٪</span><span class="brand-name">تخفيضاتي</span><span class="brand-tag">عروض ومقالات</span></a>
  <nav class="nav" aria-label="أقسام الموقع"><a href="/">الرئيسية</a><a href="/articles">المقالات</a><a href="/about">إزاي بنختار</a><a href="/contact">تواصل</a></nav>
</div></header>
<div class="aff-disclosure" role="note" aria-label="إفصاح اللينكات التابعة"><div class="wrap aff-disclosure-inner">
  <span class="aff-en" lang="en" dir="ltr">As an Amazon Associate I earn from qualifying purchases.</span>
  <span class="aff-ar">بنشارك في برنامج أمازون أسوشيتس</span>
  <a class="aff-link" href="/disclosure">الإفصاح</a>
</div></div>
<main id="main"><section class="page wrap" style="max-width:720px">
  <p style="font-size:13.5px;color:#6b6459;margin:0 0 6px">صفحة المنتج اللي بيتابعه بوت تخفيضاتي</p>
  <h1 style="margin:0 0 12px">${esc(head)}</h1>
  <p style="margin:0 0 8px">المنتج ده مش ضمن العروض الحالية على تخفيضاتي. البوت بيتابع سعره على أمازون.</p>
  <p style="margin:0 0 18px;font-size:14px;color:#6b6459">مفيش أسعار محفوظة على الموقع — السعر والحالة على أمازون.</p>
  <div style="display:flex;gap:10px;flex-wrap:wrap">
    <a class="btn btn-primary" href="/">شوف العروض الحالية على تخفيضاتي</a>
  </div>
</section></main>
<footer class="site-footer"><div class="wrap"><div class="footer-bottom">
  <span>© 2026 تخفيضاتي. مفيش أسعار محفوظة على الموقع. السعر المعتمد هو اللي في صفحة المنتج على أمازون.</span>
</div></div></footer>
</body></html>`;
}

async function productTitle(token, env, url) {
  // مسار واحد بس: الربط الداخلي على بيئة المعاينة. مفيش أي بديل، ومفيش أي دومين خارجي،
  // ومفيش كاش لنتيجة البحث. لو الربط غايب أو الخدمة مش متاحة → فشل بأمان.
  if (!env || !env.WATCH_PREVIEW) return null;
  try {
    const r = await env.WATCH_PREVIEW.fetch("https://watch-preview.internal/t/" + encodeURIComponent(token), {
      headers: { accept: "application/json" },
    });
    if (!r.ok) return null;
    const data = await r.json();
    if (!data || data.ok !== true) return null;
    return data.title ? String(data.title) : null;
  } catch (e) {
    return null;
  }
}

export async function onRequestGet(context) {
  const { params, env, request } = context;
  const url = new URL(request.url);
  const token = String((params && params.token) || "");
  if (!TOKEN_RE.test(token)) {
    return new Response(page("", url.pathname), { status: 404, headers: HEADERS });
  }
  const title = await productTitle(token, env, url);
  if (!title) {
    return new Response(page("", url.pathname), { status: 404, headers: HEADERS });
  }
  return new Response(page(title, url.pathname), {
    status: 200,
    headers: { ...HEADERS, "x-takhfidaty-watch": "1" },
  });
}

export async function onRequestHead(context) {
  const res = await onRequestGet(context);
  return new Response(null, { status: res.status, headers: res.headers });
}
