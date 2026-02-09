# Django Microservices with RabbitMQ (Example)

A minimal microservices example using Django REST Framework and RabbitMQ.

## Services

- `order_service` (port `8000`): HTTP API for creating orders; publishes `order.created` events to RabbitMQ.
- `notification_service` (port `8001`): HTTP API for reading stored notifications.
- `notification_worker`: Background consumer that listens to RabbitMQ and stores events in `notification_service` database.
- `rabbitmq` (ports `5672` and `15672`): Message broker + management UI.

## Architecture

1. Client sends `POST /orders/` to `order_service`.
2. `order_service` stores order in SQLite and publishes event to exchange `orders` with routing key `order.created`.
3. `notification_worker` consumes from queue `notifications`.
4. `notification_worker` stores received events as notifications in `notification_service` SQLite DB.
5. Client reads notifications from `GET /notifications/`.

## Prerequisites

- Docker
- Docker Compose

## Run

```bash
docker compose up --build
```

Wait until all containers are healthy/up.

## Test the Flow

1. Create an order:

```bash
curl -X POST http://localhost:8000/orders/ \
  -H "Content-Type: application/json" \
  -d '{"product_name":"Mechanical Keyboard","quantity":2}'
```

2. List orders:

```bash
curl http://localhost:8000/orders/
```

3. Read notifications (after a few seconds):

```bash
curl http://localhost:8001/notifications/
```

4. Health checks:

```bash
curl http://localhost:8000/health/
curl http://localhost:8001/health/
```

5. RabbitMQ management UI:

- URL: `http://localhost:15672`
- User: `guest`
- Password: `guest`

## Project Structure

```text
.
├── docker-compose.yml
├── order_service
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── manage.py
│   ├── order_service
│   ├── orders
│   └── requirements.txt
├── notification_service
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── manage.py
│   ├── notification_service
│   ├── notifications
│   └── requirements.txt
└── README.md
```

## Important Notes

- This is intentionally simple (SQLite + Django dev server) for learning/demo.
- For production, replace with proper WSGI/ASGI server, production DB, auth, validation, monitoring, and stronger error handling.

## Publish to GitHub

If this folder is not already a git repo:

```bash
git init
git add .
git commit -m "Add Django microservices example with RabbitMQ"
```

Create a new empty GitHub repository, then run:

```bash
git remote add origin <YOUR_GITHUB_REPO_URL>
git branch -M main
git push -u origin main
```
