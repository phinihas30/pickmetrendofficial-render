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
# Multiple approaches to fix certificate issues
export PYTHONHTTPSVERIFY=0
export SSL_VERIFY=false

echo "📦 Upgrading pip with certificate fix..."
# Try multiple methods
python -m pip install --upgrade pip --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --no-cache-dir || \
python -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context" && pip install --upgrade pip --no-cache-dir || \
pip install --upgrade pip --no-cache-dir --disable-pip-version-check

echo "📦 Installing requirements with certificate fix..."
# Try multiple methods for requirements
python -m pip install -r requirements.txt --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org --no-cache-dir || \
python -c "import ssl; ssl._create_default_https_context = ssl._create_unverified_context" && pip install -r requirements.txt --no-cache-dir || \
pip install -r requirements.txt --no-cache-dir --disable-pip-version-check

echo "🗂️ Collecting static files..."
python manage.py collectstatic --noinput

echo "✅ Build completed successfully!"
