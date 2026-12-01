# Ski Resort Conditions Finder

A Python Flask web application that helps skiers and snowboarders view weather forecasts at ski resorts throughout Idaho.

## Project Overview

This application collects weather forecasts from the National Weather Service (NWS) API, stores them in a SQLite database, and displays resort conditions through a web interface. RabbitMQ supports asynchronous communication between weather collection and database persistence.

**Supported Resorts:**
- Bogus Basin
- Brundage Mountain
- Tamarack Resort
- Sun Valley Resort

## Features

- Flask web application with resort selection and weather forecasts
- REST API endpoints for resort information
- Average-temperature calculator with date range selection
- Weather collection from the NWS API
- SQLite database with Flask-Migrate migrations
- Unit and integration tests using pytest
- Mock objects for external API and RabbitMQ testing
- RabbitMQ asynchronous event collaboration
- Continuous integration using GitHub Actions
- Continuous delivery using Render
- Production health checks and Prometheus metrics

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.11 |
| Backend | Flask |
| Frontend | HTML, CSS, JavaScript |
| Weather API | National Weather Service |
| Database | SQLite, Flask-SQLAlchemy |
| Migrations | Flask-Migrate, Alembic |
| Event Messaging | RabbitMQ, Pika |
| Containerization | Docker |
| Testing | pytest, unittest.mock |
| CI/CD | GitHub Actions, Render |
| Monitoring | Prometheus Flask Exporter |

## Project Structure

```text
ski-resort-conditions-finder/
├── .github/workflows/
│   └── tests.yml
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── api/
│   │   ├── router.py
│   │   ├── controller.py
│   │   └── model.py
│   ├── services/
│   │   ├── collector.py
│   │   ├── analyzer.py
│   │   ├── database.py
│   │   ├── publisher.py
│   │   └── consumer.py
│   ├── templates/
│   └── static/
├── tests/
├── migrations/
├── run_collector.py
├── run_publisher.py
├── requirements.txt
└── README.md
```

## Getting Started

Clone the repository and install dependencies:

```bash
git clone https://github.com/nyahnelson/ski-resort-conditions-finder.git
cd ski-resort-conditions-finder
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Initialize the database:

```bash
flask --app src.app db upgrade
```

Populate the database with resorts and initial forecasts:

```bash
python run_collector.py
```

Start the application:

```bash
flask --app src.app run --debug
```

Visit http://127.0.0.1:5000/

## Event Collaboration

RabbitMQ enables asynchronous communication between weather collection and database persistence.

```text
NWS API
   |
Collector
   |
Publisher
   |
RabbitMQ Queue
   |
Consumer
   |
SQLite Database
   |
Flask Web Application
```

Start RabbitMQ using Docker:

```bash
docker run -d \
  --name ski-rabbitmq \
  -p 127.0.0.1:5672:5672 \
  -p 127.0.0.1:15672:15672 \
  rabbitmq:4-management
```

If the container already exists:

```bash
docker start ski-rabbitmq
```

Access the RabbitMQ management dashboard at http://localhost:15672 using the default local credentials `guest` / `guest`.

Start the consumer in one terminal:

```bash
python -m src.services.consumer
```

In another terminal, collect and publish weather forecasts:

```bash
python run_publisher.py
```

The publisher sends JSON weather forecasts to the durable `weather_forecasts` queue. The consumer processes messages, saves forecasts to the database, and acknowledges successful messages. Failed messages are rejected without requeuing.

The RabbitMQ connection can be configured using the `RABBITMQ_URL` environment variable.

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/resorts` | List all resorts |
| GET | `/api/resorts/<id>` | Get resort details |
| GET | `/api/resorts/<id>/average-temperature` | Calculate average temperature |
| GET | `/health` | Check database connectivity |
| GET | `/metrics` | View Prometheus metrics |

The average-temperature endpoint requires `start_date` and `end_date` query parameters in `YYYY-MM-DD` format.

## Testing

The application uses pytest for unit, integration, API, collector, monitoring, publisher, and consumer tests.

Temporary databases and mocked external services allow tests to run independently of the local application database, NWS API, and RabbitMQ.

Run all tests:

```bash
python -m pytest tests/ -v
```

## Continuous Integration and Delivery

GitHub Actions automatically runs the test suite on pushes and pull requests to `main`.

Render is configured to deploy changes after successful CI checks.

The application is deployed using Gunicorn:

```bash
gunicorn src.app:app --bind 0.0.0.0:$PORT
```

## Production Monitoring

Monitoring includes:

- `/health` for database connectivity checks
- `/metrics` for HTTP request counts, response times, and statuses
- Render application logs

For local metrics testing with Flask debug mode:

```bash
DEBUG_METRICS=1 flask --app src.app run --debug
```

## Development Roadmap

**Level C**
- [x] Web application
- [x] Data collection
- [x] Data analysis
- [x] Unit testing
- [x] Data persistence
- [x] REST collaboration
- [x] Production environment

**Level B**
- [x] Integration testing
- [x] Mock objects and spies
- [x] Continuous integration
- [x] Production monitoring

**Level A**
- [x] Event collaboration
- [ ] Final verification of continuous delivery

## Future Improvements

- Automated scheduled weather collection
- Resort comparisons and rankings
- Historical weather visualization
- Forecast deduplication
- Persistent cloud database
- Cloud-hosted RabbitMQ and consumer