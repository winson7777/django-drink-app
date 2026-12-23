
import json

from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db import transaction
from django.utils import timezone

from .models import Drink, Order, OrderItem, DailyOrderCounter


# ==============================
# 客戶版首頁
# ==============================

@ensure_csrf_cookie
def index(request):

    drinks = list(
        Drink.objects.filter(is_available=True).values(
            "id",
            "name",
            "price",
            "image",
            "sweet_enabled",
            "ice_enabled"
        )
    )

    # 價格轉成整數，避免顯示小數點
    for drink in drinks:
        drink["price"] = int(drink["price"])

    return render(
        request,
        "drinkapp/index.html",
        {"drinks": drinks}
    )


# ==============================
# 客戶版 Service Worker
# ==============================

def service_worker(request):

    sw_path = (
        settings.BASE_DIR
        / "drinkapp"
        / "static"
        / "drinkapp"
        / "sw.js"
    )

    with open(sw_path, "r", encoding="utf-8-sig") as file:
        javascript = file.read()

    response = HttpResponse(
        javascript,
        content_type="application/javascript; charset=utf-8"
    )

    response["Cache-Control"] = "no-cache"

    return response


# ==============================
# 商家版 Service Worker
# ==============================

def merchant_service_worker(request):

    sw_path = (
        settings.BASE_DIR
        / "drinkapp"
        / "static"
        / "drinkapp"
        / "merchant_sw.js"
    )

    with open(sw_path, "r", encoding="utf-8-sig") as file:
        javascript = file.read()

    response = HttpResponse(
        javascript,
        content_type="application/javascript; charset=utf-8"
    )

    response["Cache-Control"] = "no-cache"
    response["Service-Worker-Allowed"] = "/admin/"

    return response


# ==============================
# 建立訂單 API
# ==============================

@require_POST
def create_order(request):

    try:
        data = json.loads(request.body)

        items = data.get("items", [])

        # 檢查購物車是否為空
        if not isinstance(items, list) or not items:
            return JsonResponse({
                "success": False,
                "message": "購物車是空的"
            }, status=400)

        with transaction.atomic():

            # 取得台灣當地日期
            today = timezone.localdate()

            # 取得或建立當日流水號紀錄
            DailyOrderCounter.objects.get_or_create(
                order_date=today,
                defaults={"last_number": 0}
            )

            # 鎖定當日流水號紀錄
            counter = (
                DailyOrderCounter.objects
                .select_for_update()
                .get(order_date=today)
            )

            # 產生下一個流水號
            counter.last_number += 1
            counter.save(update_fields=["last_number"])

            daily_number = counter.last_number

            # 建立訂單
            order = Order.objects.create(
                order_date=today,
                daily_number=daily_number
            )

            for item in items:

                drink_id = item.get("drink_id")
                quantity = item.get("quantity")

                # 檢查數量
                try:
                    quantity = int(quantity)
                except (TypeError, ValueError):
                    raise ValueError("飲料數量格式錯誤")

                if not 1 <= quantity <= 99:
                    raise ValueError("飲料數量必須介於 1 到 99")

                # 從資料庫取得飲料
                try:
                    drink = Drink.objects.get(
                        id=drink_id,
                        is_available=True
                    )
                except Drink.DoesNotExist:
                    raise ValueError("飲料不存在或已下架")

                # 取得甜度及冰塊
                sweetness = str(item.get("sweet", ""))[:20]
                ice = str(item.get("ice", ""))[:20]

                # 建立訂單明細
                OrderItem.objects.create(
                    order=order,
                    drink=drink,
                    drink_name=drink.name,
                    unit_price=drink.price,
                    sweetness=sweetness,
                    ice=ice,
                    quantity=quantity
                )

        return JsonResponse({
            "success": True,
            "message": "訂單送出成功",
            "order_number": order.pickup_code,
            "order_date": str(order.order_date)
        })

    except (ValueError, TypeError, json.JSONDecodeError) as error:

        return JsonResponse({
            "success": False,
            "message": str(error)
        }, status=400)
