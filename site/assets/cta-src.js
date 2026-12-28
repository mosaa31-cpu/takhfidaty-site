/* يمرّر مصدر الزيارة (src) في مسار الكليك.
 * القناة/المنشور بيوصل بـ?src=tg أو ?src=fb. السكربت بيلزق نفس المصدر في:
 *   ١. لينكات صفحات المنتج الداخلية (/p/…) عشان الصفحة اللي بعدها تعرفه
 *   ٢. زر أمازون اللي بيروح على worker الـgo (اللي بيسجّل الكليك)
 */
(function () {
  try {
    var q = new URLSearchParams(location.search);
    var src = (q.get("src") || "").trim().toLowerCase();
    if (!src) {
      var r = document.referrer || "";
      if (/facebook\.com|fb\.me|fbclid/i.test(r)) src = "fb";
      else if (/t\.me|telegram/i.test(r)) src = "tg";
      else if (/google\./i.test(r)) src = "google";
      else if (/bing\.com/i.test(r)) src = "bing";
      else src = "site";
    }
    src = src.replace(/[^a-z0-9_-]/g, "").slice(0, 16) || "site";
    function tag(sel) {
      var links = document.querySelectorAll(sel);
      for (var i = 0; i < links.length; i++) {
        var a = links[i];
        var h = a.getAttribute("href") || "";
        if (!h || h.indexOf("src=") >= 0) continue;
        a.setAttribute("href", h + (h.indexOf("?") >= 0 ? "&" : "?") + "src=" + src);
      }
    }
    tag('a[href*="workers.dev/go/"]');
    tag('a[href^="/p/"]');
  } catch (e) {}
})();
