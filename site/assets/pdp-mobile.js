/* takhfidaty — product pages, mobile only: burger menu + sticky CTA bar.
   Desktop untouched: everything is gated on matchMedia(max-width:720px). */
(function () {
  var mq = window.matchMedia('(max-width: 720px)');
  var built = false;

  function buildMenu() {
    if (built) return;
    var inner = document.querySelector('.site-header .header-inner');
    if (!inner) return;
    var btn = document.createElement('button');
    btn.id = 'tk-burger';
    btn.type = 'button';
    btn.setAttribute('aria-label', '\u0627\u0644\u0642\u0627\u0626\u0645\u0629');
    btn.setAttribute('aria-expanded', 'false');
    btn.textContent = '\u2630';
    var menu = document.createElement('div');
    menu.id = 'tk-menu';
    menu.setAttribute('data-open', '0');
    menu.innerHTML = '<a href="https://t.me/takhfidaty_eg" target="_blank" rel="noopener">\u0627\u0644\u0642\u0646\u0627\u0629 \u0639\u0644\u0649 \u062a\u0644\u064a\u062c\u0631\u0627\u0645</a>'
      + '<a href="/about">\u0625\u0632\u0627\u064a \u0628\u0646\u062e\u062a\u0627\u0631</a>'
      + '<a href="/contact">\u062a\u0648\u0627\u0635\u0644</a>';
    inner.appendChild(btn);
    inner.appendChild(menu);
    btn.addEventListener('click', function () {
      var open = menu.getAttribute('data-open') === '1';
      menu.setAttribute('data-open', open ? '0' : '1');
      btn.setAttribute('aria-expanded', open ? 'false' : 'true');
    });
    document.addEventListener('click', function (e) {
      if (!inner.contains(e.target)) {
        menu.setAttribute('data-open', '0');
        btn.setAttribute('aria-expanded', 'false');
      }
    });
    built = true;
  }

  function buildBar() {
    if (document.querySelector('.tk-bar')) return;
    var cta = document.querySelector('a[href*="workers.dev/go/"]') || document.querySelector('a[href*="/go/"]');
    if (!cta) return;
    var bar = document.createElement('div');
    bar.className = 'tk-bar';
    var a = document.createElement('a');
    a.href = cta.href;
    a.textContent = '\u0634\u0648\u0641 \u0627\u0644\u0633\u0639\u0631 \u0639\u0644\u0649 \u0623\u0645\u0627\u0632\u0648\u0646';
    bar.appendChild(a);
    document.body.appendChild(bar);
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) {
          document.body.classList.toggle('tk-bar-on', !e.isIntersecting);
        });
      }, { threshold: 0.9 }).observe(cta);
    }
  }

  function apply() {
    if (mq.matches) {
      document.body.classList.add('pdp-m');
      buildMenu();
      buildBar();
    } else {
      document.body.classList.remove('pdp-m');
      document.body.classList.remove('tk-bar-on');
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', apply);
  } else {
    apply();
  }
  if (mq.addEventListener) mq.addEventListener('change', apply);
})();
