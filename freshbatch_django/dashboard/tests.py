from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from accounts.models import CustomUser
from .models import Reservation, SurplusBatch


class CoreFeatureHardeningTests(TestCase):
    def setUp(self):
        self.bakery_a = CustomUser.objects.create_user(
            username="bakery_a",
            email="bakery_a@test.com",
            password="TestPassword123!",
            role=CustomUser.Role.BAKERY,
            bakery_name="Alpha Bakery",
        )
        self.bakery_b = CustomUser.objects.create_user(
            username="bakery_b",
            email="bakery_b@test.com",
            password="TestPassword123!",
            role=CustomUser.Role.BAKERY,
            bakery_name="Beta Bakery",
        )
        self.consumer_a = CustomUser.objects.create_user(
            username="consumer_a",
            email="consumer_a@test.com",
            password="TestPassword123!",
            role=CustomUser.Role.CONSUMER,
        )
        self.consumer_b = CustomUser.objects.create_user(
            username="consumer_b",
            email="consumer_b@test.com",
            password="TestPassword123!",
            role=CustomUser.Role.CONSUMER,
        )
        self.future_time = timezone.now() + timedelta(hours=6)
        self.batch = SurplusBatch.objects.create(
            bakery=self.bakery_a,
            item_name="Pandesal Pack",
            description="Fresh evening batch",
            original_price=Decimal("100.00"),
            discounted_price=Decimal("50.00"),
            quantity_available=5,
            pickup_deadline=self.future_time,
        )

    def test_01_anonymous_user_redirected_to_login(self):
        response = self.client.get(reverse("bakery_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_02_consumer_blocked_from_bakery_dashboard(self):
        self.client.login(username="consumer_a", password="TestPassword123!")
        response = self.client.get(reverse("bakery_dashboard"))
        self.assertEqual(response.status_code, 403)

    def test_03_bakery_create_surplus_batch_valid_input(self):
        self.client.login(username="bakery_a", password="TestPassword123!")
        deadline_str = (timezone.now() + timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("batch_create"),
            {
                "item_name": "Ensaymada Box",
                "description": "6 pieces",
                "original_price": "180.00",
                "discounted_price": "90.00",
                "quantity_available": 4,
                "pickup_deadline": deadline_str,
            },
        )
        self.assertRedirects(response, reverse("bakery_dashboard"))
        self.assertTrue(SurplusBatch.objects.filter(item_name="Ensaymada Box").exists())

    def test_04_bakery_create_batch_invalid_discounted_price(self):
        self.client.login(username="bakery_a", password="TestPassword123!")
        deadline_str = (timezone.now() + timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("batch_create"),
            {
                "item_name": "Invalid Price Bread",
                "description": "",
                "original_price": "100.00",
                "discounted_price": "120.00",
                "quantity_available": 3,
                "pickup_deadline": deadline_str,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(SurplusBatch.objects.filter(item_name="Invalid Price Bread").exists())

    def test_05_bakery_create_batch_past_deadline_rejected(self):
        self.client.login(username="bakery_a", password="TestPassword123!")
        past_str = (timezone.now() - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M")
        response = self.client.post(
            reverse("batch_create"),
            {
                "item_name": "Expired Bread",
                "description": "",
                "original_price": "100.00",
                "discounted_price": "50.00",
                "quantity_available": 3,
                "pickup_deadline": past_str,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(SurplusBatch.objects.filter(item_name="Expired Bread").exists())

    def test_06_bakery_cannot_edit_or_delete_other_bakerys_batch(self):
        self.client.login(username="bakery_b", password="TestPassword123!")
        edit_resp = self.client.get(reverse("batch_update", args=[self.batch.pk]))
        del_resp = self.client.post(reverse("batch_delete", args=[self.batch.pk]))
        self.assertEqual(edit_resp.status_code, 404)
        self.assertEqual(del_resp.status_code, 404)

    def test_07_consumer_reserve_batch_valid_decrements_stock(self):
        self.client.login(username="consumer_a", password="TestPassword123!")
        response = self.client.post(
            reverse("batch_reserve", args=[self.batch.pk]),
            {"quantity_reserved": 2},
        )
        self.assertRedirects(response, reverse("consumer_dashboard"))
        self.batch.refresh_from_db()
        self.assertEqual(self.batch.quantity_available, 3)
        self.assertEqual(Reservation.objects.filter(consumer=self.consumer_a, batch=self.batch).count(), 1)

    def test_08_consumer_reserve_exceeding_stock_rejected(self):
        self.client.login(username="consumer_a", password="TestPassword123!")
        response = self.client.post(
            reverse("batch_reserve", args=[self.batch.pk]),
            {"quantity_reserved": 99},
        )
        self.assertEqual(response.status_code, 200)
        self.batch.refresh_from_db()
        self.assertEqual(self.batch.quantity_available, 5)

    def test_09_consumer_cannot_cancel_other_consumers_reservation(self):
        reservation = Reservation.objects.create(
            consumer=self.consumer_a,
            batch=self.batch,
            quantity_reserved=1,
        )
        self.client.login(username="consumer_b", password="TestPassword123!")
        response = self.client.post(reverse("reservation_cancel", args=[reservation.pk]))
        self.assertEqual(response.status_code, 404)
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, Reservation.Status.RESERVED)

    def test_10_consumer_cancel_own_reservation_restores_stock(self):
        self.batch.quantity_available = 3
        self.batch.save()
        reservation = Reservation.objects.create(
            consumer=self.consumer_a,
            batch=self.batch,
            quantity_reserved=2,
        )
        self.client.login(username="consumer_a", password="TestPassword123!")
        response = self.client.post(reverse("reservation_cancel", args=[reservation.pk]))
        self.assertRedirects(response, reverse("consumer_dashboard"))
        self.batch.refresh_from_db()
        reservation.refresh_from_db()
        self.assertEqual(self.batch.quantity_available, 5)
        self.assertEqual(reservation.status, Reservation.Status.CANCELLED)
    
    def test_11_consumer_search_filters_by_item_bakery_and_address(self):
        self.bakery_a.address = "Colon Street, Cebu City"
        self.bakery_a.save()
        SurplusBatch.objects.create(
            bakery=self.bakery_b,
            item_name="Spanish Bread",
            original_price=Decimal("60.00"),
            discounted_price=Decimal("30.00"),
            quantity_available=4,
            pickup_deadline=self.future_time,
        )
        self.client.login(username="consumer_a", password="TestPassword123!")

        resp_item = self.client.get(reverse("consumer_dashboard"), {"q": "Pandesal"})
        self.assertContains(resp_item, "Pandesal Pack")
        self.assertNotContains(resp_item, "Spanish Bread")

        resp_loc = self.client.get(reverse("consumer_dashboard"), {"q": "Cebu City"})
        self.assertContains(resp_loc, "Pandesal Pack")
        self.assertNotContains(resp_loc, "Spanish Bread")

    def test_12_finished_reservations_can_be_dismissed_per_role(self):
        res = Reservation.objects.create(
            consumer=self.consumer_a,
            batch=self.batch,
            quantity_reserved=1,
            status=Reservation.Status.RESERVED,
        )
        # Active RESERVED reservation cannot be dismissed
        self.client.login(username="consumer_a", password="TestPassword123!")
        self.client.post(reverse("consumer_reservation_dismiss", args=[res.pk]))
        res.refresh_from_db()
        self.assertFalse(res.hidden_by_consumer)

        # Once Picked Up, consumer can dismiss without hiding it from bakery
        res.status = Reservation.Status.PICKED_UP
        res.save()
        self.client.post(reverse("consumer_reservation_dismiss", args=[res.pk]))
        res.refresh_from_db()
        self.assertTrue(res.hidden_by_consumer)
        self.assertFalse(res.hidden_by_bakery)