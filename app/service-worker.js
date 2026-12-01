const CACHE_NAME = 'henrricson-prototype-v28';
const APP_FILES = [
  './',
  './index.html',
  './styles.css',
  './auth.js?v=20261201-demo1',
  './app.js?v=20261201-hist4',
  './catalog-import.js?v=20261201-excel1',
  './users-admin.js?v=20260918-auth4',
  './xlsx-mini.js',
  './manifest.webmanifest',
  './icon.svg'
];

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_FILES)));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))))
  );
  self.clients.claim();
});

self.addEventListener('message', (event) => {
  if (event.data === 'skip-waiting') self.skipWaiting();
});

// Network-first para el propio codigo de la app (HTML/CSS/JS/manifest): asi los
// cambios de codigo se ven de inmediato cuando hay internet y solo se usa la
// cache como respaldo sin conexion. Otros recursos (CDN de Excel, iconos) usan
// cache-first para funcionar offline tras la primera descarga.
self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  const isApi = url.origin === self.location.origin && url.pathname.startsWith('/api/');
  if (isApi) {
    event.respondWith(fetch(event.request));
    return;
  }

  const isAppShell = url.origin === self.location.origin &&
    (/\.(html|js|css|webmanifest)$/.test(url.pathname) || url.pathname.endsWith('/'));

  if (isAppShell) {
    event.respondWith(
      fetch(event.request)
        .then((response) => {
          if (response && response.ok) {
            const copy = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
          }
          return response;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request).then((response) => {
        if (response && response.ok) {
          const copy = response.clone();
          caches.open(CACHE_NAME).then((cache) => cache.put(event.request, copy));
        }
        return response;
      }).catch(() => cached);
    })
  );
});
