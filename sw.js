const CACHE='lar-diario-v16';
const CORE=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png','icons/apple-touch-icon.png','brand/selo-branco.png','brand/lar-nome-branco.png','versiculos.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET')return;
  const url=new URL(e.request.url);
  // Login do Google e a nuvem (Firebase) vão direto para a internet, sem passar pelo cache.
  const mine=url.origin===location.origin,fonts=/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if(!mine&&!fonts)return;
  // Áudio da narração vai direto para a internet (o player pede pedaços do arquivo).
  if(/\.mp3$/.test(url.pathname))return;
  if(e.request.mode==='navigate'){
    // Sempre pergunta ao site se há versão nova (sem usar a cópia guardada pelo navegador).
    e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{const cp=r.clone();caches.open(CACHE).then(c=>c.put('index.html',cp));return r}).catch(()=>caches.match('index.html')));
    return;
  }
  // O código do app e do login: usa a versão nova quando há internet, e a guardada quando não há.
  if(mine&&/\.js$/.test(url.pathname)){
    e.respondWith(fetch(e.request,{cache:'no-cache'}).then(r=>{if(r.ok){const cp=r.clone();caches.open(CACHE).then(c=>c.put(e.request,cp))}return r}).catch(()=>caches.match(e.request)));
    return;
  }
  e.respondWith(caches.match(e.request).then(hit=>hit||fetch(e.request).then(r=>{
    if(r.ok||r.type==='opaque'){const cp=r.clone();caches.open(CACHE).then(c=>c.put(e.request,cp))}
    return r;
  })));
});
