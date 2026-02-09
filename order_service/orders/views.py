from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order
from .rabbitmq import publish_order_created
from .serializers import OrderSerializer


class OrderListCreateView(APIView):
    def get(self, _request):
        orders = Order.objects.order_by("-created_at")
        serializer = OrderSerializer(orders, many=True)
        return Response({"orders": serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = serializer.save()

        event = {
            "event": "order.created",
            "order_id": order.id,
            "product_name": order.product_name,
            "quantity": order.quantity,
            "created_at": order.created_at.isoformat(),
        }

        try:
            publish_order_created(event)
        except RuntimeError as exc:
            return Response(
                {
                    "error": "Order was created but event publishing failed",
                    "details": str(exc),
                    "order": OrderSerializer(order).data,
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {"order": OrderSerializer(order).data},
            status=status.HTTP_201_CREATED,
        )


@api_view(["GET"])
def health_view(_request):
    return Response(
        {"status": "ok", "service": "order_service"},
        status=status.HTTP_200_OK,
    )
