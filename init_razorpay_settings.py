#!/usr/bin/env python
"""
Script to initialize Razorpay settings in the database.
This script will create a RazorpaySettings record if one doesn't exist.
"""
import os
import sys
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

from django.conf import settings
from razorpay_settings.models import RazorpaySettings

def init_razorpay_settings():
    """Initialize Razorpay settings in the database"""
    print("Checking for existing Razorpay settings...")

    # Check if settings already exist
    existing_settings = RazorpaySettings.objects.first()

    if existing_settings:
        print(f"Razorpay settings already exist (ID: {existing_settings.id})")
        print(f"Test Key ID: {existing_settings.test_key_id}")
        print(f"Live Key ID: {existing_settings.live_key_id}")
        print(f"Is Live: {existing_settings.is_live}")

        # Update settings if needed
        update = input("Do you want to update these settings? (y/n): ").lower().strip() == 'y'

        if update:
            # Get settings from Django settings or environment
            key_id = getattr(settings, 'RAZORPAY_KEY_ID', os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_RFROlcqlSc1bpM'))
            key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', os.environ.get('RAZORPAY_KEY_SECRET', 'zLwVXZzKgDPsWn5W9fNskYDZ'))

            # Update settings
            existing_settings.test_key_id = key_id
            existing_settings.test_key_secret = key_secret
            existing_settings.is_live = False  # Use test keys by default
            existing_settings.save()

            print("Razorpay settings updated successfully")
    else:
        print("No Razorpay settings found. Creating new settings...")

        # Get settings from Django settings or environment
        key_id = getattr(settings, 'RAZORPAY_KEY_ID', os.environ.get('RAZORPAY_KEY_ID', 'rzp_test_RFROlcqlSc1bpM'))
        key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', os.environ.get('RAZORPAY_KEY_SECRET', 'zLwVXZzKgDPsWn5W9fNskYDZ'))

        # Create new settings
        razorpay_settings = RazorpaySettings.objects.create(
            test_key_id=key_id,
            test_key_secret=key_secret,
            live_key_id='',  # Empty for now
            live_key_secret='',  # Empty for now
            is_live=False  # Use test keys by default
        )

        print(f"Razorpay settings created successfully (ID: {razorpay_settings.id})")
        print(f"Test Key ID: {razorpay_settings.test_key_id}")

if __name__ == "__main__":
    init_razorpay_settings()
