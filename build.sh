#!/bin/bash

# Build script for Render deployment
# This script changes to the backend directory and runs the build commands

echo "🔧 Starting build process..."
echo "📁 Current directory: $(pwd)"
echo "📋 Directory contents:"
ls -la

echo "🔄 Changing to backend directory..."
cd backend

echo "📁 Now in directory: $(pwd)"
echo "📋 Backend directory contents:"
ls -la

echo "🔍 Checking for requirements.txt..."
if [ -f "requirements.txt" ]; then
    echo "✅ Found requirements.txt"
    echo "📄 Requirements.txt contents:"
    cat requirements.txt
else
    echo "❌ requirements.txt not found!"
    exit 1
fi

echo "📦 Upgrading pip..."
pip install --upgrade pip

echo "📦 Installing requirements..."
pip install -r requirements.txt

echo "🗂️ Collecting static files..."
python manage.py collectstatic --noinput

echo "✅ Build completed successfully!"
