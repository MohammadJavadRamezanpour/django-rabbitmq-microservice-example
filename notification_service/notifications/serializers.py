from rest_framework import serializers

from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "event", "order_id", "message", "payload", "received_at"]
        read_only_fields = ["id", "event", "order_id", "message", "payload", "received_at"]
