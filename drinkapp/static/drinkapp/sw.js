
"use strict";

const CACHE_NAME = "drink-app-v4";

const CACHE_FILES = [
    "/",
    "/static/drinkapp/manifest.webmanifest"
];

// 安裝
self.addEventListener("install", event => {
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(cache => cache.addAll(CACHE_FILES))
            .then(() => self.skipWaiting())
    );
});

// 啟用：只清理客戶版自己的快取
self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys()
            .then(cacheNames => {
                return Promise.all(
                    cacheNames
                        .filter(name =>
                            name.startsWith("drink-app-") &&
                            name !== CACHE_NAME
                        )
                        .map(name => caches.delete(name))
                );
            })
            .then(() => self.clients.claim())
    );
});

// 攔截請求
self.addEventListener("fetch", event => {
    const request = event.request;

    if (request.method !== "GET") {
        return;
    }

    event.respondWith((async () => {
        const requestUrl = new URL(request.url);

        // 不處理其他網域
        if (requestUrl.origin !== self.location.origin) {
            return fetch(request);
        }

        // 判斷是否為 Admin 頁面或由 Admin 發出的資源請求
        let isAdminRequest = requestUrl.pathname.startsWith("/admin/");

        if (!isAdminRequest && event.clientId) {
            const client = await self.clients.get(event.clientId);

            if (client) {
                const clientUrl = new URL(client.url);
                isAdminRequest =
                    clientUrl.pathname.startsWith("/admin/");
            }
        }

        // Admin 請求完全交給 Django，不使用客戶版快取
        if (isAdminRequest) {
            return fetch(request);
        }

        // 網頁請求：優先使用網路
        if (request.mode === "navigate") {
            try {
                const response = await fetch(request);

                if (response.ok) {
                    const cache = await caches.open(CACHE_NAME);
                    await cache.put(request, response.clone());
                }

                return response;

            } catch (error) {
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
            }
        }

        // 靜態資源：快取優先
        const cachedResponse = await caches.match(request);

        if (cachedResponse) {
            return cachedResponse;
        }

        try {
            const response = await fetch(request);

            if (response.ok) {
                const cache = await caches.open(CACHE_NAME);
                await cache.put(request, response.clone());
            }

            return response;

        } catch (error) {
            return new Response("", { status: 503 });
        }
    })());
});
