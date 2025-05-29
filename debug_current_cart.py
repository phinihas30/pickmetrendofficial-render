#!/usr/bin/env python
"""
Debug current cart implementation to see what's actually happening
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
from orders.serializers import CartSerializer, CartItemSerializer
from products.models import Product, ProductVariant

def debug_current_cart_state():
    """Debug the current state of carts in the system"""
    print("🔍 DEBUGGING CURRENT CART STATE")
    print("=" * 60)
    
    # Check existing carts
    carts = Cart.objects.all()
    print(f"📊 Total carts in system: {carts.count()}")
    
    if carts.count() == 0:
        print("❌ No carts found in system")
        return create_test_cart()
    
    # Show recent carts
    recent_carts = carts.order_by('-created_at')[:3]
    
    for i, cart in enumerate(recent_carts, 1):
        print(f"\n🛒 CART {i}: {cart.id}")
        print(f"   User: {cart.user.username if cart.user else 'Anonymous'}")
        print(f"   Created: {cart.created_at}")
        print(f"   Items: {cart.items.count()}")
        print(f"   Total Price: ₹{cart.total_price}")
        
        # Show cart items
        items = cart.items.all()
        for j, item in enumerate(items, 1):
            print(f"\n   📦 ITEM {j}: {item.id}")
            print(f"      Product: {item.product.name}")
            print(f"      Quantity: {item.quantity}")
            print(f"      Variant ID: {item.variant_id or 'None'}")
            
            # Test our new methods
            variant_price = item.get_variant_price()
            variant_details = item.get_variant_details()
            total_price = item.total_price
            
            print(f"      Product Base Price: ₹{item.product.price}")
            print(f"      Variant Price: ₹{variant_price}")
            print(f"      Total Price: ₹{total_price}")
            print(f"      Variant Details: {variant_details}")
            
            # Check if variant exists
            if item.variant_id:
                try:
                    variant = ProductVariant.objects.get(
                        product=item.product,
                        variant_id=item.variant_id
                    )
                    print(f"      ✅ Variant Found: {variant.title}")
                    print(f"      ✅ Variant Color: {variant.color}")
                    print(f"      ✅ Variant Size: {variant.size}")
                    print(f"      ✅ Variant Price: ₹{variant.price}")
                except ProductVariant.DoesNotExist:
                    print(f"      ❌ Variant NOT FOUND for ID: {item.variant_id}")
            else:
                print(f"      ⚠️ No variant ID set")
        
        # Test serializer output
        print(f"\n📡 SERIALIZER OUTPUT FOR CART {i}:")
        serializer = CartSerializer(cart)
        serialized_data = serializer.data
        
        print(f"   Cart Total: ₹{serialized_data.get('total_price')}")
        print(f"   Items Count: {len(serialized_data.get('items', []))}")
        
        for k, item_data in enumerate(serialized_data.get('items', []), 1):
            print(f"\n   📦 SERIALIZED ITEM {k}:")
            print(f"      Product: {item_data.get('product', {}).get('name')}")
            print(f"      Quantity: {item_data.get('quantity')}")
            print(f"      Variant ID: {item_data.get('variant_id', 'None')}")
            print(f"      Variant Details: {item_data.get('variant_details', 'None')}")
            print(f"      Variant Price: ₹{item_data.get('variant_price', 'None')}")
            print(f"      Total Price: ₹{item_data.get('total_price')}")
    
    return True

def create_test_cart():
    """Create a test cart with variants for debugging"""
    print(f"\n🔧 CREATING TEST CART FOR DEBUGGING")
    print("=" * 60)
    
    # Get or create test user
    user, created = User.objects.get_or_create(
        username='debug_user',
        defaults={'email': 'debug@example.com'}
    )
    
    # Clear existing cart
    Cart.objects.filter(user=user).delete()
    
    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return False
    
    variants = product.variants.all()[:2]  # Get first 2 variants
    
    print(f"📦 Using product: {product.name}")
    print(f"🎨 Available variants: {variants.count()}")
    
    # Create cart
    cart = Cart.objects.create(user=user)
    print(f"🛒 Created cart: {cart.id}")
    
    # Add variants to cart
    for i, variant in enumerate(variants, 1):
        print(f"\n➕ Adding variant {i}: {variant.title}")
        print(f"   Variant ID: {variant.variant_id}")
        print(f"   Color: {variant.color}")
        print(f"   Size: {variant.size}")
        print(f"   Price: ₹{variant.price}")
        
        cart_item = CartItem.objects.create(
            cart=cart,
            product=product,
            quantity=1,
            variant_id=variant.variant_id
        )
        
        print(f"   ✅ Created cart item: {cart_item.id}")
    
    print(f"\n✅ Test cart created successfully")
    return debug_current_cart_state()

def test_api_response():
    """Test what the API actually returns"""
    print(f"\n🌐 TESTING API RESPONSE FORMAT")
    print("=" * 60)
    
    # Get a cart with items
    cart = Cart.objects.filter(items__isnull=False).first()
    if not cart:
        print("❌ No cart with items found")
        return False
    
    print(f"🛒 Testing cart: {cart.id}")
    
    # Test CartSerializer
    serializer = CartSerializer(cart)
    data = serializer.data
    
    print(f"\n📡 FULL API RESPONSE:")
    print(json.dumps(data, indent=2, default=str))
    
    # Check specific fields
    print(f"\n🔍 FIELD ANALYSIS:")
    print(f"   Cart ID: {data.get('id')}")
    print(f"   Total Price: {data.get('total_price')}")
    print(f"   Total Items: {data.get('total_items')}")
    print(f"   Items Array Length: {len(data.get('items', []))}")
    
    for i, item in enumerate(data.get('items', []), 1):
        print(f"\n   📦 ITEM {i} FIELDS:")
        for key, value in item.items():
            if key == 'product':
                print(f"      {key}: {value.get('name')} (ID: {value.get('id')})")
            else:
                print(f"      {key}: {value}")
    
    return True

def main():
    """Main debug function"""
    print("🚀 CART DEBUG ANALYSIS")
    print("=" * 60)
    
    # Debug current state
    debug_current_cart_state()
    
    # Test API response
    test_api_response()
    
    print(f"\n🎯 SUMMARY:")
    print("1. Check if variant_details and variant_price are in the API response")
    print("2. Verify that variant_id matches existing ProductVariant records")
    print("3. Confirm that prices are calculated correctly")
    print("4. Ensure frontend is receiving and displaying the data")

if __name__ == '__main__':
    main()
