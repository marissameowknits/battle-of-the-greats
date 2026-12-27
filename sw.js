/* keeps loaded files so the game opens fast and works without a connection.
   Files carry a release number (?v=), so a saved file is always the right one. The page itself is asked for fresh first. */
const C='botg-paper-files';
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.pathname.endsWith('.mp4'))return;
 const own=u.origin===location.origin,v=u.searchParams.get('v'),lib=u.host==='cdn.jsdelivr.net'||u.host==='fonts.googleapis.com'||u.host==='fonts.gstatic.com';
 if(own&&v||lib)e.respondWith(caches.open(C).then(async c=>{const hit=await c.match(e.request);if(hit)return hit;const r=await fetch(e.request);if(r.ok){c.put(e.request,r.clone());
   if(own)for(const k of await c.keys()){const q=new URL(k.url);if(q.pathname===u.pathname&&q.searchParams.get('v')!==v)c.delete(k)}}return r}));
 else if(own&&(e.request.mode==='navigate'||!v))e.respondWith(fetch(e.request).then(r=>{if(r.ok){const k=r.clone();caches.open(C).then(c=>c.put(u.origin+u.pathname,k))}return r}).catch(()=>caches.match(u.origin+u.pathname)))});
