# OLD CODE
# from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
# from django.shortcuts import redirect
# from django.views import View
# from django.views.generic import TemplateView
# from accounts.models import CustomUser

# class DashboardRouterView(LoginRequiredMixin, View):
#     def get(self, request, *args, **kwargs):
#         if request.user.role == CustomUser.Role.BAKERY:
#             return redirect("bakery_dashboard")
#         return redirect("consumer_dashboard")

# class ConsumerDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
#     template_name = "dashboard/consumer_dashboard.html"

#     def test_func(self):
#         return self.request.user.role == CustomUser.Role.CONSUMER

# class BakeryDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
#     template_name = "dashboard/bakery_dashboard.html"

#     def test_func(self):
#         return self.request.user.role == CustomUser.Role.BAKERY

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, TemplateView, UpdateView

from accounts.models import CustomUser
from .forms import ReservationForm, SurplusBatchForm
from .models import Reservation, SurplusBatch

class BakeryRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role == CustomUser.Role.BAKERY

class ConsumerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role == CustomUser.Role.CONSUMER

class DashboardRouterView(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        if request.user.role == CustomUser.Role.BAKERY:
            return redirect("bakery_dashboard")
        return redirect("consumer_dashboard")

# BAKERY VIEWS (CRUD for SurplusBatch and Management of incoming Reservations)
class BakeryDashboardView(BakeryRequiredMixin, TemplateView):
    template_name = "dashboard/bakery_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["batches"] = SurplusBatch.objects.filter(bakery=self.request.user)
        context["reservations"] = Reservation.objects.filter(
            batch__bakery=self.request.user
        ).select_related("consumer", "batch")
        return context
    
class BatchCreateView(BakeryRequiredMixin, SuccessMessageMixin, CreateView):
    model = SurplusBatch
    form_class = SurplusBatchForm
    template_name = "dashboard/batch_form.html"
    success_url = reverse_lazy("bakery_dashboard")
    success_message = "Surplus batch created successfully!"

    def form_valid(self, form):
        form.instance.bakery = self.request.user
        return super().form_valid(form)

class BatchUpdateView(BakeryRequiredMixin, SuccessMessageMixin, UpdateView):
    model = SurplusBatch
    form_class = SurplusBatchForm
    template_name = "dashboard/batch_form.html"
    success_url = reverse_lazy("bakery_dashboard")
    success_message = "Surplus batch updated!"

    # this prevents bakery from editing another bakery's listing
    def get_queryset(self):
        return SurplusBatch.objects.filter(bakery=self.request.user)

class BatchDeleteView(BakeryRequiredMixin, SuccessMessageMixin, DeleteView):
    model = SurplusBatch
    template_name = "dashboard/batch_confirm_delete.html"
    success_url = reverse_lazy("bakery_dashboard")

    # prevents bakery from deleting another bakery's listing
    def get_queryset(self):
        return SurplusBatch.objects.filter(bakery=self.request.user)

    def form_valid(self, form):
        messages.success(self.request, "Surplus batch deleted.")
        return super().form_valid(form)

class MarkReservationPickedUpView(BakeryRequiredMixin, View):
    def post(self, request, pk):
        reservation = get_object_or_404(
            Reservation, pk=pk, batch__bakery=request.user
        )
        if reservation.status == Reservation.Status.RESERVED:
            reservation.status = Reservation.Status.PICKED_UP
            reservation.save()
            messages.success(request, f"Marked reservation #{reservation.id} as Picked Up.")
        return redirect("bakery_dashboard")

# CONSUMER VIEWS (Browse batches, reserve, cancel reservations)
class ConsumerDashboardView(ConsumerRequiredMixin, TemplateView):
    template_name = "dashboard/consumer_dashboard.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["available_batches"] = SurplusBatch.objects.filter(
            quantity_available__gt=0,
            pickup_deadline__gt=timezone.now(),
        ).select_related("bakery")
        context["my_reservations"] = Reservation.objects.filter(
            consumer=self.request.user
        ).select_related("batch", "batch__bakery")
        return context

class ReserveBatchView(ConsumerRequiredMixin, View):
    template_name = "dashboard/reserve_batch.html"

    def get(self, request, pk):
        batch = get_object_or_404(SurplusBatch, pk=pk, quantity_available__gt=0)
        form = ReservationForm(batch=batch)
        return render(request, self.template_name, {"batch": batch, "form": form})

    def post(self, request, pk):
        with transaction.atomic():
            batch = get_object_or_404(
                SurplusBatch.objects.select_for_update(), pk=pk
            )
            form = ReservationForm(request.POST, batch=batch)
            if form.is_valid():
                qty = form.cleaned_data["quantity_reserved"]
                batch.quantity_available -= qty
                batch.save()

                Reservation.objects.create(
                    consumer=request.user,
                    batch=batch,
                    quantity_reserved=qty,
                )
                messages.success(
                    request, 
                    f"Reserved {qty}x {batch.item_name}! Pick up before {batch.pickup_deadline.strftime('%b %d, %I:%M %p')}.",
                )
                return redirect("consumer_dashboard")

        return render(request, self.template_name, {"batch": batch, "form": form})

class CancelReservationView(ConsumerRequiredMixin, View):
    def post(self, request, pk):
        with transaction.atomic():
            reservation = get_object_or_404(
                Reservation.objects.select_for_update(),
                pk=pk,
                consumer=request.user,
            )
            if reservation.status == Reservation.Status.RESERVED:
                reservation.status = Reservation.Status.CANCELLED
                reservation.save()

                batch = reservation.batch
                batch.quantity_available += reservation.quantity_reserved
                batch.save()
                messages.success(request, "Reservation cancelled and stock restored.")
        return redirect("consumer_dashboard")