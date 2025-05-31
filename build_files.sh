#!/bin/bash

echo "Starting build process..."

# Upgrade pip
echo "Upgrading pip..."
python -m pip install --upgrade pip

# Install core dependencies first
echo "Installing core dependencies..."
pip install -r requirements.txt

# Install additional packages individually to avoid conflicts
echo "Installing additional packages..."
pip install django-cors-headers || echo "django-cors-headers failed, continuing..."
pip install djangorestframework-simplejwt || echo "djangorestframework-simplejwt failed, continuing..."
pip install djoser || echo "djoser failed, continuing..."
pip install Pillow || echo "Pillow failed, continuing..."
pip install requests || echo "requests failed, continuing..."
pip install python-dotenv || echo "python-dotenv failed, continuing..."

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Collect static files
echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Build process completed successfully!"
