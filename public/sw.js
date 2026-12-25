const V='adam8-2';
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(['/','/stories.json','/icons/icon-192.png'])).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!=V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);if(e.request.method!='GET'||u.origin!=location.origin||u.pathname.startsWith('/voice/'))return;
  const save=r=>{if(r.ok){const c=r.clone();e.waitUntil(caches.open(V).then(x=>x.put(e.request,c)))}return r};
  if(/^\/(img|icons)\//.test(u.pathname))e.respondWith(caches.match(e.request).then(h=>h||fetch(e.request).then(save)));
  else e.respondWith(fetch(e.request).then(save).catch(()=>caches.match(e.request).then(h=>h||(e.request.mode=='navigate'?caches.match('/'):Response.error()))));
});
