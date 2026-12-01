import json
from datetime import date
from unittest.mock import MagicMock, patch

import pytest

from src import create_app
from src.api.model import Resort, WeatherForecast
from src.services.database import db
from src.services.consumer import save_forecast, main


FORECAST = {
    "resort": "Bogus Basin",
    "date": "2026-12-01",
    "temperature": 28,
    "snowfall": None,
    "description": "Snow"
}


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": (
            f"sqlite:///{tmp_path / 'test.db'}"
        )
    })

    with app.app_context():
        db.create_all()

        resort = Resort(
            name="Bogus Basin",
            location="Boise, Idaho"
        )

        db.session.add(resort)
        db.session.commit()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_save_forecast(app):
    with app.app_context():
        save_forecast(FORECAST)

        weather = db.session.execute(
            db.select(WeatherForecast)
        ).scalar_one()

        assert weather.resort.name == "Bogus Basin"
        assert weather.temperature == 28
        assert weather.forecast_date == date(2026, 12, 1)
        assert weather.description == "Snow"
        assert weather.snowfall is None


def test_save_forecast_unknown_resort(app):
    forecast = {
        **FORECAST,
        "resort": "Unknown Resort"
    }

    with app.app_context():
        with pytest.raises(ValueError, match="Unknown resort"):
            save_forecast(forecast)

        forecasts = db.session.execute(
            db.select(WeatherForecast)
        ).scalars().all()

        assert len(forecasts) == 0


@patch("src.services.consumer.pika.BlockingConnection")
@patch("src.services.consumer.create_app")
def test_consumer_acknowledges_message(
    mock_create_app, mock_connection, app
):
    mock_create_app.return_value = app
    channel = mock_connection.return_value.channel.return_value

    main()

    callback = channel.basic_consume.call_args.kwargs[
        "on_message_callback"
    ]

    method = MagicMock()
    method.delivery_tag = 1

    callback(
        channel,
        method,
        None,
        json.dumps(FORECAST).encode()
    )

    channel.basic_ack.assert_called_once_with(
        delivery_tag=1
    )

    channel.basic_nack.assert_not_called()

    with app.app_context():
        weather = db.session.execute(
            db.select(WeatherForecast)
        ).scalar_one()

        assert weather.temperature == 28


@patch("src.services.consumer.pika.BlockingConnection")
@patch("src.services.consumer.create_app")
def test_consumer_rejects_failed_message(
    mock_create_app, mock_connection, app
):
    mock_create_app.return_value = app
    channel = mock_connection.return_value.channel.return_value

    main()

    callback = channel.basic_consume.call_args.kwargs[
        "on_message_callback"
    ]

    method = MagicMock()
    method.delivery_tag = 2

    forecast = {
        **FORECAST,
        "resort": "Unknown Resort"
    }

    callback(
        channel,
        method,
        None,
        json.dumps(forecast).encode()
    )

    channel.basic_nack.assert_called_once_with(
        delivery_tag=2,
        requeue=False
    )

    channel.basic_ack.assert_not_called()


@patch("src.services.consumer.pika.BlockingConnection")
@patch("src.services.consumer.create_app")
def test_consumer_rejects_invalid_json(
    mock_create_app, mock_connection, app
):
    mock_create_app.return_value = app
    channel = mock_connection.return_value.channel.return_value

    main()

    callback = channel.basic_consume.call_args.kwargs[
        "on_message_callback"
    ]

    method = MagicMock()
    method.delivery_tag = 3

    callback(
        channel,
        method,
        None,
        b"invalid json"
    )

    channel.basic_nack.assert_called_once_with(
        delivery_tag=3,
        requeue=False
    )

    channel.basic_ack.assert_not_called()