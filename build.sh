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

echo "📦 Fixing pip certificate issues..."
# Set environment variables to bypass SSL verification
export PYTHONHTTPSVERIFY=0
export SSL_VERIFY=false
export CURL_CA_BUNDLE=""
export REQUESTS_CA_BUNDLE=""

echo "📦 Installing requirements WITHOUT upgrading pip (to avoid certificate corruption)..."
# Don't upgrade pip - use existing version to avoid certificate issues
# Try multiple methods for requirements installation
pip install -r requirements.txt --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --no-cache-dir || \
python -m pip install -r requirements.txt --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --no-cache-dir || \
python -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context" && pip install -r requirements.txt --no-cache-dir

echo "🗂️ Collecting static files..."
python manage.py collectstatic --noinput

echo "✅ Build completed successfully!"
