
"use strict";

// 商家版 Service Worker

self.addEventListener("install", event => {
    event.waitUntil(
        self.skipWaiting()
    );
});

self.addEventListener("activate", event => {
    event.waitUntil(
        self.clients.claim()
    );
});

// 不攔截 fetch。
// Admin 所有請求直接由瀏覽器向 Django 伺服器取得。
