import json
from unittest.mock import patch

import pytest

from src.services.publisher import publish_forecast, QUEUE_NAME


FORECAST = {
    "resort": "Bogus Basin",
    "date": "2026-12-01",
    "temperature": 28,
    "snowfall": None,
    "description": "Snow"
}


@patch("src.services.publisher.pika.BlockingConnection")
def test_publish_forecast(mock_connection):
    connection = mock_connection.return_value
    channel = connection.channel.return_value

    publish_forecast(FORECAST)

    channel.queue_declare.assert_called_once_with(
        queue=QUEUE_NAME,
        durable=True
    )

    channel.basic_publish.assert_called_once()

    arguments = channel.basic_publish.call_args.kwargs

    assert arguments["exchange"] == ""
    assert arguments["routing_key"] == QUEUE_NAME
    assert json.loads(arguments["body"]) == FORECAST
    assert arguments["properties"].delivery_mode == 2
    assert arguments["properties"].content_type == "application/json"

    connection.close.assert_called_once()


@patch("src.services.publisher.pika.BlockingConnection")
def test_connection_closed_on_publish_failure(mock_connection):
    connection = mock_connection.return_value
    channel = connection.channel.return_value

    channel.basic_publish.side_effect = RuntimeError(
        "Publishing failed"
    )

    with pytest.raises(RuntimeError):
        publish_forecast(FORECAST)

    connection.close.assert_called_once()