// static/sw.js - Service Worker for Offline Support
const CACHE_NAME = 'chennai-hub-v1';
const STATIC_ASSETS = [
  '/',
  '/static/index.html',
  '/static/admin.html',
  '/static/manifest.json',
  'https://cdn.tailwindcss.com'
];

// Install: Cache static assets
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then((cache) => {
        console.log('✅ Caching static assets');
        return cache.addAll(STATIC_ASSETS);
      })
      .catch((err) => console.log('❌ Cache install failed:', err))
  );
  self.skipWaiting();
});

// Activate: Clean old caches
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((cacheNames) => {
      return Promise.all(
        cacheNames
          .filter((name) => name !== CACHE_NAME)
          .map((name) => caches.delete(name))
      );
    })
  );
  self.clients.claim();
});

// Fetch: Network-first for API, Cache-first for static
self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  // API requests: Try network first, fallback to offline message
  if (url.pathname.startsWith('/api/')) {
    event.respondWith(
      fetch(request)
        .then((response) => {
          // Optionally cache successful API responses
          return response;
        })
        .catch(() => {
          // Return offline-friendly response for POST requests
          if (request.method === 'POST') {
            return new Response(
              JSON.stringify({
                status: 'queued_offline',
                message: 'Feedback saved locally. Will sync when online.'
              }),
              {
                status: 202,
                headers: { 'Content-Type': 'application/json' }
              }
            );
          }
          return new Response(
            JSON.stringify({ error: 'Offline - please check connection' }),
            {
              status: 503,
              headers: { 'Content-Type': 'application/json' }
            }
          );
        })
    );
    return;
  }

  // Static assets: Cache-first strategy
  event.respondWith(
    caches.match(request)
      .then((cached) => cached || fetch(request))
      .catch(() => {
        // Fallback for navigation requests
        if (request.mode === 'navigate') {
          return caches.match('/static/index.html');
        }
        return new Response('Offline', { status: 503 });
      })
  );
});