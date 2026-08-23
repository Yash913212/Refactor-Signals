import time
import uuid
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import F

from orders.models import Order, UserStats


class Command(BaseCommand):
    help = "Benchmark performance of signal-based vs optimized service approach for bulk operations."

    def handle(self, *args, **options):
        num_orders = 1000
        order_total = Decimal("10.00")

        # Clean up any previous benchmark users for idempotency
        User.objects.filter(username__startswith="bench_").delete()

        username_signal = f"bench_signal_user_{uuid.uuid4().hex[:8]}"
        username_service = f"bench_service_user_{uuid.uuid4().hex[:8]}"

        # ----------------------------------------------------
        # Approach 1: Signal Simulation (Loop with N+1 updates)
        # ----------------------------------------------------
        user_signal = User.objects.create_user(
            username=username_signal,
            password="password123",
        )

        start_time = time.perf_counter()
        with transaction.atomic():
            for _ in range(num_orders):
                order = Order.objects.create(
                    user=user_signal,
                    total=order_total,
                )
                stats, _ = UserStats.objects.get_or_create(
                    user=user_signal,
                )
                stats.order_count += 1
                stats.total_spent += order.total
                stats.save()
        signal_time = time.perf_counter() - start_time

        # ----------------------------------------------------
        # Approach 2: Optimized Service (bulk_create + F() update)
        # ----------------------------------------------------
        user_service = User.objects.create_user(
            username=username_service,
            password="password123",
        )

        start_time = time.perf_counter()
        with transaction.atomic():
            bulk_orders = [
                Order(
                    user=user_service,
                    total=order_total,
                )
                for _ in range(num_orders)
            ]
            Order.objects.bulk_create(bulk_orders)

            UserStats.objects.get_or_create(
                user=user_service,
            )

            total_sum = order_total * num_orders

            UserStats.objects.filter(
                user=user_service,
            ).update(
                order_count=F("order_count") + num_orders,
                total_spent=F("total_spent") + total_sum,
            )
        optimized_time = time.perf_counter() - start_time

        speedup_factor = (
            signal_time / optimized_time if optimized_time > 0 else 1.0
        )

        self.stdout.write(f"Signal approach time: {signal_time:.4f}s")
        self.stdout.write(f"Optimized service time: {optimized_time:.4f}s")
        self.stdout.write(f"Speedup factor: {speedup_factor:.2f}x")
