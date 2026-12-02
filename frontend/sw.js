// REC Canteen Connect Service Worker
const CACHE_NAME = 'rec-canteen-v1';
const STATIC_ASSETS = [
  '/',
  '/css/rec-theme.css',
  '/css/student.css',
  '/css/animations.css',
  '/js/api.js',
  '/js/auth.js',
  '/js/cart.js',
  '/js/student.js',
  '/images/logo.svg',
  '/images/logo-badge.svg',
  '/images/mascot-aadhi.svg'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(STATIC_ASSETS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (e) => {
  // Always go to network for dynamic API calls
  if (e.request.url.includes('/api/')) {
    return;
  }
  e.respondWith(
    caches.match(e.request).then((res) => res || fetch(e.request))
  );
});
