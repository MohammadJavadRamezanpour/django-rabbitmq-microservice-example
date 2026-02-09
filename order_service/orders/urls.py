from django.urls import path

from .views import health_view, orders_view

urlpatterns = [
    path("orders/", orders_view, name="orders"),
    path("health/", health_view, name="health"),
]
