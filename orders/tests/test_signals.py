from decimal import Decimal

from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.test import TestCase

from orders.models import Order, UserStats
from orders.signals import update_user_stats_on_order_save

# Disconnect signal immediately after import so test discovery does not affect other test cases
post_save.disconnect(
    receiver=update_user_stats_on_order_save,
    sender=Order,
)


class OrderSignalTestCase(TestCase):
    def setUp(self):
        post_save.connect(
            receiver=update_user_stats_on_order_save,
            sender=Order,
        )
        self.user = User.objects.create_user(
            username="signal_user",
            password="password123",
        )

    def tearDown(self):
        post_save.disconnect(
            receiver=update_user_stats_on_order_save,
            sender=Order,
        )
        super().tearDown()

    def test_order_creation_updates_user_stats(self):
        Order.objects.create(
            user=self.user,
            total=Decimal("100.00"),
        )

        stats = UserStats.objects.get(user=self.user)

        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, Decimal("100.00"))

    def test_existing_order_save_does_not_update_stats(self):
        order = Order.objects.create(
            user=self.user,
            total=Decimal("100.00"),
        )

        order.status = "shipped"
        order.save()

        stats = UserStats.objects.get(user=self.user)

        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, Decimal("100.00"))

    def test_bulk_update_bypasses_signal(self):
        Order.objects.create(
            user=self.user,
            total=Decimal("100.00"),
        )

        Order.objects.create(
            user=self.user,
            total=Decimal("50.00"),
        )

        stats = UserStats.objects.get(user=self.user)

        self.assertEqual(stats.order_count, 2)
        self.assertEqual(stats.total_spent, Decimal("150.00"))

        other_user = User.objects.create_user(
            username="other_user",
            password="password123",
        )

        bulk_orders = [
            Order(
                user=other_user,
                total=Decimal("25.00"),
            )
            for _ in range(3)
        ]

        Order.objects.bulk_create(bulk_orders)

        Order.objects.filter(
            user=other_user,
        ).update(user=self.user)

        stats.refresh_from_db()

        self.assertEqual(stats.order_count, 2)
        self.assertEqual(stats.total_spent, Decimal("150.00"))
