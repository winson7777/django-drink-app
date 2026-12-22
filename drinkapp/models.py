
import uuid

from django.db import models


class Drink(models.Model):
    name = models.CharField(max_length=100, verbose_name="飲料名稱")
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="價格"
    )
    image = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="圖片檔名"
    )
    sweet_enabled = models.BooleanField(
        default=True,
        verbose_name="提供甜度選擇"
    )
    ice_enabled = models.BooleanField(
        default=True,
        verbose_name="提供冰塊選擇"
    )
    is_available = models.BooleanField(
        default=True,
        verbose_name="是否上架"
    )

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "飲料"
        verbose_name_plural = "飲料管理"


class Order(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "待處理"
        PREPARING = "preparing", "製作中"
        COMPLETED = "completed", "已完成"
        CANCELLED = "cancelled", "已取消"

    order_number = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="訂單編號"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="訂單時間"
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name="訂單狀態"
    )

    @property
    def total_price(self):
        return sum(
            (item.subtotal for item in self.items.all()),
            start=0
        )

    def __str__(self):
        return str(self.order_number)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "訂單"
        verbose_name_plural = "訂單管理"


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="所屬訂單"
    )
    drink = models.ForeignKey(
        Drink,
        on_delete=models.PROTECT,
        verbose_name="飲料"
    )
    drink_name = models.CharField(
        max_length=100,
        verbose_name="飲料名稱"
    )
    unit_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name="訂購單價"
    )
    sweetness = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="甜度"
    )
    ice = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="冰塊"
    )
    quantity = models.PositiveIntegerField(
        default=1,
        verbose_name="數量"
    )

    def __str__(self):
        return f"{self.drink_name} x {self.quantity}"

    @property
    def subtotal(self):
        if self.unit_price is None:
            return 0
        
        return self.unit_price * (self.quantity or 0)

    class Meta:
        verbose_name = "訂單明細"
        verbose_name_plural = "訂單明細管理"
