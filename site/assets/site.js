/* مصدر الزيارة + عدّاد الكليكات — أول طرف، من غير كوكيز ولا بيانات شخصية.
   بيقرا src (أو utm_source) من اللينك، بيفضل مع المستخدم في نفس التاب،
   وبيسجل: زيارة الصفحة، وكل ضغطة على لينك أمازون مع المصدر.
   لينك أمازون بيفضل مباشر والكليك بيتسجل بـbeacon.


   التاج: TAG فاضي = اللينك بيطلع نضيف من غير tag. لو اتحط تاج، بيتطبق على
   كل لينكات أمازون في الصفحة. (أحمد قرر نشيل takhfidaty-21 لحد ما يبقى
   فيه حساب مصري شغال.) */
// Keep keyboard navigation inside the dialog, then restore focus on close.
window.tkModalFocus = (function () {
  var active = null;
  function close(root) {
    if (!active || active.root !== root) return;
    var entry = active;
    active = null;
    document.removeEventListener('keydown', key, true);
    entry.background.forEach(function (el) { el.inert = false; });
    if (entry.previous && entry.previous.isConnected) entry.previous.focus({preventScroll:true});
  }
  function items(card) {
    return Array.from(card.querySelectorAll('a[href],button:not([disabled]),input:not([disabled]),textarea:not([disabled]),[tabindex="0"]'))
      .filter(function (el) { return el.getClientRects().length > 0; });
  }
  function key(e) {
    if (!active) return;
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); active.dismiss(); return; }
    if (e.key !== 'Tab') return;
    var focus = items(active.card), i = focus.indexOf(document.activeElement);
    if (!focus.length) { e.preventDefault(); active.card.focus(); return; }
    if (i < 0 || (e.shiftKey ? i === 0 : i === focus.length - 1)) {
      e.preventDefault(); focus[e.shiftKey ? focus.length - 1 : 0].focus();
    }
  }
  function open(root, card, dismiss) {
    if (active && active.root === root) return;
    if (active) active.dismiss();
    var previous = document.activeElement;
    var background = Array.from(document.body.children).filter(function (el) {
      return el !== root && !el.inert && !/^(SCRIPT|STYLE|LINK)$/.test(el.tagName);
    });
    background.forEach(function (el) { el.inert = true; });
    active = {root:root,card:card,dismiss:dismiss,previous:previous,background:background};
    document.addEventListener('keydown', key, true);
    var first = items(card)[0] || card;
    first.focus({preventScroll:true});
  }
  return {open:open,close:close};
})();

