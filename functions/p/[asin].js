// functions/p/[asin].js  —  Cloudflare Pages Function for takhfidaty.com
// Target path in the site repo: functions/p/[asin].js
//
// What it does: /p/<ASIN> keeps serving the existing static page when one exists.
// Only when there is no static page (a 404) does it render a dynamic product page
// from the tracker API. Read-only: it never writes anything and never calls Amazon.
//
// Deploy: drop this file in the site repo, push, Pages builds the Function.
// One env var: PRODUCT_API_KEY (Pages secret, same value as the worker secret).
// It is sent as the x-api-key header so the tracker answers at all; without it
// the API refuses with 401 and this page falls back to a real 404.

const API = "https://amazon-eg-price-tracker.mosaa31.workers.dev/api/product";

// 2026-12-30 (المسوق): لينك دعوة موسوم باسم site (createChatInviteLink على @takhfidaty_eg).
// إحصائيات تليجرام بتقول عدد المنضمين من الموقع. لو اللينك فاضي البلوك مبيظهرش خالص.
const TG_INVITE = "https://t.me/+Nu3ERoKv0go3YzU0";
const TG_ICON = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M21.9 4.3 18.9 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.2.2-.4.4-.9.4l.3-4.7 8.5-7.7c.4-.3-.1-.5-.6-.2L7.3 12.9 2.8 11.5c-1-.3-1-1 .2-1.5l17.6-6.8c.8-.3 1.5.2 1.3 1.1Z" fill="currentColor"/></svg>';
const TG_BLOCK = TG_INVITE
  ? '<div class="tg-cta">' +
    '<p class="tg-cta-l1">العرض ده ممكن يخلص في أي وقت</p>' +
    '<p>العروض الجديدة بتنزل على القناة الأول، واللي بيخلص بسرعة بنبعته هناك قبل الموقع.</p>' +
    '<a class="tg-cta-btn" href="' + TG_INVITE + '" target="_blank" rel="noopener">' + TG_ICON + 'انضم للقناة على تليجرام</a>' +
    '</div>'
  : "";
const SITE = "https://takhfidaty.com";
const CHANNEL = "https://t.me/takhfidaty_eg";

// No price is rendered on this page, and there is no flag to turn one on.
// Amazon Associates: a price may only be shown when it comes from Amazon's own
// link or the PA-API. The tracker's price is our own scan, so it never reaches
// the page, the meta tags or the JSON-LD. The page says "السعر على أمازون" and
// links there instead.
// No valid Amazon.eg Associates tag exists yet (the account is on amazon.ae), so
// links stay clean rather than carrying a tag that earns nothing.
const AFF_TAG = "takhfidaty00-21";

