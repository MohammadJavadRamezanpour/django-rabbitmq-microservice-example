from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Notification
from .serializers import NotificationSerializer


class NotificationListView(APIView):
    def get(self, _request):
        notifications = Notification.objects.order_by("-received_at")
        serializer = NotificationSerializer(notifications, many=True)
        return Response(
            {"notifications": serializer.data},
            status=status.HTTP_200_OK,
        )


@api_view(["GET"])
def health_view(_request):
    return Response(
        {"status": "ok", "service": "notification_service"},
        status=status.HTTP_200_OK,
    )
