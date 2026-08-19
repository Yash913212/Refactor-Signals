from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from .models import Order, UserStats


class OrderSignalTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="password123",
        )

    def test_user_stats_created_on_order(self):
        self.assertFalse(UserStats.objects.filter(user=self.user).exists())

        order1 = Order.objects.create(
            user=self.user,
            total=100.00,
        )

        stats = UserStats.objects.get(user=self.user)
        self.assertEqual(stats.order_count, 1)
        self.assertEqual(stats.total_spent, Decimal("100.00"))

        order2 = Order.objects.create(
            user=self.user,
            total=50.50,
        )

        stats.refresh_from_db()
        self.assertEqual(stats.order_count, 2)
        self.assertEqual(stats.total_spent, Decimal("150.50"))

