// Serves the decrypted recap from Cache Storage. Nothing here is secret:
// the files only exist in the cache after someone unlocks payload.bin with the password.
const CACHE = 'recap-app';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const url = new URL(e.request.url);
  const app = new URL('app/', self.registration.scope).pathname;
  if (url.origin !== location.origin || !url.pathname.startsWith(app)) return;
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const path = url.pathname.endsWith('/') ? url.pathname + 'index.html' : url.pathname;
    const hit = await c.match(path);
    if (hit) return hit;
    // Not unlocked in this browser (or the cache was cleared): back to the password page.
    if (e.request.mode === 'navigate') return Response.redirect(new URL('./', self.registration.scope), 302);
    return new Response('', { status: 404 });
  })());
});
