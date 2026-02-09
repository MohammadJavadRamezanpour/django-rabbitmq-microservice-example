from django.db import models


class Notification(models.Model):
    event = models.CharField(max_length=128)
    order_id = models.BigIntegerField(null=True, blank=True)
    message = models.TextField()
    payload = models.JSONField(default=dict)
    received_at = models.DateTimeField(auto_now_add=True)

    def as_dict(self) -> dict:
        return {
            "id": self.id,
            "event": self.event,
            "order_id": self.order_id,
            "message": self.message,
            "payload": self.payload,
            "received_at": self.received_at.isoformat(),
        }
