#!/usr/bin/env python
"""
Fix the cart variant ID issue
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

def fix_cart_variant_issue():
    """Fix the cart variant ID issue"""
    print("🔧 FIXING CART VARIANT ID ISSUE")
    print("=" * 60)
    
    # Get the problematic cart item
    cart_item = CartItem.objects.first()
    if not cart_item:
        print("❌ No cart items found")
        return
    
    product = cart_item.product
    print(f"📦 Product: {product.name}")
    print(f"   Current Variant ID: {cart_item.variant_id}")
    
    # Check if this variant ID exists in variants_json
    if product.variants_json:
        matching_variant = None
        for variant in product.variants_json:
            if str(variant.get('id')) == str(cart_item.variant_id):
                matching_variant = variant
                break
        
        if matching_variant:
            print(f"✅ Found matching variant in variants_json:")
            print(f"   Title: {matching_variant.get('title')}")
            print(f"   Price: ₹{matching_variant.get('price')}")
            
            # Check if we have a ProductVariant record for this
            title = matching_variant.get('title', '')
            if ' / ' in title:
                color, size = title.split(' / ', 1)
                color = color.strip()
                size = size.strip()
                
                # Find a ProductVariant with matching color and size
                matching_db_variant = ProductVariant.objects.filter(
                    product=product,
                    color=color,
                    size=size
                ).first()
                
                if matching_db_variant:
                    print(f"✅ Found matching ProductVariant in database:")
                    print(f"   DB Variant ID: {matching_db_variant.variant_id}")
                    print(f"   Title: {matching_db_variant.title}")
                    print(f"   Color: {matching_db_variant.color}")
                    print(f"   Size: {matching_db_variant.size}")
                    print(f"   Price: ₹{matching_db_variant.price}")
                    
                    # Update the cart item with the correct variant_id
                    print(f"\n🔄 Updating cart item variant_id...")
                    cart_item.variant_id = matching_db_variant.variant_id
                    cart_item.save()
                    
                    print(f"✅ Updated cart item variant_id to: {matching_db_variant.variant_id}")
                    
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
                        else:
                            print(f"   ❌ SERIALIZER ISSUE: No variant details in API response")
                    else:
                        print(f"   ❌ Still no variant details")
                else:
                    print(f"❌ No matching ProductVariant found for {color} / {size}")
            else:
                print(f"❌ Cannot parse color/size from title: {title}")
        else:
            print(f"❌ Variant ID {cart_item.variant_id} not found in variants_json")
    else:
        print(f"❌ Product has no variants_json")

def create_test_cart_with_correct_variant():
    """Create a test cart with a correct variant"""
    print(f"\n🧪 CREATING TEST CART WITH CORRECT VARIANT")
    print("=" * 60)
    
    # Get a product with variants
    product = Product.objects.filter(variants__isnull=False).first()
    if not product:
        print("❌ No products with variants found")
        return
    
    # Get a variant
    variant = product.variants.first()
    print(f"📦 Using product: {product.name}")
    print(f"🎨 Using variant: {variant.title}")
    print(f"   Variant ID: {variant.variant_id}")
    print(f"   Color: {variant.color}")
    print(f"   Size: {variant.size}")
    print(f"   Price: ₹{variant.price}")
    
    # Get or create test user
    from django.contrib.auth.models import User
    user, created = User.objects.get_or_create(
        username='test_correct_variant',
        defaults={'email': 'test@example.com'}
    )
    
    # Clear existing cart
    Cart.objects.filter(user=user).delete()
    
    # Create new cart
    cart = Cart.objects.create(user=user)
    
    # Add item with correct variant_id
    cart_item = CartItem.objects.create(
        cart=cart,
        product=product,
        quantity=1,
        variant_id=variant.variant_id
    )
    
    print(f"\n✅ Created test cart item: {cart_item.id}")
    
    # Test immediately
    variant_details = cart_item.get_variant_details()
    variant_price = cart_item.get_variant_price()
    
    print(f"   Variant Details: {variant_details}")
    print(f"   Variant Price: ₹{variant_price}")
    
    if variant_details:
        print(f"   ✅ SUCCESS! Test cart has correct variant details")
    else:
        print(f"   ❌ Test cart still has issues")
    
    # Test API response
    print(f"\n📡 TESTING API RESPONSE:")
    serializer = CartSerializer(cart)
    data = serializer.data
    
    item_data = data['items'][0]
    print(f"   API Variant Details: {item_data.get('variant_details')}")
    
    if item_data.get('variant_details'):
        print(f"   ✅ API SUCCESS! Variant details in response")
    else:
        print(f"   ❌ API ISSUE: No variant details in response")

def main():
    """Main function"""
    print("🚀 CART VARIANT FIX")
    print("=" * 60)
    
    # Fix existing cart
    fix_cart_variant_issue()
    
    # Create test cart
    create_test_cart_with_correct_variant()

if __name__ == '__main__':
    main()
