from decimal import Decimal

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Order, UserStats


@receiver(post_save, sender=Order)
def update_user_stats_on_order_save(
    sender,
    instance,
    created,
    **kwargs,
):
    """
    Update UserStats whenever a new Order is created.
    """
    if not created:
        return

    user: User = instance.user

    stats, _ = UserStats.objects.get_or_create(
        user=user,
    )

    total_val = Decimal(str(instance.total)) if not isinstance(instance.total, Decimal) else instance.total
    stats.order_count += 1
    stats.total_spent += total_val
    stats.save()