(function () {
  var WORKER = 'https://takhfidaty-go.mosaa31.workers.dev';
  var KEY = 'tk_src';
  var TAG = 'takhfidaty00-21';
  var OK = /^[a-z0-9_-]{1,24}$/;
  var AMZ_LINK = /^https?:\/\/(?:www\.)?amazon\.[a-z.]{2,6}\//i;
  var AMZ_ASIN = /^https?:\/\/(?:www\.)?amazon\.[a-z.]{2,6}\/(?:[^?#]*\/)?(?:dp|gp\/product)\/([A-Z0-9]{10})/i;


  function clean(v) {
    v = String(v || '').toLowerCase().trim().slice(0, 24);
    return OK.test(v) ? v : '';
  }
  function q(name) {
    try { return new URLSearchParams(location.search).get(name) || ''; } catch (e) { return ''; }
  }
  function ownHost() {
    try { return String(location.hostname || '').replace(/^www\./, ''); } catch (e) { return ''; }
  }


  function fromReferrer() {
    var r = '';
    try { r = document.referrer || ''; } catch (e) {}
    if (!r) return '';
    try {
      var h = new URL(r).hostname.replace(/^www\./, '');
      /* تنقل جوه الموقع نفسه مش مصدر: بنسيب المصدر اللي اتخزن في التاب */
      if (h && h === ownHost()) return '';
      if (/(^|\.)facebook\.com$/.test(h) || /(^|\.)fb\.me$/.test(h)) return 'fb';
      if (/(^|\.)t\.me$/.test(h) || /telegram/.test(h)) return 'tg';
      if (/(^|\.)google\./.test(h) || h === 'google.com') return 'google';
      if (/(^|\.)bing\.com$/.test(h)) return 'bing';
      if (/(^|\.)instagram\.com$/.test(h)) return 'ig';
      if (/(^|\.)twitter\.com$/.test(h) || /(^|\.)x\.com$/.test(h)) return 'x';
      if (/(^|\.)whatsapp\.com$/.test(h) || /(^|\.)wa\.me$/.test(h)) return 'wa';
      return 'ref-' + h.replace(/[^a-z0-9]/g, '').slice(0, 12);
    } catch (e) { return ''; }
  }


  var src = clean(q('src') || q('utm_source'));
  if (!src) {
    try { src = clean(sessionStorage.getItem(KEY)); } catch (e) { src = ''; }
  }
  if (!src) src = clean(fromReferrer());
  if (!src) src = 'direct';
  /* بنخزن المصدر دايمًا (حتى direct) عشان التنقل الداخلي يفضل على نفس المصدر */
  try { sessionStorage.setItem(KEY, src); } catch (e) {}


  try {
    var px = new Image(1, 1);
    px.crossOrigin = 'anonymous';
    px.referrerPolicy = 'no-referrer';
    /* 2027-01-01 (main/Ahmed): الـreferrer الخام كمان — الوركر بياخد الدومين+المسار بس،
       بيشيل أي query string، وبحد ٢٠٠ حرف. عشان نعرف المصدر الحقيقي مش الليبل. */
    var refRaw = '';
    try { refRaw = document.referrer || ''; } catch (e) { refRaw = ''; }
    px.src = WORKER + '/v?p=' + encodeURIComponent(location.pathname) +
      '&s=' + encodeURIComponent(src) + '&r=' + encodeURIComponent(refRaw.slice(0, 500)) +
      '&n=' + Math.random().toString(36).slice(2);
  } catch (e) {}




  // --- share ---------------------------------------------------------------
  // 2026-12-31 (main): أي لينك بيطلع من الموقع لازم يكون موسوم، وإلا الزيارة بتتحسب
  // «مباشر» والمصدر بيضيع. بنوسم لينكاتنا بس — أمازون وتليجرام مبتتلمسش.
  function withUtm(u) {
    try {
      var x = new URL(u, location.href);
      if (x.hostname !== location.hostname) return u;
      var m = location.pathname.match(/^\/p\/([A-Z0-9]{10})/);
      x.searchParams.set('utm_source', 'share');
      x.searchParams.set('utm_medium', 'social');
      x.searchParams.set('utm_campaign', m ? m[1] : '');
      return x.toString();
    } catch (e) { return u; }
  }

  function shareUrl(u, t) {
    u = withUtm(u);
    return {
      wa: 'https://wa.me/?text=' + encodeURIComponent(t + ' ' + u),
      fb: 'https://www.facebook.com/sharer/sharer.php?u=' + encodeURIComponent(u),
      tg: 'https://t.me/share/url?url=' + encodeURIComponent(u) + '&text=' + encodeURIComponent(t)
    };
  }


  function closeSharePop() {
    var p = document.getElementById('tk-share-pop');
    if (p) { window.tkModalFocus.close(p); p.remove(); }
  }


  function openSharePop(u, t) {
    var mobile = false;
    try {
      mobile = window.matchMedia('(max-width: 720px)').matches || window.matchMedia('(pointer: coarse)').matches;
    } catch (e) {}
    if (mobile && navigator.share) {
      try { navigator.share({ title: t, url: withUtm(u) }).catch(function () {}); return; } catch (e) {}
    }
    closeSharePop();
    var L = shareUrl(u, t);
    var pop = document.createElement('div');
    pop.id = 'tk-share-pop';
    pop.className = 'tk-share-pop';
    pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-modal', 'true');
    pop.tabIndex = -1;
    pop.setAttribute('aria-label', 'شارك العرض');
    var box = document.createElement('div');
    box.className = 'tk-share-box';
    var h = document.createElement('p');
    h.className = 'tk-share-title';
    h.textContent = 'شارك العرض';
    box.appendChild(h);
    var mk = function (label, href, cls) {
      var a = document.createElement('a');
      a.className = 'tk-share-opt ' + (cls || '');
      a.textContent = label;
      if (href) { a.href = href; a.target = '_blank'; a.rel = 'noopener'; }
      else {
        a.href = '#';
        a.addEventListener('click', function (ev) {
          ev.preventDefault();
          var done = function () { a.textContent = 'اتنسخ ✓'; };
          try {
            if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(done, done);
            else done();
          } catch (e) { done(); }
        });
      }
      box.appendChild(a);
    };
    mk('واتساب', L.wa, 'is-wa');
    mk('فيسبوك', L.fb, 'is-fb');
    mk('تليجرام', L.tg, 'is-tg');
    mk('انسخ اللينك', null, 'is-copy');
    var x = document.createElement('button');
    x.type = 'button';
    x.className = 'tk-share-close';
    x.textContent = 'إلغاء';
    x.addEventListener('click', closeSharePop);
    box.appendChild(x);
    pop.appendChild(box);
    pop.addEventListener('click', function (ev) { if (ev.target === pop) closeSharePop(); });
    document.body.appendChild(pop);
    window.tkModalFocus.open(pop, pop, closeSharePop);
  }
  window.tkShare = openSharePop;
  window.tkShareClose = closeSharePop;


  function addProductShare() {
    var deal = document.querySelector('main .btn-deal');
    if (!deal || document.getElementById('tk-share-btn')) return;
    var b = document.createElement('button');
    b.type = 'button';
    b.id = 'tk-share-btn';
    b.className = 'btn btn-share';
    b.textContent = 'شارك العرض';
    b.addEventListener('click', function () { openSharePop(location.href, document.title); });
    deal.parentNode.insertBefore(b, deal.nextSibling);
  }


  try {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', addProductShare);
    else addProductShare();
  } catch (e) {}


  function fixTag(a) {
    var href = '';
    try { href = a.href || a.getAttribute('href') || ''; } catch (e) { return; }
    if (!AMZ_LINK.test(href)) return;
    try {
      var u = new URL(href);
      if (TAG) {
        if (u.searchParams.get('tag') !== TAG) {
          u.searchParams.set('tag', TAG);
          a.setAttribute('href', u.toString());
        }
      } else if (u.searchParams.has('tag')) {
        u.searchParams.delete('tag');
        a.setAttribute('href', u.toString());
      }
    } catch (e) {}
  }


  function asinOf(a) {
    var href = '';
    try { href = a.getAttribute('href') || a.href || ''; } catch (e) { href = ''; }
    if (!href) return '';
    try { href = new URL(href, location.href).toString(); } catch (e) {}
    var m = href.match(AMZ_ASIN);
    /* /go/<ASIN> is the same click: the internal redirect hides the amazon URL */
    if (!m) {
      try {
        var u = new URL(href);
        if (u.origin === location.origin) m = u.pathname.match(/^\/go\/([A-Z0-9]{10})$/i);
      } catch (e) {}
    }
    return m ? m[1].toUpperCase() : '';
  }


  function track(asin) {
    var u = WORKER + '/c?asin=' + encodeURIComponent(asin) +
      '&src=' + encodeURIComponent(src) +
      '&p=' + encodeURIComponent(location.pathname);
    try {
      if (navigator.sendBeacon) { navigator.sendBeacon(u); return; }
    } catch (e) {}
    try {
      var im = new Image(1, 1);
      im.crossOrigin = 'anonymous';
      im.referrerPolicy = 'no-referrer';
      im.src = u;
    } catch (e) {}
  }


  function amazonLinks() {
    var out = [];
    var as = document.querySelectorAll('a[href]');
    for (var i = 0; i < as.length; i++) {
      var h = as[i].getAttribute('href') || '';
      if (AMZ_LINK.test(h) || AMZ_LINK.test(as[i].href || '')) out.push(as[i]);
    }
    return out;
  }


  function prepareAll() {
    var as = amazonLinks();
    for (var i = 0; i < as.length; i++) fixTag(as[i]);
  }


  document.addEventListener('click', function (e) {
    var t = e.target;
    var a = t && t.closest ? t.closest('a[href]') : null;
    if (!a) return;
    var asin = asinOf(a);
    if (!asin) return;
    fixTag(a);
    track(asin);
  }, true);


  /* كليك بالكيبورد أو فتح في تاب جديد من غير ماوس */
  document.addEventListener('auxclick', function (e) {
    var t = e.target;
    var a = t && t.closest ? t.closest('a[href]') : null;
    if (!a) return;
    var asin = asinOf(a);
    if (!asin) return;
    fixTag(a);
    track(asin);
  }, true);


  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', prepareAll);
  } else {
    prepareAll();
  }
  window.addEventListener('load', prepareAll);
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


(function () {
  var form = document.getElementById('contact-compose');
  if (!form) return;
  form.hidden = false;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!form.reportValidity()) return;
    var topic = document.getElementById('contact-topic').value.replace(/[\r\n]+/g, ' ').trim();
    var message = document.getElementById('contact-message').value.trim();
    if (!topic || !message) return;
    var recipient = form.getAttribute('data-recipient');
    if (!recipient) return;
    document.getElementById('contact-compose-note').textContent = 'لو تطبيق البريد فتح، راجع الرسالة واضغط إرسال من هناك. الموقع نفسه ما بعتش حاجة.';
    location.href = 'mailto:' + recipient + '?subject=' + encodeURIComponent(topic) + '&body=' + encodeURIComponent(message);
  });
})();