const esc = (v) =>
  String(v == null ? "" : v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const CATS = {
  electronics: "إلكترونيات",
  home: "المنزل",
  kitchen: "المطبخ",
  sports: "رياضة",
  fashion: "أزياء",
  beauty: "جمال",
  baby: "أطفال",
  books: "كتب",
  automotive: "سيارات",
  health: "صحة",
  toys: "ألعاب",
  grocery: "بقالة",
};

function page(p) {
  const title = esc(String(p.title || "").slice(0, 140));
  const cat = CATS[p.category] || (p.category ? esc(p.category) : "عروض");
  const img = p.image ? esc(p.image) : "";
  const desc = title + " — عرض من قسم " + cat + " رصدناه على أمازون مصر. السعر والحالة على أمازون، وإيه اللي تراجعه قبل ما تشتري.";
  const product = {
    "@type": "Product",
    name: String(p.title || ""),
    image: p.image ? [p.image] : undefined,
    description: desc,
    sku: p.asin,
    ...(p.brand ? { brand: { "@type": "Brand", name: String(p.brand) } } : {}),
  };
  const jsonld = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "ItemPage",
    name: String(p.title || ""),
    url: SITE + "/p/" + p.asin,
    inLanguage: "ar-EG",
    primaryImageOfPage: p.image ? { "@type": "ImageObject", url: p.image } : undefined,
    mainEntity: product,
  }).replace(/</g, "\\u003c");

  return `<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,follow">
<title>${title} — تخفيضاتي</title>
<meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${SITE}/p/${esc(p.asin)}">
<meta property="og:type" content="product">
<meta property="og:title" content="${title} — تخفيضاتي">
<meta property="og:description" content="${esc(desc)}">
${img ? `<meta property="og:image" content="${img}">` : ""}
<meta property="og:url" content="${SITE}/p/${esc(p.asin)}">
<script type="application/ld+json">${jsonld}</script>
<style>
  :root{--ink:#14181f;--muted:#6b7280;--line:#e7e0d2;--bg:#faf7f0;--card:#fff;--accent:#c62828}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--ink);font-family:"Segoe UI",Tahoma,"Noto Naskh Arabic",Arial,sans-serif;line-height:1.75}
  a{color:inherit}
  header{background:#fff;border-bottom:1px solid var(--line)}
  .wrap{max-width:1000px;margin:0 auto;padding:0 18px}
  .bar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 0;flex-wrap:wrap}
  .brand{font-weight:800;font-size:22px;text-decoration:none}
  nav{display:flex;gap:16px;flex-wrap:wrap;font-size:15px}
  nav a{text-decoration:none;color:var(--muted)}
  nav a:hover{color:var(--ink)}
  .cta-top{background:var(--ink);color:#fff;text-decoration:none;padding:9px 16px;border-radius:999px;font-size:14px}
  main{padding:26px 0 50px}
  .crumb{font-size:13px;color:var(--muted);margin-bottom:16px}
  .card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;display:grid;grid-template-columns:1fr 320px;gap:26px}
  @media(max-width:760px){.card{grid-template-columns:1fr}}
  h1{font-size:26px;line-height:1.45;margin:10px 0 14px}
  @media(max-width:760px){
    h1{font-size:20px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
    .shot img{max-height:260px;object-fit:contain;width:auto;max-width:100%}
    .btns .btn{width:100%;text-align:center;box-sizing:border-box}
    main{padding:18px 0 40px}
    .card{padding:16px}
  }
  @media(max-width:400px){h1{font-size:19px}.shot img{max-height:230px}}
  .badge{display:inline-block;background:#f1ece0;border-radius:999px;padding:4px 12px;font-size:13px;color:var(--muted)}
  .pricebox{border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:16px 0}
  .price{font-size:30px;font-weight:800;margin:0}
  .was{color:var(--muted);font-size:15px;margin:6px 0 0}
  .off{color:var(--accent);font-weight:700}
  .advice{background:#f7f4ec;border-radius:12px;padding:12px 14px;font-size:15px;margin:14px 0}
  .unit{font-size:14px;color:var(--muted);margin:8px 0 0}
  .btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:18px}
  .btn{display:inline-block;background:var(--ink);color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px}
  .btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
  .shot{border:1px solid var(--line);border-radius:14px;background:#fff;padding:10px;text-align:center}
  .shot img{max-width:100%;height:auto;border-radius:8px}
  .note{font-size:13px;color:var(--muted);margin-top:14px}
  .tg-cta{flex-basis:100%;margin-top:12px;background:#f1ece0;border:1px solid #e8e0d1;border-radius:12px;padding:14px 16px}
  .tg-cta p{margin:0;font-size:14px;line-height:1.7;color:#0a0a0e}
  .tg-cta .tg-cta-l1{font-weight:700}
  .tg-cta .tg-cta-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;background:#229ED9;color:#fff;text-decoration:none;padding:12px 20px;border-radius:12px;font-weight:700;font-size:15px;margin-top:10px}
  @media(max-width:760px){.tg-cta .tg-cta-btn{width:100%;box-sizing:border-box}}
  footer{border-top:1px solid var(--line);background:#fff}
  .foot{display:flex;gap:18px;flex-wrap:wrap;padding:18px 0;font-size:14px;color:var(--muted)}
  .foot a{text-decoration:none}
</style>
</head>
<body>
<header><div class="wrap bar">
  <a class="brand" href="/">تخفيضاتي ٪</a>
  <nav>
    <a href="/">الرئيسية</a>
    <a href="/deals">عرض النهاردة</a>
    <a href="/articles">المقالات</a>
    <a href="/about">إزاي بنختار</a>
    <a href="/contact">تواصل</a>
  </nav>
  <a class="cta-top" href="${CHANNEL}">القناة على تليجرام</a>
</div></header>
<main><div class="wrap">
  <div class="crumb"><a href="/">الرئيسية</a> ← <a href="/deals">كل العروض</a> ← ${cat}</div>
  <div class="card">
    <div>
      <span class="badge">${cat}</span>
      <h1>${title}</h1>
      <p class="price-line"><span class="pl-d">السعر بيتغير على أمازون كل يوم. إحنا بنعرض اللي مابيتغير: المنتج.</span><span class="pl-m">السعر على أمازون، لأنه بيتغير.</span></p>
      <div class="pricebox">
        <p class="price">السعر بيتشوف على أمازون</p>
      </div>
      <div class="btns">
        <a class="btn" href="https://www.amazon.eg/dp/${esc(p.asin)}?tag=${AFF_TAG}" rel="nofollow sponsored noopener" target="_blank">شوف السعر على أمازون</a>
        <a class="btn ghost" href="/deals">شوف كل العروض</a>
        ${TG_BLOCK}
      </div>
      <p class="note">السعر والحالة بيتشوفوا على أمازون وقت ما تفتح الرابط. الصفحة دي بتتحدث تلقائيًا.</p>
    </div>
    <div class="shot">${img ? `<img src="${img}" alt="${title}" loading="lazy">` : ""}</div>
  </div>
</div></main>
<footer><div class="wrap foot">
  <a href="/">الرئيسية</a><a href="/deals">عرض النهاردة</a><a href="/articles">المقالات</a><a href="/about">إزاي بنختار</a><a href="/contact">تواصل</a>
  <span>· ASIN ${esc(p.asin)}</span>
</div></footer>
<script src="/assets/site.js" defer></script>
</body>
</html>`;
}

