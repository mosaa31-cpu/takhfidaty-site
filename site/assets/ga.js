/* GA4 bootstrap + key events.
   External file because the site CSP allows only 'self' scripts (no inline).
   Deployed by scripts/notify.py into every page's <head>. */
window.dataLayer = window.dataLayer || [];
function gtag(){ dataLayer.push(arguments); }
gtag('js', new Date());
gtag('config', 'G-ZSPQGPRZQC', { send_page_view: true });

(function () {
  var path = location.pathname || '/';
  var pm = path.match(/^\/p\/([A-Z0-9]{10})/);
  var asin = pm ? pm[1] : null;

  // 2026-12-31 (main): مصدر الزيارة (تليجرام/فيسبوك/بحث/مباشر) لازم يتحفظ ويتحط على
  // كل حدث، وإلا كل كليك بيبان «مباشر» ومش بنعرف أي قناة بتجيب الدخل.
  var qs = new URLSearchParams(location.search || '');
  var src = qs.get('src') || qs.get('utm_source') || '';
  try {
    if (src) sessionStorage.setItem('tk_src', src);
    else src = sessionStorage.getItem('tk_src') || '';
  } catch (e) { /* private mode: نكمل بالـquery بس */ }
  window.dataLayer.push({ event: 'tk_context', src: src || 'direct', page_path: path });

  // 2026-12-31 (main): القسم من مسار التصنيف في الصفحة نفسها، مش من تخمين.
  var catLink = document.querySelector('a[href^="/c/"]');
  var category = catLink ? (catLink.getAttribute('href') || '').split('/')[2] || '' : '';

  if (asin) {
    gtag('event', 'product_view', {
      asin: asin,
      category: category,
      src: src || 'direct',
      page_location: location.href,
      page_title: document.title
    });
  }

  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a') : null;
    if (!a) return;
    var raw = a.getAttribute('href') || '';
    var href = a.href || raw;
    var text = (a.innerText || '').replace(/\s+/g, ' ').trim().slice(0, 100);
    var p = {
      link_url: href,
      link_text: text,
      page_location: location.href,
      src: src || 'direct',
      // 2026-12-31 (main): الصفحة بتتحوّل لأمازون بعد الكليك مباشرة، فالحدث العادي بيتضيع.
      // beacon بيتبعت حتى لو الصفحة اتقفلت — من غيره كل كليك أفلييت بيتحسب صفر.
      transport_type: 'beacon'
    };
    if (asin) p.asin = asin;
    if (category) p.category = category;

    if (/amazon\./i.test(href) || /^\/go\//.test(raw) || /takhfidaty-go|workers\.dev\/go\//i.test(href)) {
      gtag('event', 'affiliate_click', p);
    } else if (/t\.me\//i.test(href)) {
      p.cta = 'telegram';
      gtag('event', 'cta_click', p);
    } else if (a.closest('.pdp') || a.closest('.pdp-body')) {
      p.cta = 'pdp';
      gtag('event', 'cta_click', p);
    }
  }, true);
})();
