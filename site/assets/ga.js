/* GA4 bootstrap + key events — loaded only after cookie consent.
   External file because the site CSP allows only 'self' scripts (no inline).
   Injected by scripts/notify.py into every page's <head> and by
   functions/_middleware.js on pages rendered on request.

   2027-01-01: the Google tag is no longer a plain <script> in the head. It is
   created here, and only when localStorage tk_consent_v1 === 'granted'
   (set by assets/consent.js). Before consent nothing is requested from
   googletagmanager.com and no _ga cookie exists. */
(function () {
  var CONSENT_KEY = 'tk_consent_v1';
  var GA_ID = 'G-ZSPQGPRZQC';
  var loaded = false;
  var off = false;

  function granted() {
    try { return localStorage.getItem(CONSENT_KEY) === 'granted'; } catch (e) { return false; }
  }

  function loadTag() {
    if (loaded || off) return;
    loaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(s);
    boot();
  }

  function boot() {
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    window.gtag = window.gtag || gtag;
    gtag('js', new Date());
    gtag('config', GA_ID, { send_page_view: true });

    var path = location.pathname || '/';
    var pm = path.match(/^\/p\/([A-Z0-9]{10})/);
    var asin = pm ? pm[1] : null;

    // مصدر الزيارة (تليجرام/فيسبوك/بحث/مباشر) لازم يتحفظ ويتحط على كل حدث.
    // التخزين ده كمان بعد الموافقة بس: قبلها بنقرا الـquery من غير ما نسجّل حاجة.
    var qs = new URLSearchParams(location.search || '');
    var src = qs.get('src') || qs.get('utm_source') || '';
    try {
      if (src) sessionStorage.setItem('tk_src', src);
      else src = sessionStorage.getItem('tk_src') || '';
    } catch (e) { /* private mode: نكمل بالـquery بس */ }
    window.dataLayer.push({ event: 'tk_context', src: src || 'direct', page_path: path });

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
      if (off) return;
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
  }

  document.addEventListener('tk-consent-granted', loadTag);
  document.addEventListener('tk-consent-denied', function () { off = true; });
  if (granted()) loadTag();
})();
