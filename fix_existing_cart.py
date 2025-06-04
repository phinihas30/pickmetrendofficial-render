#!/usr/bin/env python
"""
Fix the existing cart with invalid variant ID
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

from products.models import Product, ProductVariant
from orders.models import Cart, CartItem
from orders.serializers import CartSerializer

def fix_existing_cart():
    """Fix the existing cart with invalid variant ID"""
    print("🔧 FIXING EXISTING CART")
    print("=" * 60)
    
    # Get the cart item with invalid variant ID
    cart_item = CartItem.objects.filter(variant_id='513').first()
    if not cart_item:
        print("❌ No cart item with variant_id='513' found")
        return
    
    product = cart_item.product
    print(f"📦 Product: {product.name}")
    print(f"   Current Invalid Variant ID: {cart_item.variant_id}")
    print(f"   Current Price: ₹{cart_item.product.price}")
    
    # Get a valid variant for this product
    valid_variant = ProductVariant.objects.filter(product=product).first()
    
    if not valid_variant:
        print("❌ No valid variants found for this product")
        return
    
    print(f"\n🎨 Using valid variant:")
    print(f"   Title: {valid_variant.title}")
    print(f"   Variant ID: {valid_variant.variant_id}")
    print(f"   Color: {valid_variant.color}")
    print(f"   Size: {valid_variant.size}")
    print(f"   Price: ₹{valid_variant.price}")
    
    # Update the cart item
    print(f"\n🔄 Updating cart item...")
    cart_item.variant_id = valid_variant.variant_id
    cart_item.save()
    
    print(f"✅ Updated cart item variant_id to: {valid_variant.variant_id}")
    
    # Test the fix
    print(f"\n🧪 TESTING THE FIX:")
    cart_item.refresh_from_db()
    
    variant_details = cart_item.get_variant_details()
    variant_price = cart_item.get_variant_price()
    total_price = cart_item.total_price
    
    print(f"   Variant Details: {variant_details}")
    print(f"   Variant Price: ₹{variant_price}")
    print(f"   Total Price: ₹{total_price}")
    
    if variant_details:
        print(f"   ✅ SUCCESS! Variant details now available")
        
        # Test serializer
        print(f"\n📡 TESTING SERIALIZER:")
        cart = cart_item.cart
        serializer = CartSerializer(cart)
        data = serializer.data
        
        item_data = data['items'][0]
        print(f"   Variant ID: {item_data.get('variant_id')}")
        print(f"   Variant Details: {item_data.get('variant_details')}")
        print(f"   Variant Price: ₹{item_data.get('variant_price')}")
        
        if item_data.get('variant_details'):
            print(f"   ✅ SERIALIZER SUCCESS! Variant details in API response")
            
            # Show the complete API response
            print(f"\n📄 COMPLETE API RESPONSE:")
            import json
            print(json.dumps(data, indent=2, default=str))
        else:
            print(f"   ❌ SERIALIZER ISSUE: No variant details in API response")
    else:
        print(f"   ❌ Still no variant details")

def main():
    """Main function"""
    print("🚀 FIXING EXISTING CART VARIANT ISSUE")
    print("=" * 60)
    
    fix_existing_cart()

if __name__ == '__main__':
    main()
