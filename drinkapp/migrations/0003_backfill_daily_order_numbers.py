
from django.db import migrations
from django.utils import timezone


def backfill_daily_numbers(apps, schema_editor):
    Order = apps.get_model("drinkapp", "Order")
    DailyOrderCounter = apps.get_model(
        "drinkapp",
        "DailyOrderCounter"
    )

    database = schema_editor.connection.alias

    orders = (
        Order.objects.using(database)
        .filter(daily_number__isnull=True)
        .order_by("created_at", "id")
    )

    daily_counts = {}

    for order in orders.iterator():
        # 依照 Django 設定的時區轉換日期
        order_date = timezone.localdate(order.created_at)

        daily_counts[order_date] = (
            daily_counts.get(order_date, 0) + 1
        )

        number = daily_counts[order_date]

        order.order_date = order_date
        order.daily_number = number
        order.save(
            using=database,
            update_fields=["order_date", "daily_number"]
        )

    # 保存每一天最後使用的流水號
    for order_date, last_number in daily_counts.items():
        DailyOrderCounter.objects.using(database).update_or_create(
            order_date=order_date,
            defaults={"last_number": last_number}
        )


class Migration(migrations.Migration):

    dependencies = [
        ("drinkapp", "0002_dailyordercounter_order_daily_number_and_more"),
    ]

    operations = [
        migrations.RunPython(
            backfill_daily_numbers,
            migrations.RunPython.noop
        ),
    ]
