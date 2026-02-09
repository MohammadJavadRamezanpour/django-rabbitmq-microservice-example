from django.urls import path

from .views import NotificationListView, health_view

urlpatterns = [
    path("notifications/", NotificationListView.as_view(), name="notifications"),
    path("health/", health_view, name="health"),
]
