
from django.contrib import admin
from django.db.models import Count
from django.utils import timezone

from .models import Drink, Order, OrderItem, DailyOrderCounter


# ==============================
# 自訂訂單日期篩選器
# ==============================

class OrderDateScopeFilter(admin.SimpleListFilter):

    title = "訂單日期"
    parameter_name = "order_date_scope"

    def lookups(self, request, model_admin):
        return (
            ("today", "Today（今天）"),
            ("all", "Any date（全部日期）"),
        )

    def queryset(self, request, queryset):

        if self.value() == "today":
            return queryset.filter(
                order_date=timezone.localdate()
            )

        if self.value() == "all":
            return queryset

        return queryset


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
            return obj.order.pickup_code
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
        "order_date",
        "created_at",
        "total_price_display",
        "status",
    )

    list_filter = (
        OrderDateScopeFilter,
        "status",
    )

    date_hierarchy = "order_date"

    search_fields = (
        "order_number",
        "daily_number",
        "id",
    )

    list_editable = (
        "status",
    )

    inlines = [OrderItemInline]

    ordering = ("-order_date", "-daily_number")

    fields = (
        "pickup_code",
        "order_date",
        "created_at",
        "status",
        "total_price_display",
    )

    readonly_fields = (
        "pickup_code",
        "order_date",
        "created_at",
        "total_price_display",
    )

    change_list_template = "admin/drinkapp/order/change_list.html"

    # ==============================
    # 判斷目前日期篩選條件
    # ==============================

    def get_date_scope(self, request):

        date_scope = request.GET.get("order_date_scope")

        if date_scope in ("today", "all"):
            return date_scope

        date_filters = (
            "order_date__year",
            "order_date__month",
            "order_date__day",
            "order_date__exact",
        )

        if any(key in request.GET for key in date_filters):
            return "history"

        # 第一次進入頁面，預設今天
        return "today"

    # ==============================
    # 訂單列表資料篩選
    # ==============================

    def get_queryset(self, request):

        queryset = super().get_queryset(request)

        date_scope = self.get_date_scope(request)

        if date_scope == "today":
            queryset = queryset.filter(
                order_date=timezone.localdate()
            )

        elif date_scope == "all":
            pass

        elif date_scope == "history":
            pass

        return queryset

    # ==============================
    # 訂單列表統計卡片
    # ==============================

    def changelist_view(self, request, extra_context=None):

        response = super().changelist_view(
            request,
            extra_context=extra_context
        )

        if hasattr(response, "context_data"):

            today = timezone.localdate()

            date_scope = self.get_date_scope(request)

            if date_scope == "today":

                selected_orders = Order.objects.filter(
                    order_date=today
                )

            elif date_scope == "all":

                selected_orders = Order.objects.all()

            else:

                selected_orders = Order.objects.all()

                year = request.GET.get("order_date__year")
                month = request.GET.get("order_date__month")
                day = request.GET.get("order_date__day")
                exact_date = request.GET.get("order_date__exact")

                if exact_date:
                    selected_orders = selected_orders.filter(
                        order_date=exact_date
                    )

                else:
                    if year:
                        selected_orders = selected_orders.filter(
                            order_date__year=year
                        )

                    if month:
                        selected_orders = selected_orders.filter(
                            order_date__month=month
                        )

                    if day:
                        selected_orders = selected_orders.filter(
                            order_date__day=day
                        )

            # 計算各狀態數量
            status_counts = {
                status: 0
                for status, label in Order.Status.choices
            }

            results = (
                selected_orders
                .values("status")
                .annotate(total=Count("id"))
            )

            for item in results:
                status_counts[item["status"]] = item["total"]

            response.context_data["status_counts"] = status_counts

            response.context_data["total_orders"] = (
                selected_orders.count()
            )

            response.context_data["date_scope"] = date_scope

            response.context_data["default_year"] = today.year
            response.context_data["default_month"] = today.month
            response.context_data["default_day"] = today.day

        return response

    # ==============================
    # 取餐編號
    # ==============================

    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        return obj.pickup_code

    # ==============================
    # 訂單總價
    # ==============================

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
        "order_date",
        "drink_name",
        "unit_price",
        "sweetness",
        "ice",
        "quantity",
        "subtotal",
    )

    list_filter = (
        "order__order_date",
        "sweetness",
        "ice",
    )

    search_fields = (
        "drink_name",
        "order__daily_number",
        "order__order_number",
    )

    readonly_fields = (
        "subtotal",
    )

    @admin.display(description="取餐編號")
    def pickup_code(self, obj):
        return obj.order.pickup_code

    @admin.display(description="訂單日期")
    def order_date(self, obj):
        return obj.order.order_date


# ==============================
# 每日流水號管理
# ==============================

@admin.register(DailyOrderCounter)
class DailyOrderCounterAdmin(admin.ModelAdmin):

    list_display = (
        "order_date",
        "last_number",
    )

    ordering = ("-order_date",)

    readonly_fields = (
        "order_date",
        "last_number",
    )
