#!/bin/bash
# Exit on error
set -e

# Print each command
set -x

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Run collectstatic
python manage.py collectstatic --noinput

# Print directory structure for debugging
echo "Current directory structure:"
ls -la
