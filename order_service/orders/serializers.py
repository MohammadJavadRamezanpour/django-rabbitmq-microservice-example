from rest_framework import serializers

from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ["id", "product_name", "quantity", "status", "created_at"]
        read_only_fields = ["id", "status", "created_at"]

    def validate_quantity(self, value: int) -> int:
        if value < 1:
            raise serializers.ValidationError("quantity must be a positive integer")
        return value