// صفحة 404 حقيقية بحالة 404: نفس صفحة الموقع (فيها بحث وروابط أقسام)، مش تحويل ومش صفحة بيضاء.
const FALLBACK_404 = '<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>الصفحة مش موجودة — تخفيضاتي</title><body style="font-family:system-ui;padding:40px;text-align:center"><h1>الصفحة مش موجودة</h1><p><a href="/">أحدث العروض</a> · <a href="/deals">كل العروض</a> · <a href="/articles">المقالات</a></p></body></html>';

async function notFound(staticRes) {
  let body = "";
  try { if (staticRes && staticRes.status === 404) body = await staticRes.text(); } catch (e) { body = ""; }
  if (!body || body.length < 200) body = FALLBACK_404;
  return new Response(body, {
    status: 404,
    headers: {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "public, max-age=60",
      "x-takhfidaty-dynamic": "404",
    },
  });
}

export async function onRequestGet(context) {
  const { params, next } = context;
  const asin = String((params && params.asin) || "").toUpperCase();

  // 1) The static page always wins.
  const staticRes = await next();
  if (staticRes.status !== 404) return staticRes;
  if (!/^[A-Z0-9]{10}$/.test(asin)) return staticRes;

  // 2) No static page: try the tracker API (read-only, cached 5 min at the edge).
  let product = null;
  try {
    const apiKey = String((context.env && context.env.PRODUCT_API_KEY) || "");
    const res = await fetch(`${API}/${asin}`, {
      headers: apiKey ? { "x-api-key": apiKey } : {},
      cf: { cacheTtl: 300, cacheEverything: true },
    });
    if (res.ok) product = await res.json();
  } catch (e) {
    product = null;
  }
  // The page is Arabic: the deals row's Arabic title wins over the English title
  // parsed off Amazon (the API sends both, title_ar first when it has one).
  if (product && product.title_ar) product.title = String(product.title_ar);
  // A brand name on its own is not a product title: send it to the deals page like a missing page.
  if (product && product.title && String(product.title).trim().split(/\s+/).length < 3) {
    return notFound(staticRes);
  }
  if (!product || !product.title) {
    // ASIN صالح بس مفيش بيانات: العرض خلص والصفحة اتشالت. 404 حقيقي بحالة 404،
    // عشان جوجل ما يعتبرهاش soft-404 وتاكل ميزانية زحف على روابط ميتة.
    return notFound(staticRes);
  }

  return new Response(page(product), {
    status: 200,
    headers: {
      "content-type": "text/html; charset=utf-8",
      "cache-control": "public, max-age=300",
      "x-takhfidaty-dynamic": "1",
    },
  });
}

export async function onRequestHead(context) {
  const res = await onRequestGet(context);
  return new Response(null, { status: res.status, headers: res.headers });
}

