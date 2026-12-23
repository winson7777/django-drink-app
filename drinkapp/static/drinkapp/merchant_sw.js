
"use strict";

const CACHE_NAME = "drink-merchant-v1";

// 安裝
self.addEventListener("install", (event) => {
    self.skipWaiting();
});

// 啟用
self.addEventListener("activate", (event) => {
    event.waitUntil(
        (async () => {
            // 清除舊的商家版快取
            const cacheNames = await caches.keys();

            await Promise.all(
                cacheNames
                    .filter((name) => name.startsWith("drink-merchant-") && name !== CACHE_NAME)
                    .map((name) => caches.delete(name))
            );

            await self.clients.claim();
        })()
    );
});

// Admin 頁面一律向伺服器取得最新內容
self.addEventListener("fetch", (event) => {
    const request = event.request;

    if (request.method !== "GET") {
        return;
    }

    const url = new URL(request.url);

    if (url.origin !== self.location.origin) {
        return;
    }

    event.respondWith(fetch(request));
});
