/* AURION EPMS Companion – Service Worker v1.4
   Caching strategies:
   - Cache-first for app shell (HTML/CSS/JS/icons)
   - Network-first for version.json / content packs (so updates are seen quickly)
   - Offline fallback → cached index.html
*/
const CACHE_NAME = "aurion-epms-v1.4.0";
const SHELL = ["./", "./index.html", "./manifest.json", "./app.js", "./styles.css", "./sw.js"];
const ENGINE_ASSETS = [
  "./engines/feedback.js",
  "./engines/goals.js",
  "./engines/succession.js"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll([...SHELL, ...ENGINE_ASSETS]))
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);

  // Network-first for remote manifests / content packs
  if (url.pathname.endsWith("version.json") || url.pathname.includes("/epms/")) {
    event.respondWith(
      fetch(event.request)
        .then((resp) => {
          const clone = resp.clone();
          caches.open(CACHE_NAME).then((c) => c.put(event.request, clone));
          return resp;
        })
        .catch(() => caches.match(event.request))
    );
    return;
  }

  // Cache-first for everything else (shell + engines)
  event.respondWith(
    caches.match(event.request).then((cached) => {
      if (cached) return cached;
      return fetch(event.request)
        .then((resp) => {
          if (resp && resp.status === 200 && event.request.method === "GET") {
            const clone = resp.clone();
            caches.open(CACHE_NAME).then((c) => c.put(event.request, clone));
          }
          return resp;
        })
        .catch(() => caches.match("./index.html"));
    })
  );
});
