/* takhfidaty — web push client. No dependencies, no login. */
(function () {
  'use strict';

  var API = window.TK_API || 'https://takhfidaty-notify.mosaa31.workers.dev';
  var LS = 'tk_push_v1';

  var state = {
    supported: false,
    permission: 'default',
    sub: null,
    watches: [],
    all: false,
    dismissed: false,
    iosGuide: false,
    iosOld: false
  };

  // أيقونات SVG مدمجة: الإيموجي بيطلع مربع فاضي على أجهزة مفيهاش خط إيموجي
  var ICO_BELL = '<svg class="tk-ico" viewBox="0 0 24 24" width="14" height="14" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 2.2a6.2 6.2 0 0 0-6.2 6.2v3.4L4.2 14.9c-.6 1 .1 2.2 1.2 2.2h13.2c1.1 0 1.8-1.2 1.2-2.2l-1.6-3.1V8.4A6.2 6.2 0 0 0 12 2.2Zm0 19.6a3.1 3.1 0 0 0 2.9-2.1H9.1A3.1 3.1 0 0 0 12 21.8Z"/></svg>';
  var ICO_CHECK = '<svg class="tk-ico" viewBox="0 0 24 24" width="17" height="17" aria-hidden="true" focusable="false"><path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" d="M4.5 12.6l5 5 10-11"/></svg>';

  function isPhone() {
    try { return window.matchMedia('(max-width: 720px)').matches; } catch (e) { return false; }
  }
  function isIOS() {
    return /iPad|iPhone|iPod/.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  }
  function isStandalone() {
    return (window.matchMedia && window.matchMedia('(display-mode: standalone)').matches) ||
      window.navigator.standalone === true;
  }
  function supported() {
    return 'serviceWorker' in navigator && 'PushManager' in window && 'Notification' in window;
  }
  function b64ToU8(base64) {
    var pad = '='.repeat((4 - (base64.length % 4)) % 4);
    var raw = atob((base64 + pad).replace(/-/g, '+').replace(/_/g, '/'));
    var out = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) out[i] = raw.charCodeAt(i);
    return out;
  }
  function save() {
    try {
      localStorage.setItem(LS, JSON.stringify({
        watches: state.watches, all: state.all, dismissed: state.dismissed
      }));
    } catch (e) {}
  }
  function load() {
    try {
      var v = JSON.parse(localStorage.getItem(LS) || '{}');
      state.watches = v.watches || [];
      state.all = !!v.all;
      state.dismissed = !!v.dismissed;
    } catch (e) {}
  }

  function post(path, body) {
    return fetch(API + path, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function (r) { return r.json().catch(function () { return {}; }); });
  }

  function ensureSW() {
    return navigator.serviceWorker.register('/sw.js', { scope: '/' })
      .then(function () { return navigator.serviceWorker.ready; });
  }

  function enable() {
    if (!state.supported) return Promise.reject(new Error('unsupported'));
    if (isIOS() && !isStandalone()) { showIOSSheet(); return Promise.reject(new Error('ios_install')); }
    return Notification.requestPermission().then(function (perm) {
      state.permission = perm;
      if (perm !== 'granted') { render(); throw new Error('denied'); }
      return ensureSW().then(function (reg) {
        return fetch(API + '/vapid').then(function (r) { return r.json(); }).then(function (j) {
          return reg.pushManager.getSubscription().then(function (existing) {
            if (existing) return existing;
            return reg.pushManager.subscribe({
              userVisibleOnly: true,
              applicationServerKey: b64ToU8(j.key)
            });
          });
        });
      }).then(function (sub) {
        state.sub = sub;
        state.all = true;
        save();
        return post('/subscribe', { sub: sub.toJSON(), all: true, watches: state.watches });
      }).then(function () { render(); return true; });
    });
  }

  function disable() {
    return (state.sub ? state.sub.unsubscribe() : Promise.resolve())
      .then(function () {
        if (state.sub) return post('/unsubscribe', { endpoint: state.sub.endpoint });
      })
      .then(function () {
        state.sub = null; state.all = false; state.watches = []; save(); render();
      });
  }

  function toggleWatch(asin, btn) {
    var has = state.watches.indexOf(asin) !== -1;
    function apply() {
      return post('/watches', {
        sub: state.sub.toJSON(),
        add: has ? [] : [asin],
        remove: has ? [asin] : [],
        all: state.all
      }).then(function (r) {
        state.watches = (r && r.watches) || state.watches;
        save(); render();
      });
    }
    if (!state.sub) {
      return enable().then(function () { return apply(); }).catch(function () {});
    }
    return apply();
  }

  /* ---------- UI ---------- */
  function el(tag, cls, html) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }

  function banner() {
    if (document.getElementById('tk-modal')) return;
    var slot = document.getElementById('tk-notify-slot');
    if (!slot) return;
    slot.innerHTML = '';
    if (!state.supported && !state.iosGuide && !state.iosOld) return;
    if (state.dismissed && !state.sub) return;

    var box = el('div', 'tk-banner' + (state.sub ? ' is-on' : ''));

    var icon = el('div', 'tk-banner-icon', state.sub ? ICO_CHECK : ICO_BELL);
    var copy = el('div', 'tk-banner-copy');
    if (state.sub) {
      copy.appendChild(el('b', null, 'الإشعارات مفعّلة'));
      copy.appendChild(el('span', null, 'هنبعتلك أول ما ينزل عرض جديد. تقدر تتابع منتج معين بالزر اللي جنبه.'));
    } else if (state.iosGuide) {
      copy.appendChild(el('b', null, 'الإشعارات على الآيفون خطوتين'));
      copy.appendChild(el('span', null, 'ضيف الموقع للشاشة الرئيسية، وبعدها فعّل الإشعارات من الأيقونة. من غير تسجيل.'));
    } else if (state.iosOld) {
      copy.appendChild(el('b', null, 'الإشعارات محتاجة iOS 16.4'));
      copy.appendChild(el('span', null, 'حدّث نظام الآيفون، وبعدها افتح الموقع من الأيقونة على الشاشة الرئيسية.'));
    } else if (state.permission === 'denied') {
      copy.appendChild(el('b', null, 'الإشعارات مقفولة من المتصفح'));
      copy.appendChild(el('span', null, 'افتح إعدادات الموقع في المتصفح واسمح بالإشعارات، وبعدها ارجع هنا.'));
    } else {
      copy.appendChild(el('b', null, isPhone() ? 'عايز تعرف أول ما ينزل عرض؟' : 'عايز تعرف أول ما ينزل عرض؟'));
      copy.appendChild(el('span', null, 'فعّل الإشعارات — من غير تسجيل ومن غير إيميل. تقدر تقفلها في أي وقت.'));
    }

    var actions = el('div', 'tk-banner-actions');
    if (state.iosGuide && !state.sub) {
      var how = el('button', 'btn btn-primary btn-sm', 'إزاي؟');
      how.type = 'button';
      how.addEventListener('click', function () { showIOSSheet(); });
      actions.appendChild(how);
    } else if (!state.sub && state.permission !== 'denied') {
      var onLabel = isPhone() ? 'فعّل' : 'فعّل الإشعارات';
      var on = el('button', 'btn btn-primary btn-sm', onLabel);
      on.type = 'button';
      on.addEventListener('click', function () {
        on.disabled = true; on.textContent = '...';
        enable().catch(function () { on.disabled = false; on.textContent = onLabel; });
      });
      actions.appendChild(on);
    }
    if (state.sub) {
      var off = el('button', 'tk-link', 'إيقاف');
      off.type = 'button';
      off.addEventListener('click', function () { disable(); });
      actions.appendChild(off);
    }
    if (!state.sub) {
      var x = el('button', 'tk-x', '×');
      x.type = 'button';
      x.setAttribute('aria-label', 'إخفاء');
      x.addEventListener('click', function () { state.dismissed = true; save(); render(); });
      actions.appendChild(x);
    }

    box.appendChild(icon);
    box.appendChild(copy);
    box.appendChild(actions);
    slot.classList.remove('tk-slot-hidden');
    slot.appendChild(box);
  }

  function asinOf(card) {
    var a = card.getAttribute ? card.getAttribute('data-asin') : null;
    if (a && /^[A-Z0-9]{10}$/.test(a)) return a;
    var links = card.querySelectorAll('a[href*="/dp/"], a[href*="/gp/product/"]');
    for (var i = 0; i < links.length; i++) {
      var href = links[i].getAttribute('href') || '';
      var m = href.match(/\/(?:dp|gp\/product)\/([A-Z0-9]{10})/);
      if (m) return m[1];
    }
    return null;
  }

  function watchButtons() {
    var cards = document.querySelectorAll('[data-asin], .deal');
    for (var i = 0; i < cards.length; i++) {
      var card = cards[i];
      var asin = asinOf(card);
      if (!asin) continue;
      var host = card.querySelector('.tk-watch-host') || card.querySelector('.deal-body');
      if (!host || host.querySelector('.tk-watch')) continue;
      var on = state.watches.indexOf(asin) !== -1;
      var b = el('button', 'tk-watch' + (on ? ' is-on' : ''),
        ICO_BELL + '<span>' + (on ? 'متابع' : 'تابع') + '</span>');
      b.type = 'button';
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.addEventListener('click', function (a, node) {
        return function () {
          node.disabled = true;
          toggleWatch(a, node).then(function () { node.disabled = false; });
        };
      }(asin, b));
      host.appendChild(b);
    }
  }


  // ---------- أول زيارة: مودال التفعيل ----------
  var MODAL_KEY = 'tk_push_modal_v1';
  var MODAL_DAYS = 7;

  function modalSeen() {
    try { return +(localStorage.getItem(MODAL_KEY) || 0); } catch (e) { return 0; }
  }
  function markModal() {
    try { localStorage.setItem(MODAL_KEY, String(Date.now())); } catch (e) {}
  }

  function hideModal() {
    var m = document.getElementById('tk-modal');
    if (m && m.parentNode) m.parentNode.removeChild(m);
    document.documentElement.classList.remove('tk-modal-open');
  }

  function maybeModal() {
    if (!state.supported && !state.iosGuide) return;
    if (state.sub || state.all) return;
    if (state.permission !== 'default') return;
    if (document.getElementById('tk-modal')) return;
    if (Date.now() - modalSeen() < MODAL_DAYS * 86400000) return;

    var wrap = el('div', 'tk-modal');
    wrap.id = 'tk-modal';
    wrap.setAttribute('role', 'dialog');
    wrap.setAttribute('aria-modal', 'true');
    wrap.setAttribute('aria-labelledby', 'tk-modal-title');
    wrap.innerHTML =
      '<div class="tk-modal-backdrop" data-tk-close></div>' +
      '<div class="tk-modal-card">' +
        '<button type="button" class="tk-modal-x" aria-label="إغلاق">×</button>' +
        '<div class="tk-modal-icon">' + ICO_BELL + '</div>' +
        '<h2 id="tk-modal-title">عايز تعرف أول ما ينزل عرض؟</h2>' +
        '<p>فعّل الإشعارات وهنبعتلك أول ما نرصد عرض جديد على أمازون مصر. من غير تسجيل ومن غير إيميل، وتقدر تقفلها في أي وقت.</p>' +
        (state.iosGuide
          ? '<p class="tk-modal-ios">على الآيفون الإشعارات بتشتغل من الأيقونة على الشاشة الرئيسية، مش من سفاري. دقيقة واحدة وخلاص.</p>'
          : '') +
        '<button type="button" class="tk-modal-on">' + (state.iosGuide ? 'إزاي أضيفه للشاشة الرئيسية؟' : 'فعّل الإشعارات') + '</button>' +
      '</div>';

    var slotEl = document.getElementById('tk-notify-slot');
    if (slotEl) slotEl.classList.add('tk-slot-hidden');   // البانر يختفي ورا المودال من غير ما الصفحة تنط لفوق
    document.body.appendChild(wrap);
    document.documentElement.classList.add('tk-modal-open');

    function close() { markModal(); hideModal(); render(); }

    wrap.querySelector('.tk-modal-on').addEventListener('click', function () {
      markModal();
      hideModal();
      if (state.iosGuide) { showIOSSheet(); return; }
      enable().catch(function () {});
    });
    wrap.querySelector('.tk-modal-x').addEventListener('click', close);
    wrap.querySelector('[data-tk-close]').addEventListener('click', close);
    document.addEventListener('keydown', function onEsc(e) {
      if (e.key === 'Escape') { document.removeEventListener('keydown', onEsc); close(); }
    });
    wrap.setAttribute('tabindex', '-1');
    wrap.style.outline = 'none';
    if (wrap.focus) wrap.focus({ preventScroll: true });
  }

  function iosSheet() {
    var s = document.getElementById('tk-ios-sheet');
    if (s) return s;
    s = el('div', 'tk-sheet');
    s.id = 'tk-ios-sheet';
    s.innerHTML = '' +
      '<div class="tk-sheet-card" role="dialog" aria-modal="true" aria-labelledby="tk-ios-title" tabindex="-1">' +
      '<button class="tk-x tk-sheet-x" type="button" aria-label="إغلاق">×</button>' +
      '<div class="tk-sheet-icon">' +
        '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false">' +
        '<path fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" ' +
        'd="M12 3.2v11M8.6 6.6 12 3.2l3.4 3.4M5.2 12.2v6.6a1.6 1.6 0 0 0 1.6 1.6h10.4a1.6 1.6 0 0 0 1.6-1.6v-6.6"/></svg>' +
      '</div>' +
      '<h2 id="tk-ios-title">ضيف «تخفيضاتي» للشاشة الرئيسية</h2>' +
      '<p>الإشعارات على الآيفون بتشتغل من الأيقونة على الشاشة الرئيسية، مش من سفاري. دقيقة واحدة وخلاص.</p>' +
      '<ol>' +
      '<li>دوس زر <b>المشاركة</b> تحت في سفاري (المربع اللي فيه سهم لفوق).</li>' +
      '<li>اختار <b>«إضافة إلى الشاشة الرئيسية»</b> من القائمة، وبعدين <b>«إضافة»</b>.</li>' +
      '<li>اقفل سفاري وافتح <b>«تخفيضاتي»</b> من الأيقونة الجديدة.</li>' +
      '<li>دوس <b>«فعّل الإشعارات»</b> واسمح بالإشعارات.</li>' +
      '</ol>' +
      '<p class="tk-sheet-note">محتاج iOS 16.4 أو أحدث. ولو الزرار مش باين، هتلاقي «إضافة إلى الشاشة الرئيسية» جوه قائمة المشاركة نفسها.</p>' +
      '<button class="btn btn-primary tk-sheet-ok" type="button">تمام</button>' +
      '</div>';
    document.body.appendChild(s);
    s.querySelector('.tk-sheet-x').addEventListener('click', hideIOSSheet);
    s.querySelector('.tk-sheet-ok').addEventListener('click', hideIOSSheet);
    s.addEventListener('click', function (e) { if (e.target === s) hideIOSSheet(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && s.classList.contains('is-open')) hideIOSSheet();
    });
    return s;
  }
  function showIOSSheet() {
    var s = iosSheet();
    s.classList.add('is-open');
    document.documentElement.classList.add('tk-modal-open');
    var card = s.querySelector('.tk-sheet-card');
    if (card && card.focus) card.focus({ preventScroll: true });
  }
  function hideIOSSheet() {
    var s = document.getElementById('tk-ios-sheet');
    if (!s) return;
    s.classList.remove('is-open');
    document.documentElement.classList.remove('tk-modal-open');
  }

  function highlight() {
    var m = /[?&]p=([A-Z0-9]{10})/.exec(location.search);
    if (!m) return;
    var card = document.querySelector('[data-asin="' + m[1] + '"]');
    if (!card) {
      var hits = document.querySelectorAll('a[href*="' + m[1] + '"]');
      for (var hi = 0; hi < hits.length; hi++) {
        var up = hits[hi];
        while (up && up !== document.body && !(up.classList && up.classList.contains('deal'))) up = up.parentNode;
        if (up && up !== document.body) { card = up; break; }
      }
    }
    if (card) {
      card.classList.add('tk-hit');
      setTimeout(function () { card.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 400);
    }
  }

  function render() {
    banner();
    watchButtons();
  }

  // نسأل الووركر يفحص الفيد: مرة كل 10 دقايق لكل متصفح، عشان العروض الجديدة توصل
  // من زيارات عادية حتى لو الكرون مش شغال.
  function nudgePoll() {
    try {
      var k = 'tk_poll_ts';
      var last = parseInt(localStorage.getItem(k) || '0', 10);
      if (Date.now() - last < 600000) return;
      localStorage.setItem(k, String(Date.now()));
      fetch(API + '/run', { method: 'POST' }).catch(function () {});
    } catch (e) {}
  }

  function init() {
    load();
    nudgePoll();
    state.supported = supported();
    state.iosGuide = isIOS() && !isStandalone();
    state.iosOld = isIOS() && isStandalone() && !state.supported;
    if (!state.supported) {
      if (state.iosGuide || state.iosOld) { render(); setTimeout(maybeModal, 1200); }
      return;
    }
    state.permission = (typeof Notification !== 'undefined' && Notification.permission) || 'default';
    navigator.serviceWorker.getRegistration('/').then(function (reg) {
      return reg ? reg.pushManager.getSubscription() : null;
    }).then(function (sub) {
      state.sub = sub || null;
      render();
      highlight();
      setTimeout(maybeModal, 1200);
    }).catch(function () { render(); setTimeout(maybeModal, 1200); });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
  document.addEventListener('tk:refresh', render);
})();
