#!/bin/sh
set -e

python manage.py migrate --noinput
python manage.py runserver 0.0.0.0:${SERVICE_PORT:-8000}
