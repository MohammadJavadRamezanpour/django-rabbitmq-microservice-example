from django.db import models


class Order(models.Model):
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=32, default="created")
    created_at = models.DateTimeField(auto_now_add=True)
