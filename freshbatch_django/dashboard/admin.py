from django.contrib import admin
from .models import SurplusBatch, Reservation

@admin.register(SurplusBatch)
class SurplusBatchAdmin(admin.ModelAdmin):
    list_display = ["item_name", "bakery", "discounted_price", "quantity_available", "pickup_deadline"]

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ["id", "consumer", "batch", "quantity_reserved", "status", "reserved_at"]
