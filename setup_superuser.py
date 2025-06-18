#!/usr/bin/env python
"""
Script to create superuser during deployment
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.contrib.auth.models import User

def main():
    username = 'phinihas'
    email = 'phinnu@gmail.com'
    password = '15Sixteen@'
    
    try:
        # Check if user already exists
        if User.objects.filter(username=username).exists():
            print(f'User "{username}" already exists. Skipping creation.')
            return
        
        # Create superuser
        user = User.objects.create_superuser(
            username=username,
            email=email,
            password=password
        )
        
        print(f'Successfully created superuser "{username}" with email "{email}"')
        print(f'Password: {password} - Please change this password after first login!')
        
    except Exception as e:
        print(f'Error creating superuser: {e}')

if __name__ == '__main__':
    main() 