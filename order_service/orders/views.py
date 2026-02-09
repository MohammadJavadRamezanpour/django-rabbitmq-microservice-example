import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Order
from .rabbitmq import publish_order_created


@csrf_exempt
@require_http_methods(["GET", "POST"])
def orders_view(request):
    if request.method == "GET":
        orders = [order.as_dict() for order in Order.objects.order_by("-created_at")]
        return JsonResponse({"orders": orders}, status=200)

    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    product_name = payload.get("product_name")
    quantity = payload.get("quantity", 1)

    if not product_name:
        return JsonResponse({"error": "product_name is required"}, status=400)

    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        return JsonResponse({"error": "quantity must be a positive integer"}, status=400)

    if quantity < 1:
        return JsonResponse({"error": "quantity must be a positive integer"}, status=400)

    order = Order.objects.create(product_name=product_name, quantity=quantity)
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
        return JsonResponse(
            {
                "error": "Order was created but event publishing failed",
                "details": str(exc),
                "order": order.as_dict(),
            },
            status=503,
        )

    return JsonResponse({"order": order.as_dict()}, status=201)


@require_http_methods(["GET"])
def health_view(_request):
    return JsonResponse({"status": "ok", "service": "order_service"}, status=200)
