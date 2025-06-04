#!/usr/bin/env python
"""
Test cart variant functionality in clean-repo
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
from products.models import Product, ProductVariant

def test_cart_variant_clean_repo():
    """Test cart variant functionality in clean-repo"""
    print("🧪 TESTING CART VARIANT FUNCTIONALITY IN CLEAN-REPO")
    print("=" * 60)
    
    # Get your user
    try:
        user = User.objects.get(username='phinihas')
        print(f"👤 Found user: {user.username}")
    except User.DoesNotExist:
        print("❌ User 'phinihas' not found")
        return False
    
    # Clear existing cart
    Cart.objects.filter(user=user).delete()
    print("🧹 Cleared existing cart")
    
    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return False
    
    variant = product.variants.first()
    if not variant:
        print("❌ No variants found for product")
        return False
    
    print(f"📦 Using product: {product.name}")
    print(f"🎨 Using variant: {variant.title}")
    print(f"   Variant ID: {variant.variant_id}")
    print(f"   Color: {variant.color}")
    print(f"   Size: {variant.size}")
    print(f"   Price: ₹{variant.price}")
    
    # Create cart
    cart = Cart.objects.create(user=user)
    print(f"🛒 Created cart: {cart.id}")
    
    # Add item with variant
    cart_item = CartItem.objects.create(
        cart=cart,
        product=product,
        quantity=1,
        variant_id=variant.variant_id
    )
    
    print(f"➕ Added cart item: {cart_item.id}")
    
    # Test model methods
    print(f"\n🔧 TESTING MODEL METHODS:")
    variant_details = cart_item.get_variant_details()
    variant_price = cart_item.get_variant_price()
    total_price = cart_item.total_price
    
    print(f"   Variant Details: {variant_details}")
    print(f"   Variant Price: ₹{variant_price}")
    print(f"   Total Price: ₹{total_price}")
    
    if variant_details:
        print(f"   ✅ Model methods working correctly")
    else:
        print(f"   ❌ Model methods not working")
        return False
    
    # Test serializer
    print(f"\n📡 TESTING SERIALIZER:")
    serializer = CartSerializer(cart)
    data = serializer.data
    
    print(f"   Cart Total: ₹{data.get('total_price')}")
    print(f"   Items Count: {len(data.get('items', []))}")
    
    if data.get('items'):
        item_data = data['items'][0]
        print(f"\n   📦 SERIALIZED ITEM:")
        print(f"      Product: {item_data.get('product', {}).get('name')}")
        print(f"      Variant ID: {item_data.get('variant_id')}")
        print(f"      Variant Details: {item_data.get('variant_details')}")
        print(f"      Variant Price: ₹{item_data.get('variant_price')}")
        print(f"      Total Price: ₹{item_data.get('total_price')}")
        
        if item_data.get('variant_details'):
            print(f"      ✅ Serializer working correctly")
            
            # Show complete API response
            print(f"\n📄 COMPLETE API RESPONSE:")
            print(json.dumps(data, indent=2, default=str))
            
            return True
        else:
            print(f"      ❌ Serializer not including variant details")
            return False
    else:
        print(f"   ❌ No items in serialized cart")
        return False

def main():
    """Main function"""
    print("🚀 CART VARIANT TEST IN CLEAN-REPO")
    print("=" * 60)
    
    success = test_cart_variant_clean_repo()
    
    if success:
        print(f"\n🎉 SUCCESS!")
        print("✅ Cart variant functionality is working in clean-repo!")
        print("✅ API returns complete variant information")
        print("✅ Frontend should now display size and color")
        print("✅ Ready to push to GitHub!")
    else:
        print(f"\n❌ STILL ISSUES")
        print("❌ Cart variant functionality needs more fixes")

if __name__ == '__main__':
    main()
