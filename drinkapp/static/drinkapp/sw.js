//中文測試
const CACHE_NAME = "drink-app-v3";

const CACHE_FILES = [
    "/",
    "/static/drinkapp/manifest.webmanifest"
];

// 安裝 Service Worker
self.addEventListener("install", event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => cache.addAll(CACHE_FILES))
            .then(() => self.skipWaiting())
    );
});

// 啟用 Service Worker
self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys()
            .then(cacheNames => {
                return Promise.all(
                    cacheNames.map(cacheName => {
                        if (cacheName !== CACHE_NAME) {
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(() => self.clients.claim())
    );
});

// 攔截網路請求
self.addEventListener("fetch", event => {

    const request = event.request;

    // 只處理 GET 請求
    if (request.method !== "GET") {
        return;
    }

    // 網頁請求：優先使用網路，失敗時使用快取
    if (request.mode === "navigate") {

        event.respondWith(
            fetch(request)
                .then(response => {

                    if (response.ok) {
                        const responseClone = response.clone();

                        caches.open(CACHE_NAME)
                            .then(cache => {
                                cache.put(request, responseClone);
                            });
                    }

                    return response;
                })
                .catch(async () => {

                    const cachedResponse = await caches.match(request);

                    if (cachedResponse) {
                        return cachedResponse;
                    }

                    return new Response(
                        "目前沒有網路連線，請稍後再試。",
                        {
                            status: 503,
                            headers: {
                                "Content-Type": "text/plain; charset=utf-8"
                            }
                        }
                    );
                })
        );

        return;
    }

    // 靜態資源：優先使用快取，沒有才向網路請求
    event.respondWith(
        caches.match(request)
            .then(cachedResponse => {

                if (cachedResponse) {
                    return cachedResponse;
                }

                return fetch(request).then(response => {

                    if (response.ok) {
                        const responseClone = response.clone();

                        caches.open(CACHE_NAME)
                            .then(cache => {
                                cache.put(request, responseClone);
                            });
                    }

                    return response;
                });
            })
    );
});
