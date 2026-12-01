from django import forms
from django.utils import timezone
from .models import SurplusBatch, Reservation

class SurplusBatchForm(forms.ModelForm):
    pickup_deadline = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = SurplusBatch
        fields = [
            "item_name",
            "description",
            "original_price",
            "discounted_price",
            "quantity_available",
            "pickup_deadline",
        ]

    def clean(self):
        cleaned_data = super().clean()
        original = cleaned_data.get("original_price")
        discounted = cleaned_data.get("discounted_price")
        deadline = cleaned_data.get("pickup_deadline")
        qty = cleaned_data.get("quantity_available")

        if original is not None and discounted is not None and discounted >= original:
            self.add_error("discounted_price", "Discounted price must be lower than the original price.")

        if deadline is not None and deadline <= timezone.now():
            self.add_error("pickup_deadline", "Pickup deadline must be in the future.")

        if qty is not None and qty < 1:
            self.add_error("quantity_available", "Quantity must be at least 1.")

        return cleaned_data

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = ["quantity_reserved"]

    def __init__(self, *args, batch=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.batch = batch

    def clean_quantity_reserved(self):
        qty = self.cleaned_data.get("quantity_reserved")
        if qty is not None and qty < 1:
            raise forms.ValidationError("You must reserve at least 1 item.")
        if self.batch and qty > self.batch.quantity_available:
            raise forms.ValidationError(f"Only {self.batch.quantity_available} left in stock.")
        return qty