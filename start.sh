#!/bin/bash
echo "Starting Django application..."
python manage.py migrate
python manage.py createsu
exec gunicorn dropshipping_backend.wsgi:application --host 0.0.0.0 --port $PORT
