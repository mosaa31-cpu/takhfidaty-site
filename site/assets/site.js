/* مصدر الزيارة + عدّاد كليكات أمازون — أول طرف، من غير كوكيز ولا بيانات شخصية.
   بيقرا src (أو utm_source) من اللينك، بيفضل مع المستخدم في نفس التاب،
   وبيسجل: زيارة الصفحة، وكل ضغطة على لينك أمازون مع المصدر. */
(function () {
  var WORKER = 'https://takhfidaty-go.mosaa31.workers.dev';
  var KEY = 'tk_src';
  var OK = /^[a-z0-9_-]{1,24}$/;

  function clean(v) {
    v = String(v || '').toLowerCase().trim().slice(0, 24);
    return OK.test(v) ? v : '';
  }
  function q(name) {
    try { return new URLSearchParams(location.search).get(name) || ''; } catch (e) { return ''; }
  }

  function fromReferrer() {
    var r = '';
    try { r = document.referrer || ''; } catch (e) {}
    if (!r) return '';
    try {
      var h = new URL(r).hostname.replace(/^www\./, '');
      if (/(^|\.)facebook\.com$/.test(h) || /(^|\.)fb\.me$/.test(h) || /(^|\.)m\.facebook\.com$/.test(h)) return 'fb';
      if (/(^|\.)t\.me$/.test(h) || /telegram/.test(h)) return 'tg';
      if (/(^|\.)google\./.test(h) || h === 'google.com') return 'google';
      if (/(^|\.)bing\.com$/.test(h)) return 'bing';
      if (/(^|\.)instagram\.com$/.test(h)) return 'ig';
      return 'ref-' + h.replace(/[^a-z0-9]/g, '').slice(0, 12);
    } catch (e) { return ''; }
  }

  var src = clean(q('src') || q('utm_source'));
  if (src) {
    try { sessionStorage.setItem(KEY, src); } catch (e) {}
  } else {
    try { src = clean(sessionStorage.getItem(KEY)); } catch (e) { src = ''; }
    if (!src) src = clean(fromReferrer());
    if (!src) src = 'direct';
  }

  try {
    var px = new Image(1, 1);
    px.referrerPolicy = 'no-referrer';
    px.src = WORKER + '/v?p=' + encodeURIComponent(location.pathname) +
      '&s=' + encodeURIComponent(src) + '&n=' + Math.random().toString(36).slice(2);
  } catch (e) {}

  function idOf(href) {
    if (!href) return '';
    var m = href.match(/^\/go\/([A-Za-z0-9_-]{1,40})/) ||
      href.match(/^https?:\/\/www\.amazon\.eg\/dp\/([A-Z0-9]{10})/i) ||
      href.match(/^https:\/\/takhfidaty-go\.mosaa31\.workers\.dev\/go\/([A-Za-z0-9_-]{1,40})/);
    return m ? m[1] : '';
  }
  function tag(a) {
    var id = idOf(a.getAttribute('href') || '');
    if (!id) return;
    a.setAttribute('href', WORKER + '/go/' + id + '?src=' + encodeURIComponent(src));
  }
  function tagAll() {
    var as = document.querySelectorAll('a[href]');
    for (var i = 0; i < as.length; i++) tag(as[i]);
  }
  document.addEventListener('click', function (e) {
    var t = e.target;
    var a = t && t.closest ? t.closest('a[href]') : null;
    if (a) tag(a);
  }, true);
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', tagAll);
  } else {
    tagAll();
  }
  window.addEventListener('load', tagAll);
})();

(function () {
  var grid = document.getElementById('deals-grid');
  var buttons = document.querySelectorAll('.filter');
  if (grid && buttons.length) {
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.getAttribute('data-filter');
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        grid.querySelectorAll('.deal').forEach(function (card) {
          var show = f === 'all' || card.getAttribute('data-cat') === f;
          card.style.display = show ? '' : 'none';
        });
      });
    });
  }
})();
