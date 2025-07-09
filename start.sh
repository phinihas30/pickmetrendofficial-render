#!/bin/bash
echo "🚀 Starting deployment process..."

echo "🔧 Fixing affiliate field and migration conflicts..."
python manage.py fix_affiliate_field

echo "📦 Running migrations..."
python manage.py migrate

echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

echo "🌟 Starting application..."
gunicorn pickmetrendofficial.wsgi:application
