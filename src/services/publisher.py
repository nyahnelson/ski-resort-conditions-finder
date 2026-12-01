
import json
import os

import pika


QUEUE_NAME = "weather_forecasts"


def publish_forecast(forecast):
    """Publish a weather forecast to RabbitMQ."""

    rabbitmq_url = os.environ.get(
        "RABBITMQ_URL",
        "amqp://guest:guest@localhost:5672/"
    )

    connection = pika.BlockingConnection(
        pika.URLParameters(rabbitmq_url)
    )

    try:
        channel = connection.channel()

        # Create the queue if it does not already exist.
        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True
        )

        # Convert the forecast dictionary to JSON.
        message = json.dumps(forecast)

        # Send the message to RabbitMQ.
        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=pika.DeliveryMode.Persistent,
                content_type="application/json"
            )
        )

        print(f"Published forecast: {forecast['resort']}")

    finally:
        connection.close()
