#!/usr/bin/env python
"""
Check the actual user's cart to see what's happening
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

def check_your_actual_cart():
    """Check the actual user's cart"""
    print("🔍 CHECKING YOUR ACTUAL CART")
    print("=" * 60)
    
    # Get your user
    try:
        user = User.objects.get(username='phinihas')
        print(f"👤 Found user: {user.username}")
    except User.DoesNotExist:
        print("❌ User 'phinihas' not found")
        return
    
    # Get your cart
    cart = Cart.objects.filter(user=user).first()
    
    if not cart:
        print("❌ No cart found for user 'phinihas'")
        print("\n🔍 Let's check all carts:")
        all_carts = Cart.objects.all()
        for c in all_carts:
            print(f"   Cart {c.id}: User {c.user.username}, Items: {c.items.count()}")
        return
    
    print(f"🛒 Found cart: {cart.id}")
    print(f"   Created: {cart.created_at}")
    print(f"   Items: {cart.items.count()}")
    
    if cart.items.count() == 0:
        print("❌ Cart is empty")
        
        # Check if there are any cart items for this user in other carts
        all_user_items = CartItem.objects.filter(cart__user=user)
        print(f"\n🔍 All cart items for user: {all_user_items.count()}")
        
        for item in all_user_items:
            print(f"   Item in cart {item.cart.id}: {item.product.name}")
            print(f"      Variant ID: {item.variant_id}")
        
        return
    
    # Check each cart item
    print(f"\n📦 CART ITEMS:")
    for i, item in enumerate(cart.items.all(), 1):
        print(f"\n   Item {i}: {item.product.name}")
        print(f"      ID: {item.id}")
        print(f"      Quantity: {item.quantity}")
        print(f"      Variant ID: {item.variant_id}")
        print(f"      Product Price: ₹{item.product.price}")
        
        # Test our methods
        variant_details = item.get_variant_details()
        variant_price = item.get_variant_price()
        total_price = item.total_price
        
        print(f"      Variant Details: {variant_details}")
        print(f"      Variant Price: ₹{variant_price}")
        print(f"      Total Price: ₹{total_price}")
        
        # Check if variant exists
        if item.variant_id:
            from products.models import ProductVariant
            variant_exists = ProductVariant.objects.filter(
                product=item.product,
                variant_id=item.variant_id
            ).exists()
            print(f"      Variant Exists: {variant_exists}")
            
            if not variant_exists:
                print(f"      ❌ PROBLEM: Variant ID {item.variant_id} doesn't exist!")
                
                # Show available variants
                available_variants = ProductVariant.objects.filter(product=item.product)[:5]
                print(f"      Available variants for this product:")
                for v in available_variants:
                    print(f"         {v.variant_id}: {v.title}")
        else:
            print(f"      ⚠️ No variant ID set")
    
    # Test API response
    print(f"\n📡 API RESPONSE:")
    serializer = CartSerializer(cart)
    data = serializer.data
    
    print(f"   Cart Total: ₹{data.get('total_price')}")
    print(f"   Items Count: {len(data.get('items', []))}")
    
    # Check each API item
    for i, item_data in enumerate(data.get('items', []), 1):
        print(f"\n   API Item {i}:")
        print(f"      Product: {item_data.get('product', {}).get('name')}")
        print(f"      Variant ID: {item_data.get('variant_id')}")
        print(f"      Variant Details: {item_data.get('variant_details')}")
        print(f"      Variant Price: {item_data.get('variant_price')}")
        print(f"      Total Price: {item_data.get('total_price')}")
        
        if not item_data.get('variant_details'):
            print(f"      ❌ PROBLEM: No variant details in API response!")
    
    # Show full API response
    print(f"\n📄 FULL API RESPONSE:")
    print(json.dumps(data, indent=2, default=str))

def main():
    """Main function"""
    print("🚀 CHECKING YOUR ACTUAL CART")
    print("=" * 60)
    
    check_your_actual_cart()

if __name__ == '__main__':
    main()
