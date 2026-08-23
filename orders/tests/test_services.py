from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from orders.models import Order, UserStats
from orders.services import create_order


class OrderServiceTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="service_user",
            password="password123",
        )

    def test_create_order_service(self):
        order = create_order(user=self.user, total=Decimal("150.00"))

        self.assertIsNotNone(order.id)
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.total, Decimal("150.00"))
        self.assertEqual(order.status, "pending")

        stats = UserStats.objects.get(user=self.user)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, Decimal("150.00"))

        # Add a second order via service
        create_order(user=self.user, total=Decimal("50.25"))
        stats.refresh_from_db()
        self.assertEqual(stats.order_count, 2)
        self.assertEqual(stats.total_spent, Decimal("200.25"))

    def test_direct_order_create_does_not_trigger_signal(self):
        # Directly creating an order should NOT update UserStats because signals are disconnected
        Order.objects.create(user=self.user, total=Decimal("100.00"))

        stats_exists = UserStats.objects.filter(user=self.user).exists()
        self.assertFalse(stats_exists)
