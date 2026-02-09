from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

from .models import Notification


@require_http_methods(["GET"])
def notifications_view(_request):
    notifications = [
        item.as_dict() for item in Notification.objects.order_by("-received_at")
    ]
    return JsonResponse({"notifications": notifications}, status=200)


@require_http_methods(["GET"])
def health_view(_request):
    return JsonResponse({"status": "ok", "service": "notification_service"}, status=200)
