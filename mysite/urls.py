
from django.contrib import admin
from django.urls import path
from drinkapp import views


urlpatterns = [
    # 商家版 Service Worker
    # 必須放在 admin.site.urls 前面
    path(
        "admin/sw.js",
        views.merchant_service_worker,
        name="merchant_service_worker",
    ),

    # Django Admin
    path("admin/", admin.site.urls),

    # 客戶版首頁
    path("", views.index, name="index"),

    # 客戶版 Service Worker
    path("sw.js", views.service_worker, name="service_worker"),

    # 建立訂單 API
    path("create-order/", views.create_order, name="create_order"),
]
