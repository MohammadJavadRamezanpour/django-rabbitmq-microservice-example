from django.urls import path

from .views import OrderListCreateView, health_view

urlpatterns = [
    path("orders/", OrderListCreateView.as_view(), name="orders"),
    path("health/", health_view, name="health"),
]
