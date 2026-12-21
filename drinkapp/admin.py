
from django.contrib import admin
from .models import Drink, Order, OrderItem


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


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("drink_name", "unit_price", "subtotal")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "pickup_code",
        "created_at",
        "status",
    )

    list_filter = ("status", "created_at")

    search_fields = ("order_number",)

    inlines = [OrderItemInline]

    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        return f"D{obj.id:04d}"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "order",
        "drink_name",
        "unit_price",
        "sweetness",
        "ice",
        "quantity",
    )
