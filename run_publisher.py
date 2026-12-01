from src.services.collector import collect_all_weather_data
from src.services.publisher import publish_forecast


def main():
    print("Collecting weather forecasts from NWS...")

    forecasts = collect_all_weather_data()

    print(f"Collected {len(forecasts)} forecasts.")

    for forecast in forecasts:
        publish_forecast(forecast)

    print("All forecasts published to RabbitMQ!")


if __name__ == "__main__":
    main()
