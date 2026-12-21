
import json

from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.views.decorators.http import require_POST
from django.db import transaction

from .models import Drink, Order, OrderItem
from django.views.decorators.csrf import ensure_csrf_cookie

# 首頁：從資料庫取得飲料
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


# Service Worker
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

    return response


# 建立訂單 API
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

            # 建立訂單
            order = Order.objects.create()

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
            "order_number": f"D{order.id:04d}"
        })

    except (ValueError, TypeError, json.JSONDecodeError) as error:

        return JsonResponse({
            "success": False,
            "message": str(error)
        }, status=400)
