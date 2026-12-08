from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class SurplusBatch(models.Model):
    bakery = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="surplus_batches",
    )
    item_name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    discounted_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    quantity_available = models.PositiveIntegerField(
        validators=[MinValueValidator(0)],
    )
    pickup_deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["pickup_deadline", "-created_at"]

    def __str__(self):
        return f"{self.item_name} ({self.quantity_available} left)"


class Reservation(models.Model):
    class Status(models.TextChoices):
        RESERVED = "RESERVED", "Reserved"
        PICKED_UP = "PICKED_UP", "Picked Up"
        CANCELLED = "CANCELLED", "Cancelled"

    consumer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    batch = models.ForeignKey(
        SurplusBatch,
        on_delete=models.CASCADE,
        related_name="reservations",
    )
    quantity_reserved = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.RESERVED,
    )
    hidden_by_bakery = models.BooleanField(default=False)
    hidden_by_consumer = models.BooleanField(default=False)
    reserved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reserved_at"]

    def __str__(self):
        return f"{self.consumer.username} -> {self.batch.item_name} (x{self.quantity_reserved})"