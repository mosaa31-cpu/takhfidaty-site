/* صفحة المنتج اللي بيتابعه البوت.
   البيانات بتوصل في جزء الـ# من اللينك (ما بعد #) — المتصفح مش بيبعته للسيرفر،
   فالسيرفر (والـCDN واللوجات) ما بيعرفوش الـASIN ولا إذا كان حد بيتابعه.
   مفيش أي طلب لأمازون من هنا، ومفيش أسعار. */
(function () {
  'use strict';
  var TAG = 'takhfidaty-21';
  var FEED = 'https://takhfidaty-deals-api.mosaa31.workers.dev/deals.json';

  var titleEl = document.getElementById('w-title');
  var amzEl = document.getElementById('w-amz');
  var detailEl = document.getElementById('w-detail');
  var emptyEl = document.getElementById('w-empty');
  if (!titleEl) return;

  var p;
  try { p = new URLSearchParams(location.hash.replace(/^#/, '')); } catch (e) { p = null; }
  var asin = p ? String(p.get('asin') || '').trim().toUpperCase() : '';
  var name = p ? String(p.get('t') || '').trim() : '';

  if (!/^[A-Z0-9]{10}$/.test(asin)) {
    if (emptyEl) emptyEl.hidden = false;
    return;
  }

  if (name) {
    titleEl.textContent = name;
    document.title = name + ' — تخفيضاتي';
  }

  if (amzEl) {
    amzEl.href = 'https://www.amazon.eg/dp/' + asin + '?tag=' + TAG;
    amzEl.hidden = false;
  }

  // لو المنتج موجود في العروض المرصودة (فيد عام لكل الزوار)، نوديه لصفحته عندنا.
  fetch(FEED, { cache: 'no-store' })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (data) {
      var deals = (data && data.deals) || [];
      for (var i = 0; i < deals.length; i++) {
        if (String(deals[i].asin || '').toUpperCase() === asin) {
          if (detailEl) {
            detailEl.hidden = false;
            var a = document.createElement('a');
            a.href = '/p/' + asin;
            a.textContent = 'المنتج ده موجود في العروض اللي رصدناها — شوف صفحته على تخفيضاتي';
            detailEl.appendChild(a);
          }
          return;
        }
      }
      if (detailEl) {
        detailEl.hidden = false;
        detailEl.textContent = 'المنتج ده مش من العروض اللي رصدناها، عشان كده مالوش صفحة تفاصيل عندنا. البوت بيتابع سعره وبيقوله لك أول ما يتغير.';
      }
    })
    .catch(function () {});
})();
