/* takhfidaty — hold the notification banner's space from the first paint.
   Loaded synchronously right after the banner slot, so it runs before layout paints
   and the banner appearing later doesn't shift the page (CLS). */
(function () {
  'use strict';
  try {
    if (!('Notification' in window) || !('serviceWorker' in navigator) || !('PushManager' in window)) return;
    var s = {};
    try { s = JSON.parse(localStorage.getItem('tk_push_v1') || '{}'); } catch (e) {}
    var hasList = (s.watches && s.watches.length) || s.all;
    if (s.dismissed && !hasList && Notification.permission !== 'granted') return;
    var el = document.getElementById('tk-notify-slot');
    if (el) el.className = 'is-reserved';
  } catch (e) {}
})();
