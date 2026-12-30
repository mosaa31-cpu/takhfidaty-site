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


  // أحداث GA4 عشان نسبة الموافقة تبقى مقيسة مش متوقعة: كام واحد شاف البانر،
  // كام واحد دوس «فعّل»، وكام واحد المتصفح وافق/رفض.
  function track(name, params) {
    try { if (typeof gtag === 'function') gtag('event', name, params || {}); } catch (e) {}
  }

  // البانر مبيظهرش فورًا: بنستنى إشارة إن الزائر بيتفاعل (سكرول 25% أو 25 ثانية)،
  // عشان طلب الإذن ما يبقاش أول حاجة تقابله.
  var shownTracked = false;
  function engaged() {
    if (state.shown) return;
    state.shown = true;
    render();
  }
  function watchEngagement() {
    if (state.shown) return;
    var done = false;
    function fire() {
      if (done) return;
      done = true;
      window.removeEventListener('scroll', onScroll);
      engaged();
    }
    function onScroll() {
      var h = document.documentElement;
      var seen = (window.scrollY || h.scrollTop || 0) + window.innerHeight;
      if (h.scrollHeight && seen / h.scrollHeight >= 0.25) fire();
    }
    window.addEventListener('scroll', onScroll, { passive: true });
    setTimeout(fire, 25000);
    onScroll();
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
    track('notify_prompt_shown', {});
    return Notification.requestPermission().then(function (perm) {
      state.permission = perm;
      track('notify_result', { permission: perm });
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
      off.addEventListener('click', function () { track('notify_off', {}); disable(); });
      actions.appendChild(off);
    }
    if (!state.sub) {
      var x = el('button', 'tk-x', '×');
      x.type = 'button';
      x.setAttribute('aria-label', 'إخفاء');
      x.addEventListener('click', function () { state.dismissed = true; save(); track('notify_dismiss', {}); render(); });
      actions.appendChild(x);
    }


    box.appendChild(icon);
    box.appendChild(copy);
    box.appendChild(actions);
    // لما يكون فيه حاجة نسألها (مش مفعّل ولا مقفول)، البانر يستنى التفاعل.
    if (!state.sub && state.permission !== 'granted' && state.permission !== 'denied' && !state.shown) {
      watchEngagement();
      return;
    }
    slot.classList.remove('tk-slot-hidden');
    slot.appendChild(box);
    if (!shownTracked && !state.sub && state.permission !== 'granted') {
      shownTracked = true;
      track('notify_banner_shown', { permission: state.permission || 'default' });
    }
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
    return s;
  }
  function showIOSSheet() {
    var s = iosSheet();
    s.classList.add('is-open');
    document.documentElement.classList.add('tk-modal-open');
    var card = s.querySelector('.tk-sheet-card');
    if (card && window.tkModalFocus) window.tkModalFocus.open(s, card, hideIOSSheet);
    else if (card) card.focus({ preventScroll: true });
  }
  function hideIOSSheet() {
    var s = document.getElementById('tk-ios-sheet');
    if (!s) return;
    if (window.tkModalFocus) window.tkModalFocus.close(s);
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


  function init() {
    load();
    state.supported = supported();
    state.iosGuide = isIOS() && !isStandalone();
    state.iosOld = isIOS() && isStandalone() && !state.supported;
    if (!state.supported) {
      if (state.iosGuide || state.iosOld) { render();  }
      return;
    }
    state.permission = (typeof Notification !== 'undefined' && Notification.permission) || 'default';
    navigator.serviceWorker.getRegistration('/').then(function (reg) {
      return reg ? reg.pushManager.getSubscription() : null;
    }).then(function (sub) {
      state.sub = sub || null;
      render();
      highlight();
      
    }).catch(function () { render();  });
  }


  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
  document.addEventListener('tk:refresh', render);
})();
