#!/usr/bin/env bash
# exit on error
set -o errexit

# Print current directory and files
echo "Current directory: $(pwd)"
echo "Files in current directory:"
ls -la

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create symbolic links for Render's expected paths
mkdir -p /opt/render/project/src/
ln -sf $(pwd)/manage.py /opt/render/project/src/manage.py
ln -sf $(pwd)/dropshipping_backend /opt/render/project/src/dropshipping_backend

# Print the symbolic links
echo "Created symbolic links:"
ls -la /opt/render/project/src/

# Run collectstatic
python manage.py collectstatic --noinput
