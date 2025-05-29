#!/usr/bin/env python
"""
Simple cart check
"""
import os
import sys
import django
from pathlib import Path

# Add the project directory to Python path
project_dir = Path(__file__).parent
sys.path.insert(0, str(project_dir))

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dropshipping_backend.settings')
django.setup()

import json
from django.contrib.auth.models import User
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer

def check_cart():
    """Simple cart check"""
    print("🔍 SIMPLE CART CHECK")
    print("=" * 50)
    
    # Get user
    try:
        user = User.objects.get(username='phinihas')
        print(f"👤 User: {user.username}")
    except User.DoesNotExist:
        print("❌ User not found")
        return
    
    # Get cart
    cart = Cart.objects.filter(user=user).first()
    if not cart:
        print("❌ No cart found")
        return
    
    print(f"🛒 Cart: {cart.id}")
    print(f"   Items: {cart.items.count()}")
    
    # Check each item
    for item in cart.items.all():
        print(f"\n📦 Item: {item.product.name}")
        print(f"   Variant ID: {item.variant_id}")
        print(f"   Variant Details: {item.get_variant_details()}")
    
    # Test API
    print(f"\n📡 API Response:")
    serializer = CartSerializer(cart)
    data = serializer.data
    
    for item_data in data.get('items', []):
        print(f"   Product: {item_data.get('product', {}).get('name')}")
        print(f"   Variant ID: {item_data.get('variant_id')}")
        print(f"   Variant Details: {item_data.get('variant_details')}")

if __name__ == '__main__':
    check_cart()
