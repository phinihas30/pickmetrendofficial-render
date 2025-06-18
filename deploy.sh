#!/bin/bash
# Deployment script for PickMeTrend

echo "Starting deployment..."

# Run migrations
echo "Running migrations..."
python manage.py migrate

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

# Create superuser
echo "Creating superuser..."
python setup_superuser.py

# Start the application
echo "Starting application..."
gunicorn dropshipping_backend.wsgi:application --bind 0.0.0.0:$PORT --workers 2 