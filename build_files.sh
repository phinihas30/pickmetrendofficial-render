#!/bin/bash

# Build static files
echo "Building static files..."
python manage.py collectstatic --noinput

# Make the script executable
chmod +x build_files.sh
