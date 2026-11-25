const CACHE = "naalmani-2027-v1";
const PRECACHE = [
  "/",
  "/en/",
  "/manifest.webmanifest",
  "/favicon.svg",
  "/og.svg",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE).then((cache) => {
      return cache.addAll(PRECACHE);
    }),
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((keys) => {
      return Promise.all(
        keys
          .filter((key) => key !== CACHE)
          .map((key) => {
            return caches.delete(key);
          }),
      );
    }),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.method !== "GET") {
    return;
  }
  const url = new URL(event.request.url);
  if (url.origin !== self.location.origin) {
    return;
  }
  event.respondWith(
    fetch(event.request)
      .then((response) => {
        if (!response.ok) {
          return response;
        }
        const copy = response.clone();
        return caches.open(CACHE).then((cache) => {
          return cache.put(event.request, copy).then(() => response);
        });
      })
      .catch(() => {
        return caches.match(event.request).then((cached) => {
          return cached === undefined ? Response.error() : cached;
        });
      }),
  );
});
