from django.urls import path
from .views import (
    BakeryDashboardView,
    BatchCreateView,
    BatchDeleteView,
    BatchUpdateView,
    CancelReservationView,
    ConsumerDashboardView,
    DashboardRouterView,
    MarkReservationPickedUpView,
    ReserveBatchView,
)

urlpatterns = [
    path("", DashboardRouterView.as_view(), name="dashboard"),
    # Bakery routes
    path("bakery/", BakeryDashboardView.as_view(), name="bakery_dashboard"),
    path("bakery/batch/new/", BatchCreateView.as_view(), name="batch_create"),
    path("bakery/batch/<int:pk>/edit/", BatchUpdateView.as_view(), name="batch_update"),
    path("bakery/batch/<int:pk>/delete/", BatchDeleteView.as_view(), name="batch_delete"),
    path("bakery/reservation/<int:pk>/pickup/", MarkReservationPickedUpView.as_view(), name="reservation_pickup"),
    # Consumer routes
    path("consumer/", ConsumerDashboardView.as_view(), name="consumer_dashboard"),
    path("consumer/reserve/<int:pk>/", ReserveBatchView.as_view(), name="batch_reserve"),
    path("consumer/reservation/<int:pk>/cancel/", CancelReservationView.as_view(), name="reservation_cancel"),
]