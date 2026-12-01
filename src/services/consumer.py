
import json
import os
from datetime import date

import pika

from src import create_app
from src.api.model import Resort, WeatherForecast
from src.services.database import db
from src.services.publisher import QUEUE_NAME


def save_forecast(forecast):
    """Save a received weather forecast to SQLite."""

    resort = db.session.execute(
        db.select(Resort).where(
            Resort.name == forecast["resort"]
        )
    ).scalar_one_or_none()

    if resort is None:
        raise ValueError(
            f"Unknown resort: {forecast['resort']}"
        )

    weather = WeatherForecast(
        resort_id=resort.id,
        forecast_date=date.fromisoformat(forecast["date"]),
        temperature=forecast["temperature"],
        snowfall=forecast.get("snowfall"),
        description=forecast.get("description")
    )

    db.session.add(weather)
    db.session.commit()

    print(f"Saved forecast for {resort.name}")


def main():
    app = create_app()

    rabbitmq_url = os.environ.get(
        "RABBITMQ_URL",
        "amqp://guest:guest@localhost:5672/"
    )

    connection = pika.BlockingConnection(
        pika.URLParameters(rabbitmq_url)
    )

    channel = connection.channel()
    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True
    )

    channel.basic_qos(prefetch_count=1)

    def callback(ch, method, properties, body):
        with app.app_context():
            try:
                forecast = json.loads(body)
                save_forecast(forecast)

            except Exception as error:
                db.session.rollback()
                print(f"Error processing forecast: {error}")

                ch.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=False
                )
                return

            ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=callback,
        auto_ack=False
    )

    print("Waiting for weather forecast messages...")
    channel.start_consuming()


if __name__ == "__main__":
    main()
