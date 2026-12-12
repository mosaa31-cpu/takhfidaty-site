/* صفحة المنتج اللي بيتابعه البوت.
   البيانات بتوصل في جزء الـ# من اللينك (ما بعد #) — المتصفح مش بيبعته للسيرفر،
   فالسيرفر (والـCDN واللوجات) ما بيعرفوش الـASIN ولا إذا كان حد بيتابعه.
   مفيش أي طلب لأمازون من هنا، ومفيش أسعار. */
(function () {
  'use strict';
  var TAG = 'takhfidaty-21';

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

  // مفيش أي طلب لأي دومين تاني: بنسأل موقعنا نفسه إذا كانت صفحة المنتج موجودة.
  fetch('/p/' + asin, { method: 'HEAD' })
    .then(function (r) {
      if (!detailEl) return;
      detailEl.hidden = false;
      if (r.ok) {
        var a = document.createElement('a');
        a.href = '/p/' + asin;
        a.textContent = 'المنتج ده موجود في العروض اللي رصدناها — شوف صفحته على تخفيضاتي';
        detailEl.appendChild(a);
      } else {
        detailEl.textContent = 'المنتج ده مش من العروض اللي رصدناها، عشان كده مالوش صفحة تفاصيل عندنا. البوت بيتابع سعره وبيقوله لك أول ما يتغير.';
      }
    })
    .catch(function () {
      if (detailEl) {
        detailEl.hidden = false;
        detailEl.textContent = 'المنتج ده مش من العروض اللي رصدناها، عشان كده مالوش صفحة تفاصيل عندنا.';
      }
    });
})();
