/* Google Analytics 4 (gtag.js) for takhfidaty.pages.dev.
 *
 * One loader for every page. The middleware (functions/_middleware.js) injects
 * <script src="/assets/ga.js" defer> before </head> on every HTML response, so
 * the static pages, the on-demand /p/<ASIN> pages and the 404 page all carry it
 * without touching the generated HTML.
 *
 * The measurement ID lives here and nowhere else. Nothing on the page is sent
 * to Google except the standard page_view: no user id, no ads signals.
 */
(function () {
  var ID = "G-ZSPQGPRZQC";
  if (!ID || ID.indexOf("XXXX") >= 0) return;

  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  gtag("js", new Date());
  gtag("config", ID, { anonymize_ip: true, send_page_view: true });

  var s = document.createElement("script");
  s.async = true;
  s.crossOrigin = "anonymous";
  s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(ID);
  document.head.appendChild(s);
})();
