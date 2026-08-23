from decimal import Decimal

from django.contrib.auth.models import User
from django.db import transaction

from .models import Order, UserStats


def create_order(user: User, total: Decimal | float | str) -> Order:
    """
    Creates an order and updates user statistics within a single database transaction.
    """
    total_decimal = Decimal(str(total)) if not isinstance(total, Decimal) else total

    with transaction.atomic():
        order = Order.objects.create(
            user=user,
            total=total_decimal,
        )

        stats, _ = UserStats.objects.get_or_create(
            user=user,
        )

        stats.order_count += 1
        stats.total_spent += total_decimal
        stats.save()

    return order
