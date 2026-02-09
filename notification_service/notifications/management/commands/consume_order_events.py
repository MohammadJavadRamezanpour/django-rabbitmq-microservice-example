import json
import time

import pika
from django.core.management.base import BaseCommand

from notifications.models import Notification
from notifications.rabbitmq import (
    RABBITMQ_EXCHANGE,
    RABBITMQ_QUEUE,
    RABBITMQ_ROUTING_KEY,
    build_connection_parameters,
)

RECONNECT_DELAY_SECONDS = 3


class Command(BaseCommand):
    help = "Consume order.created events from RabbitMQ and store notifications"

    def handle(self, *args, **options):
        self.stdout.write("Starting order event consumer...")

        while True:
            try:
                self.consume_once()
            except KeyboardInterrupt:
                self.stdout.write("Consumer stopped")
                raise
            except (pika.exceptions.AMQPError, OSError) as exc:
                self.stderr.write(
                    f"RabbitMQ connection error: {exc}. Reconnecting in {RECONNECT_DELAY_SECONDS}s"
                )
                time.sleep(RECONNECT_DELAY_SECONDS)

    def consume_once(self) -> None:
        connection = pika.BlockingConnection(build_connection_parameters())
        channel = connection.channel()

        channel.exchange_declare(
            exchange=RABBITMQ_EXCHANGE,
            exchange_type="topic",
            durable=True,
        )
        channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)
        channel.queue_bind(
            exchange=RABBITMQ_EXCHANGE,
            queue=RABBITMQ_QUEUE,
            routing_key=RABBITMQ_ROUTING_KEY,
        )
        channel.basic_qos(prefetch_count=1)

        def callback(ch, method, _properties, body):
            try:
                payload = json.loads(body.decode("utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError):
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return

            event_name = payload.get("event", "unknown")
            order_id = payload.get("order_id")
            product_name = payload.get("product_name", "unknown")
            quantity = payload.get("quantity", "unknown")

            Notification.objects.create(
                event=event_name,
                order_id=order_id,
                message=(
                    f"Received {event_name} for order {order_id} "
                    f"({quantity} x {product_name})"
                ),
                payload=payload,
            )

            ch.basic_ack(delivery_tag=method.delivery_tag)

        channel.basic_consume(queue=RABBITMQ_QUEUE, on_message_callback=callback)
        self.stdout.write(
            f"Waiting for events on queue '{RABBITMQ_QUEUE}' with routing key '{RABBITMQ_ROUTING_KEY}'"
        )

        try:
            channel.start_consuming()
        finally:
            if connection.is_open:
                connection.close()
