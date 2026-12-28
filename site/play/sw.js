// Always tries the server first and falls back to the saved copy when offline
const CACHE = 'letraingo-1';
const PAGE = 'index.html';
self.addEventListener('install', (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll([PAGE, 'manifest.json', 'icon.png', 'icon-round.png'].map((url) => new Request(url, { cache: 'reload' })))));
});
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  for (const name of await caches.keys()) if (name.startsWith('letraingo-') && name !== CACHE) await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener('fetch', (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== 'GET' || url.origin !== location.origin || url.searchParams.has('check')) return;
  const navigation = e.request.mode === 'navigate';
  const key = navigation ? PAGE : e.request;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      // The changing address keeps proxies between the server and the phone from returning an old page
      const fresh = await fetch(navigation ? PAGE + '?fresh=' + Date.now() : e.request.url, { cache: 'no-store', credentials: 'same-origin', signal: AbortSignal.timeout(6000) });
      if (navigation && fresh.redirected) return Response.redirect(fresh.url); // for example a login page
      if (fresh.ok) await cache.put(key, fresh.clone());
      else return (await cache.match(key)) || fresh;
      return fresh;
    } catch (err) {
      return (await cache.match(key)) || Response.error();
    }
  })());
});
