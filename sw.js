/* Ridewind : service worker (réception des partages vers l'application) */
const CACHE = 'ridewind-share';
const POI_CACHE = 'ridewind-poi';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (event) => {
  const req = event.request, url = new URL(req.url);
  // Base de points d'intérêt : tuiles en cache d'abord (mises à jour en arrière-plan), meta.json réseau d'abord
  if (req.method === 'GET' && url.pathname.indexOf('/data/poi/') !== -1) {
    event.respondWith((async () => {
      const cache = await caches.open(POI_CACHE);
      const hit = await cache.match(req, { ignoreSearch: true });
      const net = () => fetch(req).then((r) => { if (r && r.ok) cache.put(req, r.clone()); return r; });
      if (url.pathname.endsWith('meta.json')) {
        try { return await net(); } catch (e) { if (hit) return hit; throw e; }
      }
      if (hit) { net().catch(() => {}); return hit; }
      return net();
    })());
    return;
  }
  if (req.method === 'POST' && url.pathname.endsWith('/share-target')) {
    event.respondWith((async () => {
      try {
        const form = await req.formData();
        const cache = await caches.open(CACHE);
        const file = form.get('gpx');
        const meta = { title: form.get('title') || '', text: form.get('text') || '', url: form.get('url') || '', name: '' };
        await cache.delete('shared-file');
        if (file && file.size) { meta.name = file.name || 'trace.gpx'; await cache.put('shared-file', new Response(file)); }
        await cache.put('shared-meta', new Response(JSON.stringify(meta)));
      } catch (e) { /* ignoré : la page affichera « rien à importer » */ }
      return Response.redirect(new URL('./?shared=1', self.registration.scope).href, 303);
    })());
  }
});
