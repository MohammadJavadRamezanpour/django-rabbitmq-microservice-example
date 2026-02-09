from django.urls import path

from .views import health_view, notifications_view

urlpatterns = [
    path("notifications/", notifications_view, name="notifications"),
    path("health/", health_view, name="health"),
]
