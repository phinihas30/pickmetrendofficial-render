#!/bin/bash
# Exit on error
set -e

# Print each command
set -x

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsu

# Start Gunicorn
gunicorn dropshipping_backend.wsgi:application
