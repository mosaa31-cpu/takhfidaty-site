/* takhfidaty service worker — push only, no caching */
self.addEventListener('install', function (e) { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });

self.addEventListener('push', function (event) {
  var data = {};
  try { data = event.data ? event.data.json() : {}; } catch (err) { data = {}; }
  var title = data.title || 'تخفيضاتي';
  var opts = {
    body: data.body || '',
    icon: data.icon || '/assets/img/icon-192.png',
    badge: '/assets/img/badge-72.png',
    dir: 'rtl',
    lang: 'ar',
    tag: data.tag || undefined,
    renotify: false,
    data: { url: data.url || '/deals' }
  };
  event.waitUntil(self.registration.showNotification(title, opts));
});

self.addEventListener('notificationclick', function (event) {
  event.notification.close();
  var url = (event.notification.data && event.notification.data.url) || '/deals';
  event.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
      for (var i = 0; i < list.length; i++) {
        var c = list[i];
        if (c.url.indexOf(self.location.origin) === 0) {
          if (c.navigate) { c.navigate(url); }
          return c.focus();
        }
      }
      return self.clients.openWindow(url);
    })
  );
});
