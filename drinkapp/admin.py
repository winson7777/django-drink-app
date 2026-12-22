
from django.contrib import admin
from .models import Drink, Order, OrderItem
from django.urls import reverse
from django.utils.html import format_html
from django.db.models import Count

# ==============================
# 飲料管理
# ==============================

@admin.register(Drink)
class DrinkAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "price",
        "sweet_enabled",
        "ice_enabled",
        "is_available",
    )

    list_filter = ("is_available",)
    search_fields = ("name",)


# ==============================
# 訂單明細（顯示在訂單詳細頁）
# ==============================

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    can_delete = False

    fields = (
        "pickup_code",
        "drink_name",
        "unit_price",
        "sweetness",
        "ice",
        "quantity",
        "subtotal",
    )

    readonly_fields = (
        "pickup_code",
        "drink_name",
        "unit_price",
        "sweetness",
        "ice",
        "quantity",
        "subtotal",
    )

    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        if obj and obj.order_id:
            return f"D{obj.order_id:04d}"
        return "-"


# ==============================
# 訂單管理
# ==============================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    class Media:
        js = ("/static/drinkapp/js/admin_auto_refresh_v2.js",)

    list_display = (
        "pickup_code",
        "created_at",
        "total_price_display",
        "status",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "order_number",
        "id",
    )

    list_editable = (
        "status",
    )

    inlines = [OrderItemInline]

    ordering = ("-created_at",)

    # 訂單詳細頁欄位排列
    fields = (
        "pickup_code",
        "created_at",
        "status",
        "total_price_display",
    )

    readonly_fields = (
        "pickup_code",
        "created_at",
        "total_price_display",
    )
    # 自訂訂單列表模板
    change_list_template = "admin/drinkapp/order/change_list.html"

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(
            request,
            extra_context=extra_context
        )

        if hasattr(response, "context_data"):
            status_counts = {
                status: 0
                for status, label in Order.Status.choices
            }

            results = (
                Order.objects
                .values("status")
                .annotate(total=Count("id"))
            )

            for item in results:
                status_counts[item["status"]] = item["total"]

            response.context_data["status_counts"] = status_counts
            response.context_data["total_orders"] = Order.objects.count()

        return response
    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        return f"D{obj.id:04d}"

    @admin.display(description="訂單總價")
    def total_price_display(self, obj):
        return f"${obj.total_price}"

# ==============================
# 訂單明細獨立管理
# ==============================

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "pickup_code",
        "drink_name",
        "unit_price",
        "sweetness",
        "ice",
        "quantity",
        "subtotal",
    )

    list_filter = (
        "sweetness",
        "ice",
    )

    search_fields = (
        "drink_name",
        "order__id",
    )

    readonly_fields = (
        "subtotal",
    )

    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        return f"D{obj.order.id:04d}"
