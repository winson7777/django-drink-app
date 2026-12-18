
from django.shortcuts import render
from django.shortcuts import render
from django.http import HttpResponse
from django.conf import settings


def service_worker(request):

    sw_path = (
        settings.BASE_DIR
        / "drinkapp"
        / "static"
        / "drinkapp"
        / "sw.js"
    )

    with open(sw_path, "r", encoding="utf-8") as file:
        javascript = file.read()

    return HttpResponse(
        javascript,
        content_type="application/javascript"
    )

def index(request):

    drinks = [
        {
            "name": "珍珠奶茶",
            "price": 65,
            "image": "bubble_tea.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "黑糖珍珠鮮奶",
            "price": 75,
            "image": "brown_sugar.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "四季春茶",
            "price": 35,
            "image": "green_tea.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "檸檬綠茶",
            "price": 50,
            "image": "lemon_tea.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "芒果冰沙",
            "price": 80,
            "image": "mango_smoothie.jpg",
            "sweet_enabled": False,
            "ice_enabled": False
        },
        {
            "name": "草莓奶昔",
            "price": 85,
            "image": "strawberry_milkshake.jpg",
            "sweet_enabled": False,
            "ice_enabled": False
        },
        {
            "name": "抹茶拿鐵",
            "price": 70,
            "image": "matcha_latte.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "冰美式",
            "price": 55,
            "image": "americano.jpg",
            "sweet_enabled": False,
            "ice_enabled": True
        },
        {
            "name": "焦糖拿鐵",
            "price": 75,
            "image": "caramel_latte.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        },
        {
            "name": "蜂蜜柚子茶",
            "price": 60,
            "image": "honey_grapefruit.jpg",
            "sweet_enabled": True,
            "ice_enabled": True
        }
    ]

    context = {
        "drinks": drinks
    }

    return render(request, "drinkapp/index.html", context)
