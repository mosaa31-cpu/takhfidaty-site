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

  if (asin) {
    gtag('event', 'product_view', {
      asin: asin,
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
    var p = { link_url: href, link_text: text, page_location: location.href };
    if (asin) p.asin = asin;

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
